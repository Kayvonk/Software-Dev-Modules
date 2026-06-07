# Error Handling

## What You'll Learn
- The two categories of errors in Rust: `panic!` (unrecoverable) and `Result<T, E>` (recoverable)
- How to use the `?` operator to propagate errors concisely
- How to define custom error types
- The `thiserror` crate for ergonomic error type definitions
- When to use `panic!` vs `Result`
- How `Box<dyn Error>` handles multiple error types

## Explanation

### Rust Makes Errors Explicit

In most languages with exceptions (Java, Python, JavaScript), a function can throw an error at any time — and callers may or may not catch it. It is easy to forget to handle errors, and the result is unexpected crashes in production. Rust eliminates this problem: **every function that can fail must say so in its return type**. If a function returns `Result<T, E>`, the caller must handle both the `Ok` and `Err` cases before using the value. The compiler enforces this.

There are no unchecked exceptions in Rust. There is no mechanism for an error to silently propagate up the call stack without any code explicitly handling or forwarding it. You always know exactly which functions can fail, and you always have to decide what to do when they do.

### Two Categories of Errors

Rust distinguishes between two fundamentally different situations:

**Unrecoverable errors** (`panic!`) are for bugs in your code — situations that should never happen if the code is correct. An out-of-bounds array access, an arithmetic overflow, an assertion failure, or a violated invariant all represent programmer mistakes. When a panic occurs, Rust unwinds the stack (running destructors), prints an error message with the file name and line number, and terminates the thread. Panics are not expected to be caught — they signal that the program is in a state it was never designed to handle.

**Recoverable errors** (`Result<T, E>`) are for failures that are a normal part of operation. A file might not exist. A network connection might time out. User input might be malformed. These are not bugs — they are expected failure modes that the caller should handle gracefully. By returning `Result<T, E>`, a function tells the caller: "this might fail, and here is what kind of failure you might get."

### The ? Operator

The `?` operator is the primary tool for propagating errors. Written after a `Result` expression, it means: "if this is `Ok`, unwrap the value and continue; if this is `Err`, convert the error and return it immediately." This replaces verbose `match` error-forwarding with a single character. It also uses the `From` trait to convert error types automatically, allowing different error types from different functions to be propagated through a single `?` chain.

## Key Concepts

### panic! vs Result Decision Tree

```
Is the failure a BUG in your code?
  YES -> panic!   (assert!, index out of bounds, unwrap on a value you're sure is Ok)
  NO  -> Result   (file I/O, network, user input, parsing, external services)

Is this library code (a crate others will use)?
  YES -> NEVER panic for expected failures — always return Result.
         A panic in your library terminates the caller's entire process.
  NO  -> You have more flexibility, but still prefer Result for expected failures.
```

### The ? Operator in Depth

```rust
// Without ?  (verbose):
fn parse_and_double(s: &str) -> Result<i32, ParseIntError> {
    match s.trim().parse::<i32>() {
        Ok(n) => Ok(n * 2),
        Err(e) => Err(e),
    }
}

// With ? (concise):
fn parse_and_double(s: &str) -> Result<i32, ParseIntError> {
    let n = s.trim().parse::<i32>()?; // return Err immediately if parse fails
    Ok(n * 2)
}

// Chaining multiple ? calls:
fn process(s1: &str, s2: &str) -> Result<i32, ParseIntError> {
    let a = s1.parse::<i32>()?;  // return if this fails
    let b = s2.parse::<i32>()?;  // return if this fails
    Ok(a + b)                    // only reached if both succeeded
}

// ? also works with Option:
fn first_even(v: &[i32]) -> Option<i32> {
    let first = v.first()?;          // returns None if empty
    if first % 2 == 0 { Some(*first) } else { None }
}

// ? in main() (returns Result):
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let n: i32 = "42".parse()?;      // propagate to OS on failure
    println!("{}", n);
    Ok(())
}
```

### Defining Custom Error Types

```rust
use std::fmt;
use std::num::ParseIntError;

#[derive(Debug)]
enum MyError {
    Parse(ParseIntError),
    Negative(i64),
    TooBig(i64),
}

// Display: the user-facing error message
impl fmt::Display for MyError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            MyError::Parse(e)    => write!(f, "could not parse: {}", e),
            MyError::Negative(n) => write!(f, "{} is negative", n),
            MyError::TooBig(n)   => write!(f, "{} exceeds maximum", n),
        }
    }
}

// Error trait: enables source() chaining and Box<dyn Error> compatibility
impl std::error::Error for MyError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            MyError::Parse(e) => Some(e),
            _ => None,
        }
    }
}

// From: enables ? to auto-convert ParseIntError into MyError
impl From<ParseIntError> for MyError {
    fn from(e: ParseIntError) -> Self {
        MyError::Parse(e)
    }
}

fn parse_positive(s: &str) -> Result<u32, MyError> {
    let n: i64 = s.parse()?;        // ParseIntError auto-converted via From
    if n < 0   { return Err(MyError::Negative(n)); }
    if n > 1000 { return Err(MyError::TooBig(n)); }
    Ok(n as u32)
}
```

### thiserror — Ergonomic Error Types

```toml
# Cargo.toml
[dependencies]
thiserror = "1"
```

```rust
// thiserror generates all the boilerplate from the above manually:
use thiserror::Error;

#[derive(Debug, Error)]
enum MyError {
    #[error("could not parse: {0}")]
    Parse(#[from] ParseIntError),          // #[from] generates From impl

    #[error("{0} is negative")]
    Negative(i64),

    #[error("{0} exceeds maximum")]
    TooBig(i64),
}
// Display, Error trait, and From are all generated automatically.
```

### Box<dyn Error> — Catch-All Error Handling

```rust
use std::error::Error;

// When a function can return multiple DIFFERENT error types:
fn do_many_things() -> Result<String, Box<dyn Error>> {
    let n: i32   = "42".parse()?;        // ParseIntError -> Box<dyn Error>
    let f: f64   = "3.14".parse()?;      // ParseFloatError -> Box<dyn Error>
    let content  = std::fs::read_to_string("data.txt")?; // io::Error -> Box<dyn Error>
    Ok(format!("{} {} {}", n, f, content))
}

// Box<dyn Error> is common in main() and scripts:
fn main() -> Result<(), Box<dyn Error>> {
    do_many_things()?;
    Ok(())
}
```

### Common Result Methods

```rust
let ok: Result<i32, &str>  = Ok(42);
let err: Result<i32, &str> = Err("oops");

ok.is_ok()                          // true
ok.is_err()                         // false
ok.unwrap()                         // 42 (panics on Err)
ok.expect("should succeed")         // 42 (panics with message on Err)
err.unwrap_or(0)                    // 0
err.unwrap_or_else(|_| compute())   // calls closure on Err
ok.map(|v| v * 2)                   // Ok(84)
ok.map_err(|e| format!("E: {}", e)) // Ok(42) — transforms Err, passes Ok through
ok.and_then(|v| if v > 0 { Ok(v) } else { Err("neg") }) // Ok(42)
err.or(Ok(0))                       // Ok(0) — fallback result
ok.ok()                             // Some(42) — convert Ok to Some, Err to None
```

## Common Mistakes

**Mistake 1: Overusing .unwrap() — treating recoverable errors as panics.**
```rust
let content = std::fs::read_to_string("config.txt").unwrap();
// If the file doesn't exist, this PANICS and crashes the program.
// Fix: propagate with ? or handle with match/unwrap_or
let content = std::fs::read_to_string("config.txt")
    .unwrap_or_else(|_| String::from("default config"));
```

**Mistake 2: Returning a reference from a function that can fail, when the error consumes the data.**
```rust
// Difficult to return &str from a function that also returns Err(String).
// Fix: use String in Ok, or restructure to avoid mixed owned/borrowed returns.
```

**Mistake 3: Using panic! in library code.**
```rust
// DON'T do this in a library crate:
pub fn parse(s: &str) -> i32 {
    s.parse().unwrap() // PANICS — kills the caller's program
}
// DO this:
pub fn parse(s: &str) -> Result<i32, ParseIntError> {
    s.parse()
}
```

**Mistake 4: Forgetting that ? requires the function to return Result (or Option).**
```rust
fn main() {
    let n: i32 = "42".parse()?; // error: `?` operator can only be used in a function
                                 // that returns `Result` or `Option`
}
// Fix: change main signature:
fn main() -> Result<(), Box<dyn std::error::Error>> { ... }
```

**Mistake 5: Not using From to enable automatic ? conversion.**
```rust
fn get() -> Result<i32, MyError> {
    let n: i32 = s.parse().map_err(MyError::Parse)?; // manual conversion needed
    Ok(n)
}
// Fix: implement From<ParseIntError> for MyError, then ? converts automatically:
fn get() -> Result<i32, MyError> {
    let n: i32 = s.parse()?; // auto-converted
    Ok(n)
}
```

## Try It

1. Write a function `read_config(path: &str) -> Result<String, std::io::Error>` that reads a file and returns its contents. Use `?` to propagate the error.
2. Define a custom `CalcError` enum with `DivisionByZero` and `Overflow(i64)` variants. Implement `Display` and `Error` for it. Write a `safe_divide(a: i64, b: i64) -> Result<i64, CalcError>` function.
3. Write a function that takes `&str`, parses it as an integer, then as a float if the integer parse fails, returning `Result<f64, Box<dyn Error>>`. Use `?` throughout.
4. Change `fn main()` to `fn main() -> Result<(), Box<dyn Error>>` and use `?` directly in main to propagate any error to the OS.
5. Add `thiserror` to a Cargo.toml, define an error enum with `#[derive(Error)]`, and use `#[error("...")]` and `#[from]` to replace a manually-written error type.

## Summary

Rust makes error handling explicit and exhaustive. Every fallible function declares its error type in its return type, and the caller must decide what to do with it. The `?` operator makes propagating errors as concise as ignoring them in other languages — but unlike ignore, it is intentional and type-safe.

Use `panic!` for bugs (invariant violations, programmer mistakes). Use `Result<T, E>` for expected failures (I/O, parsing, network, user input). In library code, always use `Result` — never panic on behalf of your callers. Define custom error types with `thiserror` for ergonomic, well-documented errors. Use `Box<dyn Error>` when you need a catch-all in scripts and `main`.

The result is that Rust programs handle errors explicitly at every layer, making production crashes far rarer and error paths far more visible than in languages with unchecked exceptions.
