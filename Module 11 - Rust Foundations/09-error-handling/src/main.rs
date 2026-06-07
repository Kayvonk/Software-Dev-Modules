// Module 11.09 — Error Handling
//
// Rust makes you handle errors EXPLICITLY. There are no unchecked exceptions
// that can silently propagate and crash your program in production.
//
// Rust has two categories of errors:
//
//   1. UNRECOVERABLE errors — panic!
//      Use when the program is in an invalid state and cannot continue.
//      Examples: index out of bounds, assertion failure, explicit invariant violation.
//      Panics unwind the stack and print an error message + backtrace.
//
//   2. RECOVERABLE errors — Result<T, E>
//      Use when failure is expected and callers should handle it.
//      Examples: file not found, network timeout, invalid user input, parse failure.
//      The caller MUST handle the Result before using the value.
//
// The ? operator propagates errors up the call stack concisely.
// thiserror makes defining custom error types ergonomic.

use std::fmt;
use std::num::ParseIntError;

fn main() {
    demonstrate_panic();
    demonstrate_result_basics();
    demonstrate_question_mark_operator();
    demonstrate_custom_errors();
    demonstrate_error_conversion();
    demonstrate_when_to_panic_vs_result();
}

// =========================================================
// panic! — Unrecoverable errors
// =========================================================

fn demonstrate_panic() {
    println!("=== panic! — Unrecoverable Errors ===");

    // panic! is for programmer errors — bugs in your code, not user input issues.
    // Panicking is NEVER the right response to invalid user input.

    // Common ways a panic can occur:

    // 1. Explicit panic!:
    // panic!("Something impossible happened");

    // 2. Array/vec out of bounds (in debug mode):
    let v = vec![1, 2, 3];
    // let x = v[99]; // would panic: index out of bounds: the len is 3 but the index is 99

    // 3. .unwrap() on None or Err:
    // let x: Option<i32> = None;
    // x.unwrap(); // would panic: called `Option::unwrap()` on a `None` value

    // 4. .expect("message") — like unwrap but with a custom message:
    // let x: Result<i32, &str> = Err("bad");
    // x.expect("should have succeeded"); // panics with "should have succeeded: bad"

    // Safe alternatives to direct indexing:
    let first = v.get(0); // returns Option<&i32>
    println!("First (safe): {:?}", first); // Some(1)

    let out_of_bounds = v.get(99); // returns None, doesn't panic
    println!("Out of bounds (safe): {:?}", out_of_bounds); // None

    // Assertions — panic if a condition is violated (for invariants in your code):
    let x = 5;
    assert!(x > 0, "x must be positive, got {}", x); // panic if x <= 0
    assert_eq!(x, 5, "x should be 5"); // panic if x != 5
    println!("Assertions passed.");

    // panic! vs process::exit:
    // - panic! unwinds the stack, runs destructors (Drop), prints a message
    // - process::exit immediately terminates the process, no cleanup
    // Prefer panic! for bugs; use process::exit only in specific CLI scenarios.
}

// =========================================================
// Result<T, E> — Recoverable errors
// =========================================================

// A function that can fail returns Result<T, E>:
// Ok(value)  — success, contains the value
// Err(error) — failure, contains the error

fn parse_positive_integer(s: &str) -> Result<u32, String> {
    // String::parse() returns Result<T, ParseIntError>
    let n: i64 = s.parse().map_err(|_| format!("'{}' is not a valid integer", s))?;
    // The ? at the end: if parse() returns Err, convert and RETURN the error immediately.

    if n < 0 {
        return Err(format!("{} is negative", n));
    }
    if n > u32::MAX as i64 {
        return Err(format!("{} is too large for u32", n));
    }

    Ok(n as u32)
}

fn demonstrate_result_basics() {
    println!("\n=== Result<T, E> Basics ===");

    let test_cases = vec!["42", "-5", "abc", "999999999999", "0"];

    for input in test_cases {
        match parse_positive_integer(input) {
            Ok(n) => println!("  '{}' => Ok({})", input, n),
            Err(e) => println!("  '{}' => Err({})", input, e),
        }
    }

    // Common Result methods:
    let ok: Result<i32, &str> = Ok(42);
    let err: Result<i32, &str> = Err("something went wrong");

    println!("\nResult methods:");
    println!("  ok.is_ok(): {}", ok.is_ok());
    println!("  err.is_err(): {}", err.is_err());
    println!("  ok.unwrap(): {}", ok.unwrap());          // panics on Err!
    println!("  err.unwrap_or(0): {}", err.unwrap_or(0));
    println!("  err.unwrap_or_else(|| -1): {}", err.unwrap_or_else(|_| -1));
    println!("  ok.map(|v| v * 2): {:?}", ok.map(|v| v * 2));
    println!("  ok.and_then(|v| if v > 0 {{ Ok(v) }} else {{ Err(\"neg\") }}): {:?}",
        ok.and_then(|v| if v > 0 { Ok(v) } else { Err("neg") }));
    println!("  err.map_err(|e| format!(\"Error: {{}}\", e)): {:?}",
        err.map_err(|e| format!("Error: {}", e)));

    // Collecting Results — Vec<Result> -> Result<Vec>:
    let results: Vec<Result<i32, _>> = vec!["1", "2", "3"]
        .iter()
        .map(|s| s.parse::<i32>())
        .collect();
    println!("  Collected results: {:?}", results);

    // Fail if ANY element fails:
    let all_ok: Result<Vec<i32>, _> = vec!["1", "2", "3"]
        .iter()
        .map(|s| s.parse::<i32>())
        .collect();
    println!("  All OK: {:?}", all_ok);

    let has_err: Result<Vec<i32>, _> = vec!["1", "abc", "3"]
        .iter()
        .map(|s| s.parse::<i32>())
        .collect();
    println!("  Has error: {:?}", has_err);
}

// =========================================================
// The ? Operator — Propagating errors
// =========================================================
// The ? operator is Rust's primary tool for error propagation.
// Written after a Result (or Option) expression, it means:
//   - If Ok(val): unwrap and return val (continue the function)
//   - If Err(e): convert the error with From::from and RETURN it immediately
//
// This replaces verbose match error handling with concise, readable code.

// Simulated file/network operations that can fail:
fn read_number_from_str(s: &str) -> Result<i32, ParseIntError> {
    let trimmed = s.trim();
    let n = trimmed.parse::<i32>()?; // ? propagates ParseIntError if it fails
    Ok(n)
}

fn double_number(s: &str) -> Result<i32, ParseIntError> {
    let n = read_number_from_str(s)?; // ? propagates any error from read_number_from_str
    Ok(n * 2)
}

fn compute(s1: &str, s2: &str) -> Result<i32, ParseIntError> {
    let a = double_number(s1)?; // if this fails, return Err immediately
    let b = double_number(s2)?; // if this fails, return Err immediately
    Ok(a + b)                   // only reaches here if both succeeded
}

// Without ?, the above would look like this (verbose):
fn double_number_verbose(s: &str) -> Result<i32, ParseIntError> {
    match read_number_from_str(s) {
        Ok(n) => Ok(n * 2),
        Err(e) => Err(e), // forward the error
    }
}

fn demonstrate_question_mark_operator() {
    println!("\n=== The ? Operator ===");

    println!("  compute(\"5\", \"3\"): {:?}", compute("5", "3"));    // Ok(16)
    println!("  compute(\"5\", \"x\"): {:?}", compute("5", "x"));    // Err(...)
    println!("  double_number(\" 7 \"): {:?}", double_number(" 7 ")); // handles whitespace

    // ? also works with Option:
    fn first_even(v: &[i32]) -> Option<i32> {
        let first = v.first()?; // returns None if vec is empty
        if first % 2 == 0 { Some(*first) } else { None }
    }

    println!("  first_even([2,3,4]): {:?}", first_even(&[2, 3, 4])); // Some(2)
    println!("  first_even([1,2,3]): {:?}", first_even(&[1, 2, 3])); // None (1 is odd)
    println!("  first_even([]): {:?}", first_even(&[]));             // None (empty)
}

// =========================================================
// Custom Error Types
// =========================================================
// For real applications, define your own error type.
// Implement std::error::Error and Display for it.
// The `thiserror` crate makes this ergonomic (shown below).

// A custom error type — implementing Error manually:
#[derive(Debug)]
enum AppError {
    ParseError(ParseIntError),
    ValidationError(String),
    NotFound(String),
}

// Must implement Display for the error message:
impl fmt::Display for AppError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            AppError::ParseError(e) => write!(f, "Parse error: {}", e),
            AppError::ValidationError(msg) => write!(f, "Validation error: {}", msg),
            AppError::NotFound(key) => write!(f, "Not found: {}", key),
        }
    }
}

// Implement the Error trait (required for std error interoperability):
impl std::error::Error for AppError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            AppError::ParseError(e) => Some(e), // chain errors
            _ => None,
        }
    }
}

// Implement From<ParseIntError> for AppError:
// This allows ? to auto-convert ParseIntError into AppError.
impl From<ParseIntError> for AppError {
    fn from(e: ParseIntError) -> Self {
        AppError::ParseError(e)
    }
}

fn parse_age(s: &str) -> Result<u8, AppError> {
    let n: i32 = s.parse()?; // ParseIntError auto-converted to AppError via From
    if n < 0 || n > 150 {
        return Err(AppError::ValidationError(format!("Age {} is out of range (0-150)", n)));
    }
    Ok(n as u8)
}

fn look_up_user(id: u32) -> Result<String, AppError> {
    match id {
        1 => Ok(String::from("Alice")),
        2 => Ok(String::from("Bob")),
        _ => Err(AppError::NotFound(format!("user with id {}", id))),
    }
}

fn demonstrate_custom_errors() {
    println!("\n=== Custom Error Types ===");

    let age_tests = vec!["25", "200", "abc", "-5"];
    for input in age_tests {
        match parse_age(input) {
            Ok(age) => println!("  Age '{}': valid => {}", input, age),
            Err(e) => println!("  Age '{}': {} (source: {:?})", input, e,
                e.source().map(|s| s.to_string())),
        }
    }

    for id in [1, 2, 99] {
        match look_up_user(id) {
            Ok(name) => println!("  User {}: {}", id, name),
            Err(e) => println!("  User {}: {}", id, e),
        }
    }

    // Using thiserror crate (shown as comments — add to Cargo.toml to use):
    // thiserror generates all the boilerplate automatically:
    //
    // use thiserror::Error;
    //
    // #[derive(Debug, Error)]
    // enum AppError {
    //     #[error("Parse error: {0}")]
    //     ParseError(#[from] ParseIntError),
    //
    //     #[error("Validation error: {0}")]
    //     ValidationError(String),
    //
    //     #[error("Not found: {0}")]
    //     NotFound(String),
    // }
    //
    // The #[error("...")] attribute generates Display.
    // The #[from] attribute generates From<ParseIntError>.
    // This is equivalent to the manual implementation above.
}

// =========================================================
// Error conversion with Box<dyn Error>
// =========================================================
// When dealing with MULTIPLE error types in one function,
// you can use Box<dyn std::error::Error> as a catch-all error type.
// This is common in main() and scripts where you want to propagate any error.

use std::error::Error;

fn read_and_parse() -> Result<i32, Box<dyn Error>> {
    // parse() returns ParseIntError
    // But our return type is Box<dyn Error>
    // The ? operator uses the From trait to convert: ParseIntError -> Box<dyn Error>
    let n: i32 = "42".parse()?;         // ParseIntError auto-boxed
    let m: f64 = "3.14".parse()?;       // ParseFloatError auto-boxed
    println!("  Parsed: {} and {:.2}", n, m);
    Ok(n + m as i32)
}

// main() can also return Result<(), Box<dyn Error>>:
// This allows using ? directly in main.
// fn main() -> Result<(), Box<dyn Error>> {
//     let n: i32 = "not a number".parse()?; // program exits with error message
//     println!("{}", n);
//     Ok(())
// }

fn demonstrate_error_conversion() {
    println!("\n=== Error Conversion ===");

    match read_and_parse() {
        Ok(result) => println!("  Result: {}", result),
        Err(e) => println!("  Error: {}", e),
    }
}

// =========================================================
// When to use panic! vs Result
// =========================================================

fn demonstrate_when_to_panic_vs_result() {
    println!("\n=== panic! vs Result — When to Use Each ===");

    println!(r#"
  Use panic! when:
  - The error represents a BUG in your code (wrong assumption, invalid state).
  - You are writing prototype/example code.
  - A test should fail.
  - A contract is violated that should never happen in a correct program.
  - Examples: assert!(index < len), array out of bounds, integer overflow.

  Use Result<T, E> when:
  - The error is an EXPECTED part of normal operation.
  - The caller should decide how to handle the failure.
  - The failure has nothing to do with a bug in your code.
  - Examples: file not found, network timeout, invalid user input,
              database connection failure, parse failure.

  Rules of thumb:
  - Library code (crates): ALWAYS use Result for fallible operations.
    Panicking in a library is rude — it takes down the caller's whole process.
  - Application code: Use Result for errors users cause, panic for programmer bugs.
  - Use .unwrap() and .expect() only when you KNOW the value is Ok/Some.
    Document WHY you know — e.g., unwrap() on a parse of a literal you wrote.
  - Prefer .expect("descriptive message") over .unwrap() so panics are diagnosable.
    "#);

    // Example of a correct unwrap (we KNOW this literal parses):
    let n: i32 = "42".parse().expect("literal '42' should always parse");
    println!("  Correct unwrap of literal: {}", n);

    // Example of using ? in a function that calls multiple fallible operations:
    fn process(input: &str) -> Result<String, AppError> {
        let age = parse_age(input)?;          // propagate if invalid
        let user = look_up_user(age as u32)?; // propagate if not found
        Ok(format!("User at age {}: {}", age, user))
    }

    println!("  process(\"1\"): {:?}", process("1")); // look up user with id=1
    println!("  process(\"99\"): {:?}", process("99")); // user 99 not found
    println!("  process(\"abc\"): {:?}", process("abc")); // parse error
}
