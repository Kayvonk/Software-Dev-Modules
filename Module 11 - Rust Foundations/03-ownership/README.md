# Ownership

## What You'll Learn
- The three rules of ownership in Rust
- Why ownership eliminates entire categories of memory bugs
- The difference between move semantics and copy semantics
- How ownership interacts with functions and return values
- What problems ownership solves that garbage collectors also solve — but faster

## Explanation

### Why Ownership Exists

Every program that runs needs to manage memory — it must request memory from the operating system when it needs it, and release it when it is done. The history of software is largely a history of doing this wrong:

- **C and C++** require the programmer to manually call `malloc`/`free` or `new`/`delete`. Forget to free and you have a memory leak. Free too early and you have a dangling pointer. Free twice and you have undefined behavior that can be exploited by attackers.
- **Java, Python, Go, JavaScript** use a garbage collector. The GC tracks all live objects and frees unreachable ones. This is safe but adds runtime overhead, and GC pauses can cause unpredictable latency spikes.

Rust takes a third approach: **ownership**. The compiler tracks, at compile time, exactly when memory is needed and when it should be freed. No GC is needed. No manual memory management is needed. And the rules are enforced before the program ever runs — so the bugs simply cannot exist in a compiled Rust program.

The three ownership rules are the foundation of everything:
1. Each value has an owner (a variable that holds it).
2. Only one owner at a time — no aliasing of mutable data.
3. When the owner goes out of scope, the value is dropped (memory freed).

### The Library Book Analogy

Imagine a library with a strict policy: each book can only be checked out to one patron at a time. When that patron is done — when they leave — the book is automatically returned to the shelf. No one has to remember to return it. It happens automatically.

This is how Rust ownership works:
- A **value** (heap-allocated data like a `String`) is the **book**.
- The **owner** (the variable) is the **patron** who has it checked out.
- When the owner goes out of scope (leaves the library), the value is **dropped** — memory is freed, automatically, deterministically.
- You cannot have two patrons with the same book at the same time (no double owners), so you cannot have double-free bugs.
- Because the book is always returned when the patron leaves, you cannot have memory leaks.
- Because you can only use the book when you have it, you cannot have use-after-free bugs.

This analogy extends to borrowing (Module 11.04): you can lend the book temporarily without giving up ownership, just as a library patron might let a friend look at the book over their shoulder — without actually transferring the checkout.

### Zero Runtime Cost

The critical insight is that all of this checking happens at **compile time**. The ownership rules are checked by the Rust compiler, not by any code that runs alongside your program. There is no garbage collector thread. There is no reference count being atomically incremented and decremented (unless you opt in with `Arc`). There is no runtime overhead.

Memory is freed at the exact point the compiler determines the owner goes out of scope. This means memory deallocation is **deterministic and immediate** — unlike a GC, you always know exactly when memory is freed. This is critical for performance-sensitive and resource-constrained systems.

## Key Concepts

### The Three Rules

```rust
// Rule 1: Each value has a single owner
let s = String::from("hello"); // `s` owns the String

// Rule 2: Only one owner at a time — moving transfers ownership
let s2 = s; // s is MOVED into s2. s is no longer valid.
// println!("{}", s); // COMPILE ERROR: s was moved

// Rule 3: Owner going out of scope => value is dropped
{
    let temp = String::from("temporary");
    println!("{}", temp);
} // temp goes out of scope here — String memory is freed automatically
```

### Move vs Copy

```rust
// COPY types (stored entirely on the stack, cheap to duplicate):
// i8, i16, i32, i64, i128, u8, u16, u32, u64, u128, f32, f64, bool, char
// and tuples/arrays of Copy types

let x = 42;     // i32 implements Copy
let y = x;      // x is COPIED — both x and y are valid
println!("{} {}", x, y); // Both work

// MOVE types (heap-allocated, expensive to copy blindly):
// String, Vec<T>, Box<T>, HashMap, and most types you define

let s1 = String::from("hello");
let s2 = s1;   // MOVED — s1 is no longer valid
// println!("{}", s1); // COMPILE ERROR

// Explicit deep copy with .clone():
let s3 = String::from("hello");
let s4 = s3.clone(); // heap data is fully duplicated
println!("{} {}", s3, s4); // both valid
```

### What Gets Prevented

```
Without Rust ownership:      With Rust ownership:

free(ptr);                   owner goes out of scope => memory freed (once)
free(ptr);  // DOUBLE FREE   impossible — the owner variable no longer exists

char *p = get_string();      fn get_string() -> &String won't compile
use_after_free(p);           the compiler rejects dangling references

malloc(100);                 no leak possible — every allocation has an owner
// forgot to free            and every owner eventually goes out of scope

Thread 1: read(data)         covered by ownership + Send/Sync (Module 12.05)
Thread 2: write(data)        data races are compile-time errors
// data race!
```

### Ownership in Functions

```rust
fn takes_ownership(s: String) {
    println!("{}", s);
} // s is dropped here — the String is freed

fn makes_copy(n: i32) {
    println!("{}", n);
} // a copy of n is dropped — original unaffected

fn main() {
    let s = String::from("hello");
    takes_ownership(s);  // s is MOVED into the function
    // println!("{}", s); // COMPILE ERROR: s was moved

    let n = 5;
    makes_copy(n);       // n is COPIED
    println!("{}", n);   // still valid
}
```

### Returning Ownership

```rust
fn create_string() -> String {
    let s = String::from("new string");
    s // ownership is moved to the caller
}

fn take_and_return(s: String) -> String {
    // do something with s
    s // give it back
}

fn main() {
    let a = create_string();   // a now owns the String
    let b = take_and_return(a); // a moved in, b gets it back
    println!("{}", b);
}
```

## Common Mistakes

**Mistake 1: Using a variable after moving it.**
```rust
let s1 = String::from("hello");
let s2 = s1;
println!("{}", s1); // error[E0382]: borrow of moved value: `s1`
// Fix: use s2, or clone s1 before moving: let s2 = s1.clone();
```

**Mistake 2: Assuming all assignments copy.**
```rust
// In Python, Java, JS: assignment copies a reference (or the value)
// In Rust: assignment MOVES heap types
let v1 = vec![1, 2, 3];
let v2 = v1; // v1 is MOVED, not copied
// Fix: let v2 = v1.clone(); if you need both
```

**Mistake 3: Returning a reference to a local variable.**
```rust
fn get_string() -> &String { // error: missing lifetime specifier
    let s = String::from("local");
    &s // error: `s` does not live long enough
} // s is dropped here — the reference would be dangling
// Fix: return String (owned), not &String (reference)
fn get_string() -> String {
    String::from("local") // ownership transferred to caller
}
```

**Mistake 4: Forgetting that function parameters consume ownership.**
```rust
fn print_it(s: String) { println!("{}", s); }

let msg = String::from("hi");
print_it(msg);
print_it(msg); // error: use of moved value: `msg`
// Fix: either borrow (&String), clone, or redesign the function
```

## Try It

1. Write a function that takes a `String`, reverses it, and returns it. Confirm the original variable is no longer accessible after passing to the function.
2. Write a function that takes a `String` by value and tries to use the original variable after the call — watch the compiler error.
3. Implement a struct with a `String` field. Create an instance, move it into a function, and try to use it afterward.
4. Use `.clone()` to allow both the caller and the function to use the data. Think: when is cloning worth it vs. borrowing?
5. Experiment with Copy types (i32, bool) vs non-Copy types (String, Vec) to see the difference in behavior.

## Summary

Rust's ownership system gives you **the safety of a garbage collector at the speed of manual memory management**, checked entirely at compile time. The three rules — single owner, one owner at a time, dropped when out of scope — eliminate the entire classes of bugs that dominate C/C++ CVEs: dangling pointers, double-free errors, use-after-free vulnerabilities, and memory leaks.

No other mainstream language achieves this without a runtime. When your Rust program compiles, you have a guarantee from the compiler that these bugs do not exist in your code — not because they were tested, but because they are structurally impossible.
