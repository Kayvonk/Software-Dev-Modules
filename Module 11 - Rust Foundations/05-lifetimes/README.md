# Lifetimes

## What You'll Learn
- Why Rust needs lifetime annotations and what problem they solve
- The lifetime annotation syntax (`'a`)
- When you need explicit lifetimes vs. when they are inferred (elision)
- Lifetimes in function signatures and structs
- The `'static` lifetime and when to use it
- The three lifetime elision rules

## Explanation

### What is a Lifetime?

Every reference in Rust has a **lifetime** — the scope during which that reference is valid. Most of the time you don't see lifetimes because the Rust compiler infers them automatically using a set of rules called **lifetime elision**. But in cases where the compiler cannot infer the relationship between input and output lifetimes, you write them explicitly.

Lifetimes are Rust's answer to use-after-free bugs — the category of vulnerability where code continues to use a pointer after the memory it points to has been freed. In C, this is a runtime bug that crashes programs and enables security exploits. In Rust, it is a **compile-time error**. The borrow checker uses lifetime analysis to ensure every reference is valid for exactly as long as it is used, and no longer.

Important clarification: **lifetime annotations do not change how long data lives**. They are descriptive, not prescriptive. You are not extending or shortening any allocation — you are telling the compiler the relationship between the lifetimes of different references so it can verify the code is safe.

### The Dangling Reference Problem

Consider this logic:
1. Create a reference `r` to some data `x`.
2. Drop `x` (it goes out of scope).
3. Try to use `r`.

Step 3 is a use-after-free. The reference `r` is now a **dangling pointer** — it points to memory that has been freed and possibly reused for something else. Reading it gives garbage. Writing through it corrupts memory.

Rust prevents this by tracking that `r`'s lifetime is tied to `x`'s lifetime. If `r` outlives `x`, the compiler rejects the code. This is why you sometimes see errors like "does not live long enough" — the compiler has found a case where a reference would outlive its data.

### When Do You Need to Write Lifetimes?

You need explicit lifetime annotations when a function takes **multiple reference parameters and returns a reference**, and the compiler cannot determine which input reference the output is derived from. The compiler needs this information to verify that the caller doesn't use the return value after one of the inputs is freed.

For structs, if the struct holds a reference field, it needs a lifetime annotation — otherwise the compiler cannot ensure the struct doesn't outlive the data it references.

## Key Concepts

### Why Lifetimes Exist

```
Without lifetime tracking:          With Rust's lifetime tracking:

int* r;                             let r;
{                                   {
    int x = 5;                          let x = 5;
    r = &x;  // r points to x          r = &x;  // COMPILE ERROR:
}            // x is freed!            }         // x does not live long enough
printf("%d", *r); // USE AFTER FREE    println!("{}", r); // never reached
// CRASH or SECURITY EXPLOIT          // Caught at compile time, zero runtime cost
```

### Lifetime Annotation Syntax

```rust
// Lifetime parameter declared with <'a> after the function name.
// References with the same lifetime name are constrained to have overlapping scopes.

// Without lifetime annotation (COMPILE ERROR — ambiguous):
// fn longest(x: &str, y: &str) -> &str { ... }
// The compiler doesn't know: does the return value live as long as x or y?

// With lifetime annotation (correct):
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    // 'a is the MINIMUM of x's lifetime and y's lifetime.
    // The return value lives at most as long as the shorter-lived input.
    if x.len() > y.len() { x } else { y }
}

// Usage:
let s1 = String::from("long string");
let result;
{
    let s2 = String::from("xy");
    result = longest(s1.as_str(), s2.as_str());
    println!("{}", result); // OK — both s1 and s2 are valid here
}
// println!("{}", result); // COMPILE ERROR — s2 is dropped, result might point to it
```

### Lifetime in Structs

```rust
// The struct holds a reference, so it needs a lifetime parameter.
// This says: "an Excerpt cannot outlive the str it borrows from `text`"
struct Excerpt<'a> {
    text: &'a str,
}

// The impl block mirrors the struct's lifetime parameter:
impl<'a> Excerpt<'a> {
    fn text(&self) -> &str {
        self.text // lifetime elided via Rule 3 (method, &self)
    }
}

let novel = String::from("Call me Ishmael. Some years ago...");
let first_sentence = novel.split('.').next().unwrap();
let excerpt = Excerpt { text: first_sentence };
// `excerpt` cannot outlive `novel` — the compiler enforces this.
println!("{}", excerpt.text());
```

### The Three Lifetime Elision Rules

```
The compiler applies these rules before requiring explicit annotations:

Rule 1: Each reference parameter gets its own lifetime.
   fn foo(x: &i32, y: &i32)
   becomes
   fn foo<'a, 'b>(x: &'a i32, y: &'b i32)

Rule 2: If there is exactly one input lifetime, it is given to all outputs.
   fn foo(x: &i32) -> &i32
   becomes
   fn foo<'a>(x: &'a i32) -> &'a i32
   (This covers most simple single-argument functions returning references.)

Rule 3: If one of the inputs is &self or &mut self, its lifetime is given
        to all output references. (Covers most methods.)
   fn method(&self, x: &str) -> &str
   becomes
   fn method<'a, 'b>(&'a self, x: &'b str) -> &'a str

If after applying all three rules some output lifetime is still unknown,
you must write the annotation explicitly.
```

### The 'static Lifetime

```rust
// 'static means: this reference is valid for the ENTIRE program duration.
// All string literals are 'static — they live in the binary.

let s: &'static str = "I'm baked into the binary";

// When you see 'static as a trait bound:
fn print_static(s: &'static str) { println!("{}", s); }
// This only accepts data that lives for the whole program.

// Common pattern: error messages as &'static str
fn get_error() -> &'static str {
    "something went wrong"
}

// WARNING: Do NOT use 'static to "fix" lifetime errors.
// It forces data to live forever, potentially leaking memory.
// Only use it when the data genuinely lives for the entire program.
```

### Combining Lifetimes, Generics, and Trait Bounds

```rust
use std::fmt::Display;

// The most general form — all three combined:
fn annotated<'a, T>(x: &'a str, y: &'a str, extra: T) -> &'a str
where
    T: Display,
{
    println!("Extra: {}", extra);
    if x.len() > y.len() { x } else { y }
}
```

## Common Mistakes

**Mistake 1: Returning a reference to a local variable.**
```rust
fn bad() -> &str {              // error: missing lifetime specifier
    let s = String::from("local");
    &s                          // s dropped at end of function — dangling!
}
// Fix: return an owned String
fn good() -> String {
    String::from("local")       // ownership moved to caller
}
// OR: return a &'static str if appropriate
fn good_static() -> &'static str {
    "a string literal"          // lives for the entire program
}
```

**Mistake 2: Using 'static to silence lifetime errors.**
```rust
fn bad_fix<'a>(x: &'a str) -> &'static str {
    x // error: lifetime of `x` is shorter than `'static`
}
// 'static is not a band-aid. Fix the actual ownership/borrowing design.
```

**Mistake 3: Confusing lifetime annotations with duration.**
```rust
// This does NOT make `x` live longer:
fn with_lifetime<'a>(x: &'a i32) -> &'a i32 {
    x
}
// It only says: the output lives at most as long as the input.
// The data's actual lifetime is determined by the caller's code.
```

**Mistake 4: Missing lifetime on a struct with a reference field.**
```rust
struct MyStruct {
    data: &str, // error: missing lifetime specifier
}
// Fix:
struct MyStruct<'a> {
    data: &'a str,
}
```

## Try It

1. Write a function `shorter<'a>(x: &'a str, y: &'a str) -> &'a str` that returns the shorter string. Test it with strings of different scopes.
2. Create a struct `Parser<'a>` that holds a `&'a str` representing input to parse, and add a method `remaining(&self) -> &str` that returns the stored input.
3. Write a function that tries to return a reference to a local variable — observe and understand the compiler error, then fix it by returning an owned `String`.
4. Try to use the 'static lifetime on a non-static reference — observe the error.
5. Write a function with only one `&str` parameter that returns `&str` — notice you don't need lifetime annotations (Rule 2 applies). Then add a second `&str` parameter and return one of them — notice that NOW you need explicit annotations.

## Summary

Lifetimes are Rust's mechanism for tracking how long references are valid, preventing use-after-free bugs at compile time with zero runtime cost. Every reference has a lifetime; most are inferred via elision rules, and you only write explicit annotations when the compiler cannot determine the relationship between input and output lifetimes.

The syntax `'a` declares a lifetime parameter. When two references share the same lifetime parameter (like `x: &'a str, y: &'a str`), it means the compiler will use the shorter of their actual lifetimes — ensuring the return value is valid for only as long as both inputs are. Lifetimes do not change how long data lives; they describe constraints that the borrow checker verifies.

The `'static` lifetime means "valid for the entire program" — used for string literals and truly static data. Lifetime elision rules handle the common cases automatically. Explicit annotations are the exception, not the rule.
