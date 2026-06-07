# Structs and Enums

## What You'll Learn
- How to define and use structs, including impl blocks and methods
- Tuple structs and unit structs
- Rust's powerful enums with data (algebraic data types)
- `Option<T>` — Rust's replacement for null
- `Result<T, E>` — Rust's built-in error value type
- The `#[derive]` attribute for common traits

## Explanation

### Structs: Grouping Related Data

A struct is a custom data type that groups related fields together under a single name. Unlike C structs, Rust structs can have methods defined in `impl` blocks. The `impl` block separates data definition from behavior, though they belong to the same type. Methods take `&self` (read), `&mut self` (modify), or `self` (consume) as their first parameter, controlling how the caller interacts with the instance.

Rust has three flavors of struct: regular structs with named fields (`struct Point { x: f64, y: f64 }`), tuple structs with positional fields (`struct Color(u8, u8, u8)`), and unit structs with no fields (`struct Marker`). Each serves a purpose: named structs for clarity, tuple structs for lightweight wrappers (especially for the "newtype" pattern, which creates distinct types from primitive values), and unit structs for marker types used with generics and traits.

### Enums in Rust are Different

Enums in C, Java, and C# are essentially named integers — they add readability but little else. Rust's enums are **algebraic data types**: each variant can carry different data. A `Message` enum might have a `Quit` variant with no data, a `Move` variant with `x` and `y` coordinates, a `Write` variant with a `String`, and a `ChangeColor` variant with three color bytes — all in one type.

This is enormously expressive. Instead of using a class hierarchy, a tagged union, or a combination of an enum and several optional fields (with the attendant null-checking), you define one enum and use `match` to handle each case. The `match` expression is **exhaustive** — the compiler requires you to handle every variant — so there is no "I forgot the null case" bug.

### Option and Result: Eliminating Entire Bug Classes

Two of Rust's most important types are `Option<T>` and `Result<T, E>`, both defined as enums in the standard library. `Option<T>` replaces null: instead of a value that might silently be null (and crash your program when you dereference it), you have a value that is explicitly either `Some(value)` or `None`, and the compiler forces you to handle both. You cannot call methods on an `Option` as if it were the inner value — you must unwrap it, match on it, or use one of its combinator methods.

`Result<T, E>` replaces exceptions: instead of throwing an error that might propagate up the call stack unchecked, you return either `Ok(value)` (success) or `Err(error)` (failure), and the compiler forces the caller to handle or propagate the error. This is why Rust programs are robust: the compiler won't let you ignore errors.

## Key Concepts

### Struct Definition and impl Block

```rust
#[derive(Debug, Clone, PartialEq)]  // auto-implement common traits
struct Point {
    x: f64,
    y: f64,
}

impl Point {
    // Associated function (called as Point::new(...)):
    fn new(x: f64, y: f64) -> Self {
        Self { x, y }  // `Self` = `Point`
    }

    // Method (immutable — reads data):
    fn distance_from_origin(&self) -> f64 {
        (self.x * self.x + self.y * self.y).sqrt()
    }

    // Method (mutable — modifies data):
    fn translate(&mut self, dx: f64, dy: f64) {
        self.x += dx;
        self.y += dy;
    }
}

let mut p = Point::new(3.0, 4.0);
println!("{:.1}", p.distance_from_origin()); // 5.0
p.translate(1.0, 1.0);
println!("{:?}", p); // Point { x: 4.0, y: 5.0 }
```

### Struct Update Syntax

```rust
let user1 = User { name: String::from("alice"), age: 30, active: true };

// Create user2 from user1, overriding only some fields:
let user2 = User {
    name: String::from("bob"), // override this field
    ..user1                    // copy/move remaining fields from user1
};
// Note: `user1.name` is moved into user2 (String is not Copy).
// user1.age and user1.active (Copy types) are copied — user1 is partially moved.
```

### Enums with Data

```rust
#[derive(Debug)]
enum Shape {
    Circle { radius: f64 },
    Rectangle { width: f64, height: f64 },
    Point,                              // no data
}

impl Shape {
    fn area(&self) -> f64 {
        match self {
            Shape::Circle { radius } => std::f64::consts::PI * radius * radius,
            Shape::Rectangle { width, height } => width * height,
            Shape::Point => 0.0,
        }
    }
}

let shapes: Vec<Shape> = vec![
    Shape::Circle { radius: 3.0 },
    Shape::Rectangle { width: 4.0, height: 5.0 },
    Shape::Point,
];

for s in &shapes {
    println!("{:?} area = {:.2}", s, s.area());
}
```

### Option<T> — No Null

```rust
// Defined in std as:
// enum Option<T> { Some(T), None }

fn divide(a: f64, b: f64) -> Option<f64> {
    if b == 0.0 { None } else { Some(a / b) }
}

// Must handle both cases:
match divide(10.0, 3.0) {
    Some(result) => println!("Result: {:.2}", result),
    None => println!("Division by zero"),
}

// Convenient methods:
let x: Option<i32> = Some(5);
let y: Option<i32> = None;

x.unwrap()             // 5 (panics if None)
x.unwrap_or(0)         // 5
y.unwrap_or(0)         // 0
x.map(|v| v * 2)       // Some(10)
x.filter(|v| *v > 3)   // Some(5)
x.is_some()            // true
y.is_none()            // true

// if let — handle just the Some case:
if let Some(val) = x {
    println!("Got: {}", val);
}

// ? operator (covered in 11.09) propagates None up:
fn double_first(v: &[i32]) -> Option<i32> {
    let first = v.first()?;  // returns None if empty
    Some(first * 2)
}
```

### Result<T, E> — Errors as Values

```rust
// Defined in std as:
// enum Result<T, E> { Ok(T), Err(E) }

use std::num::ParseIntError;

fn parse_positive(s: &str) -> Result<u32, String> {
    let n: i64 = s.parse().map_err(|e: ParseIntError| e.to_string())?;
    if n < 0 {
        Err(format!("{} is negative", n))
    } else {
        Ok(n as u32)
    }
}

match parse_positive("42") {
    Ok(n) => println!("Parsed: {}", n),
    Err(e) => println!("Error: {}", e),
}

// Methods mirror Option:
let ok: Result<i32, &str> = Ok(42);
let err: Result<i32, &str> = Err("oops");

ok.unwrap()             // 42 (panics on Err)
ok.unwrap_or(0)         // 42
err.unwrap_or(0)        // 0
ok.map(|v| v + 1)       // Ok(43)
ok.is_ok()              // true
err.is_err()            // true
```

### The #[derive] Attribute

```rust
#[derive(Debug)]      // enables {:?} and {:#?} printing
#[derive(Clone)]      // enables .clone()
#[derive(Copy)]       // makes the type Copy (only for small stack types)
#[derive(PartialEq)]  // enables == and !=
#[derive(Eq)]         // total equality (requires PartialEq)
#[derive(Hash)]       // allows use as HashMap key (requires Eq)
#[derive(Default)]    // enables Default::default() (zeroed/empty values)

// Multiple at once:
#[derive(Debug, Clone, PartialEq)]
struct Config {
    debug: bool,
    port: u16,
}
```

## Common Mistakes

**Mistake 1: Forgetting that struct update syntax can partially move.**
```rust
let s1 = User { name: String::from("alice"), age: 30 };
let s2 = User { ..s1 };      // name is MOVED from s1
println!("{}", s1.name);     // error: partially moved value
// Fix: clone before using update syntax, or copy the fields manually
```

**Mistake 2: Calling .unwrap() on an Option or Result without knowing it's Some/Ok.**
```rust
let x: Option<i32> = None;
let val = x.unwrap(); // PANICS: called `Option::unwrap()` on a `None` value
// Fix: use match, if let, unwrap_or, or the ? operator
```

**Mistake 3: Forgetting to make the struct mut to modify fields.**
```rust
let p = Point { x: 0.0, y: 0.0 };
p.x = 1.0; // error: cannot assign to `p.x`, as `p` is not declared as mutable
// Fix: let mut p = Point { ... };
```

**Mistake 4: Trying to use null in Rust.**
```rust
let name: String = null; // Rust has no null — this is a compile error
// Use Option<String>:
let name: Option<String> = None; // or Some(String::from("alice"))
```

## Try It

1. Define a `BankAccount` struct with `owner: String`, `balance: f64`. Add methods `deposit`, `withdraw` (return `Result<f64, String>` if insufficient funds), and `display`. Test withdrawing more than the balance.
2. Define an enum `Vehicle` with variants `Car { make: String, year: u32 }`, `Bicycle`, `Truck { payload_tons: f64 }`. Add a method `describe(&self) -> String`. Match over a `Vec<Vehicle>`.
3. Write a function `safe_divide(a: f64, b: f64) -> Option<f64>`. Chain it with `.map()` to double the result and `.unwrap_or(0.0)` for a default.
4. Create a struct that does NOT derive `Clone` and try to clone it — observe the error. Then add `#[derive(Clone)]` and confirm it works.
5. Implement a simple `LinkedList` enum: `enum List { Cons(i32, Box<List>), Nil }` and a method to sum all values.

## Summary

Structs group related data and define methods via `impl` blocks. Enums in Rust are algebraic data types — each variant can carry different data, making them far more powerful than enums in most languages. Together they let you model your domain precisely and safely.

`Option<T>` replaces null: the compiler forces you to handle the `None` case before using the value, eliminating null pointer exceptions by design. `Result<T, E>` replaces exceptions: errors are values you must explicitly handle or propagate, making error paths visible in the code. These two enums alone prevent enormous categories of bugs that plague programs written in other languages.
