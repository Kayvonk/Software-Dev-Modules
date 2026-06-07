# Pattern Matching

## What You'll Learn
- The `match` expression and its exhaustiveness guarantee
- Matching on enums, integers, characters, ranges, and tuples
- Destructuring structs and tuples inside patterns
- `if let` and `while let` for concise single-case matching
- The `matches!` macro for boolean pattern tests
- Match guards for conditional patterns
- The `@` binding operator

## Explanation

### What Makes Rust's Pattern Matching Special?

Pattern matching exists in many languages, but Rust's is exceptional for one key reason: it is **exhaustive**. When you write a `match` expression, the Rust compiler verifies that every possible case is covered. If you forget to handle a variant, a value range, or a possible state, the compiler rejects your code with a clear error message telling you exactly what you missed.

This is a direct answer to one of the most common bugs in software: "I forgot to handle the null case," "I didn't know this enum had a new variant," or "I assumed the code would never reach this branch." In Rust, forgetting a case is impossible — the compiler catches it at compile time. When a new variant is added to an enum and existing `match` expressions no longer cover all cases, every match site becomes a compile error, forcing the developer to update each one.

### Pattern Matching Replaces Switch, Null Checks, and Type Checks

In other languages, you might use a combination of `switch` statements, `instanceof` checks, `if (x != null)` guards, and getter methods to work with a value that could be one of several things. In Rust, you express this directly: define an enum where each variant represents a possibility, and use `match` to handle each one. The compiler ensures you haven't missed anything. You can destructure the data inside each variant directly in the pattern — no casting, no getter calls, no null checks.

`if let` is the shorthand for when you only care about one specific pattern and want to ignore all others. `while let` drives loops that continue as long as a value keeps matching a pattern — the most common use is consuming a stack or a channel until it's empty.

### Pattern Matching Integrates with the Type System

Rust's patterns don't just check values — they interact deeply with the type system. When you match on an `Option<T>`, you get the inner `T` value directly in the `Some(x)` arm. When you match on a struct, you can destructure its fields by name. When you match on a reference, you can bind to the inner value. The type system and the pattern system work together to make unsafe access impossible — you cannot use a value from an enum arm unless you've matched on that arm.

## Key Concepts

### Basic match

```rust
let number = 7;
let text = match number {
    1 => "one",
    2 | 3 => "two or three",    // | = OR
    4..=6 => "four through six", // ..= inclusive range
    n => format!("other: {}", n) // bind to variable
};

// EXHAUSTIVE — this would NOT compile without the last arm:
// error: non-exhaustive patterns: 4_i32..=i32::MAX and others not covered
```

### Matching on Enums

```rust
#[derive(Debug)]
enum Command {
    Quit,
    Move { x: i32, y: i32 },
    Print(String),
}

let cmd = Command::Move { x: 5, y: 10 };

match cmd {
    Command::Quit => println!("Quitting"),
    Command::Move { x, y } => println!("Move to ({}, {})", x, y),
    Command::Print(msg) => println!("Print: {}", msg),
}
// All three variants handled — compiler is satisfied.
// Add a new variant to Command and this becomes a compile error.
```

### Destructuring

```rust
// Tuple:
let (x, y, z) = (1, 2, 3);

// Struct:
struct Point { x: i32, y: i32 }
let p = Point { x: 3, y: 7 };
let Point { x, y } = p;

// In match:
match p {
    Point { x: 0, y } => println!("On y-axis at {}", y),
    Point { x, y: 0 } => println!("On x-axis at {}", x),
    Point { x, y }    => println!("At ({}, {})", x, y),
}

// Ignore fields with ..:
match p {
    Point { x, .. } => println!("x = {}", x),
}

// Nested:
let ((a, b), (c, d)) = ((1, 2), (3, 4));
```

### if let — Concise Single-Case Matching

```rust
// Instead of:
match config {
    Some(val) => println!("Config: {}", val),
    _ => (),
}

// Write:
if let Some(val) = config {
    println!("Config: {}", val);
}

// With else:
if let Some(val) = config {
    println!("Config: {}", val);
} else {
    println!("No config");
}

// Works with any pattern, not just Option:
if let Ok(n) = "42".parse::<i32>() {
    println!("Parsed: {}", n);
}
```

### while let — Pattern-Driven Loops

```rust
let mut stack = vec![1, 2, 3];

while let Some(top) = stack.pop() {
    println!("{}", top); // prints 3, 2, 1
}
// Loop ends when pop() returns None (stack is empty)

// Common in async/concurrent code:
// while let Ok(msg) = receiver.recv() { handle(msg); }
```

### matches! Macro

```rust
// Returns true/false based on whether a pattern matches:
let c = 'a';
assert!(matches!(c, 'a'..='z'));         // true
assert!(matches!(c, 'A'..='Z'));         // false

let x: Option<u32> = Some(5);
assert!(matches!(x, Some(n) if n > 3)); // true — with guard

// Useful in filter:
let opts = vec![Some(1), None, Some(3)];
let somes: Vec<_> = opts.iter()
    .filter(|x| matches!(x, Some(_)))
    .collect();
```

### Match Guards

```rust
let pair = (2, -2);
match pair {
    (x, y) if x == y      => println!("Equal"),
    (x, y) if x + y == 0  => println!("Sum to zero"), // this arm matches
    _                      => println!("Other"),
}

// Guard with binding:
let num: Option<i32> = Some(4);
match num {
    Some(n) if n % 2 == 0 => println!("Even Some: {}", n),
    Some(n)               => println!("Odd Some: {}", n),
    None                  => println!("None"),
}
```

### @ Bindings — Bind and Test

```rust
let n = 15;
match n {
    x @ 1..=12  => println!("Digit or month: {}", x),
    x @ 13..=19 => println!("Teen: {}", x),
    x           => println!("Other: {}", x),
}
// Without @, you'd have to match the range separately from capturing the value.
```

## Common Mistakes

**Mistake 1: Non-exhaustive match — forgetting a case.**
```rust
enum Color { Red, Green, Blue }
let c = Color::Green;
match c {
    Color::Red   => println!("red"),
    Color::Green => println!("green"),
    // error: non-exhaustive patterns: `Blue` not covered
}
// Fix: add Color::Blue arm, or add _ => () to ignore remaining cases
```

**Mistake 2: Using `if let` when exhaustiveness matters.**
```rust
// if let silently ignores non-matching cases.
// If you need to handle ALL cases, use match.
if let Color::Red = color { ... } // Green and Blue are silently ignored
```

**Mistake 3: Matching on a moved value.**
```rust
let s = String::from("hello");
match s {
    x => println!("{}", x),
}
// println!("{}", s); // error: s was moved into the match
// Fix: match on a reference: match &s { x => println!("{}", x) }
```

**Mistake 4: Trying to use non-inclusive ranges in match.**
```rust
match n {
    0..10 => "less than 10", // error: exclusive ranges in patterns are experimental
}
// Fix: use ..= (inclusive):
match n {
    0..=9 => "less than 10",
    _ => "10 or more",
}
```

**Mistake 5: Forgetting that match arms must have the same type.**
```rust
let x = match n {
    1 => "one",   // &str
    _ => 42,      // i32 — error: mismatched types
};
// Fix: ensure all arms return the same type
```

## Try It

1. Write a function `classify_number(n: i32) -> &'static str` that returns "negative", "zero", "small positive" (1-9), "large positive" using a match expression.
2. Define a `TrafficLight` enum with `Red`, `Yellow`, `Green`. Write a `duration_seconds` method using match. Add a new `BlinkingRed` variant and observe that all existing match sites become errors.
3. Write a function that takes an `Option<Vec<i32>>` and returns the sum of the inner vec, or 0 if None. Use both match and if let — compare readability.
4. Use `while let` to drain a `VecDeque<String>` until it's empty, printing each item.
5. Use match guards to implement a simple FizzBuzz in a single match expression.

## Summary

Pattern matching in Rust is exhaustive — the compiler guarantees every case is handled. `match` works on enums, ranges, tuples, and structs, and supports destructuring, guards, and `@` bindings in a single expression. `if let` and `while let` offer concise alternatives when you only care about one pattern. The `matches!` macro reduces verbose match expressions to a single boolean.

The exhaustiveness guarantee means that pattern matching forces you to handle every possible case — no more "forgot to handle null" bugs, no more unhandled enum variants silently falling through. When you add a new variant to an enum, every match site in your entire codebase becomes a compile error until updated. This is the correct behavior: adding a case to a type should force you to think about what that new case means in every context where it appears.
