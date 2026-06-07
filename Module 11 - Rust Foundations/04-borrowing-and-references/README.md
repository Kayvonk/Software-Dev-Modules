# Borrowing and References

## What You'll Learn
- What a reference is and how to create one with `&`
- The difference between immutable (`&T`) and mutable (`&mut T`) references
- The borrow checker rules and why they exist
- The difference between `String` (owned) and `&str` (borrowed slice)
- How Non-Lexical Lifetimes (NLL) make the borrow checker smarter

## Explanation

### What is Borrowing?

In Module 11.03, we learned that assigning a heap value to another variable moves ownership. This is correct for ownership transfer, but it would be extremely cumbersome if every function call consumed the values passed to it. Borrowing is the solution: you can pass a **reference** to a value, letting the receiver read (or modify) the value without taking ownership. When the reference goes out of scope, ownership is returned to the original owner — automatically.

Think of lending a library book. When you check out a book, you own it. If a friend wants to read a chapter, you can lend it to them temporarily. While they have it, you can't also lend it to someone else for writing (they might conflict). But once they give it back, it's yours again. In Rust, this is exactly what `&` (immutable borrow) and `&mut` (mutable borrow) do — and the borrow checker ensures the rules are respected at compile time, before any code runs.

### The Rules of Borrowing

Rust enforces four borrow checker rules:

1. You can have **any number of immutable references** (`&T`) to a value at the same time.
2. Or you can have **exactly one mutable reference** (`&mut T`) at a time.
3. You **cannot have both** an immutable and a mutable reference simultaneously.
4. References must always be **valid** — they cannot outlive the value they point to.

Rules 1-3 collectively prevent **data races**: if multiple threads (or even multiple parts of a single thread) could read and write the same memory simultaneously, you'd have undefined behavior. By enforcing that mutation is exclusive — you can only mutate when no one else is reading or writing — Rust makes data races impossible. Not "unlikely" or "tested against" — structurally impossible.

Rule 4 prevents **dangling references**: the borrow checker tracks the lifetimes of all references and ensures a reference cannot outlive the data it points to. This is what lifetimes (Module 11.05) make explicit.

### String and &str

Rust has two main string types that illustrate the owned/borrowed distinction perfectly:

- `String` is a heap-allocated, growable, owned string. It owns its data. When it goes out of scope, the heap memory is freed.
- `&str` is an immutable reference to a slice of UTF-8 string data. It does not own the data — it borrows it from somewhere (a `String`, a string literal embedded in the binary, or any contiguous UTF-8 sequence).

String literals like `"hello"` are of type `&str`. They're embedded directly in the compiled binary and have a `'static` lifetime. When you write `String::from("hello")`, you're copying that static data onto the heap to create an owned, mutable `String`.

In practice: store data in `String` when you need ownership. Accept `&str` in function parameters when you only need to read — this is more flexible, because `&String` auto-derefs to `&str`, so the function works with both.

## Key Concepts

### Immutable References

```rust
fn print_length(s: &String) {     // borrows, does not take ownership
    println!("Length: {}", s.len());
}                                 // s goes out of scope but is NOT dropped

let owned = String::from("hello");
print_length(&owned);             // pass a reference with &
println!("{}", owned);            // owned is still valid!

// Many immutable references at once — all fine:
let r1 = &owned;
let r2 = &owned;
let r3 = &owned;
println!("{} {} {}", r1, r2, r3); // all valid simultaneously
```

### Mutable References

```rust
fn append_bang(s: &mut String) {  // mutable reference
    s.push('!');
}

let mut owned = String::from("hello");
append_bang(&mut owned);          // pass a mutable reference
println!("{}", owned);            // "hello!"

// Only ONE mutable reference at a time:
let mut data = String::from("rust");
let r1 = &mut data;
// let r2 = &mut data; // COMPILE ERROR: cannot borrow `data` as mutable
//                     // more than once at a time
r1.push_str("lings");
println!("{}", data); // "rustlings"
```

### Cannot Mix & and &mut

```rust
let mut s = String::from("hello");

let r1 = &s;     // immutable borrow starts
let r2 = &s;     // another immutable borrow — fine

// let r3 = &mut s; // COMPILE ERROR while r1 or r2 are still active:
// error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable

println!("{} {}", r1, r2); // r1 and r2 last used here — borrows END here

// Now we can take a mutable borrow (Non-Lexical Lifetimes):
let r3 = &mut s;
r3.push_str(", world");
println!("{}", s); // "hello, world"
```

### Why: Iterator Invalidation (a C++ bug Rust prevents)

```cpp
// C++ — UNDEFINED BEHAVIOR:
std::vector<int> v = {1, 2, 3};
auto& first = v[0];   // reference to first element
v.push_back(4);       // may reallocate — first is now DANGLING
std::cout << first;   // use-after-free: undefined behavior
```

```rust
// Rust — COMPILE ERROR:
let mut v = vec![1, 2, 3];
let first = &v[0];   // immutable borrow of v
v.push(4);           // error: cannot borrow `v` as mutable because
                     // it is also borrowed as immutable
println!("{}", first); // would be dangling if allowed
```

### String vs &str

```
String                         &str
------                         ----
Heap-allocated                 Points into existing string data
Growable                       Fixed view (slice)
Owns its data                  Borrows its data
Can be modified (if mut)       Always immutable
Freed when dropped             Lives as long as the source
~24 bytes on the stack         ~16 bytes on the stack (ptr + len)
(ptr + len + capacity)

Use when:                      Use when:
- Storing string data          - Reading string data
- Building/modifying strings   - Function parameters (more flexible)
- Returning strings from fns   - String literals
```

```rust
// Prefer &str in function parameters:
fn greet(name: &str) {          // accepts both literals AND &String
    println!("Hello, {}!", name);
}

let s: String = String::from("Alice");
greet("Bob");                   // &str literal: works
greet(&s);                      // &String coerces to &str: works
greet(&s[0..3]);               // slice: works
```

### Non-Lexical Lifetimes (NLL)

```rust
// The borrow checker is smart enough to know when a borrow ENDS,
// even if the variable is still technically in scope.
// A borrow ends at its LAST USE, not at the closing brace.

let mut s = String::from("hello");
let r = &s;               // immutable borrow
println!("{}", r);        // LAST USE of r — borrow ends here

let m = &mut s;           // OK! The immutable borrow already ended.
m.push_str(", world");
println!("{}", s);
```

## Common Mistakes

**Mistake 1: Forgetting `&` when calling a function that takes a reference.**
```rust
fn print(s: &String) { println!("{}", s); }

let s = String::from("hello");
print(s);  // error: expected &String, found String (moves s!)
// Fix:
print(&s); // pass a reference
```

**Mistake 2: Taking a mutable borrow while an immutable one is active.**
```rust
let mut s = String::from("hello");
let r = &s;
s.push('!'); // error: cannot borrow `s` as mutable because it is also
             // borrowed as immutable
println!("{}", r);
// Fix: ensure r is used and dropped before taking the mutable borrow
```

**Mistake 3: Returning a reference to a local variable.**
```rust
fn bad() -> &String {         // error: missing lifetime specifier
    let s = String::from("local");
    &s                        // s is dropped at end of function — dangling!
}
// Fix: return String (owned), not &String
fn good() -> String {
    String::from("local")     // ownership transferred to caller
}
```

**Mistake 4: Using a String where &str is expected.**
```rust
fn needs_str(s: &str) {}
let owned = String::from("data");
needs_str(owned);   // error: expected &str, found String
// Fix: pass a reference (auto-derefs to &str)
needs_str(&owned);
```

## Try It

1. Write a function `count_vowels(s: &str) -> usize` that counts vowels in a string. Call it without consuming the string — verify the original is still usable afterward.
2. Write a function `append_exclamations(s: &mut String, count: usize)` that appends `count` exclamation marks to a string. Verify the caller's string is modified.
3. Try creating two mutable references to the same variable and observe the compiler error. Then fix it by ensuring only one is used at a time.
4. Create a `String`, take an immutable reference, try to call `.push_str()` on the original while the reference is still in use. Observe the error, then fix it by dropping the reference first.
5. Write a function that accepts `&str` and call it with a `String`, a string literal, and a string slice. Verify all three work.

## Summary

Borrowing lets you access values without taking ownership. Immutable references (`&T`) can be had many at a time — multiple readers are fine. Mutable references (`&mut T`) are exclusive — one writer at a time, no readers simultaneously. These rules, enforced at compile time by the borrow checker, make data races structurally impossible and prevent iterator invalidation, dangling references, and a host of other bugs common in C and C++.

`String` is owned heap data; `&str` is a borrowed slice into string data. In function parameters, prefer `&str` — it is more flexible and accepts both string literals and references to `String`. Borrowing is the everyday alternative to moving: lend the book rather than giving it away, and it comes back to you when the borrower is done.
