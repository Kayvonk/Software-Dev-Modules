# Traits

## What You'll Learn
- How to define and implement traits
- Default method implementations
- Trait bounds for generic functions (`T: Trait`)
- The `impl Trait` and `where` clause syntax
- Common standard library traits: `Display`, `Debug`, `Clone`, `PartialEq`, `Iterator`
- Trait objects (`dyn Trait`) for dynamic dispatch
- How Rust uses traits for operator overloading

## Explanation

### What is a Trait?

A trait is a collection of methods that defines shared behavior. Any type can implement any number of traits. When a type implements a trait, it commits to providing implementations for all the required methods in that trait. This is the same concept as an interface in Java or C#, or a protocol in Swift — but with important additions.

Traits in Rust can have **default implementations**: a method defined in the trait body that types can use as-is or override. This is more powerful than a Java interface (which in its original form required all methods to be abstract) and provides a form of code reuse without inheritance. A new type that implements a trait gets all the default-implemented methods for free, and can selectively override only the ones it needs to customize.

Traits are the mechanism for **all polymorphism in Rust**. There is no class hierarchy, no `extends`, no virtual inheritance. Instead, you describe what a type can *do* via traits, and write generic code that works with any type that provides those capabilities.

### Generic Functions and Trait Bounds

A generic function with a trait bound works with any type that implements that trait. The compiler generates a specialized version of the function for each concrete type used (monomorphization), meaning there is no runtime overhead — it is as fast as if you had written a separate function for each type. This is **static dispatch** or **zero-cost abstraction**: the abstraction exists only in source code, not in the compiled binary.

The `impl Trait` syntax (`fn f(x: &impl Summary)`) and the generic bound syntax (`fn f<T: Summary>(x: &T)`) are equivalent for simple cases. The generic syntax is required when you need to reference the type parameter multiple times (e.g., when two parameters must be the same type) or when using the `where` clause for complex bounds.

### The Difference Between impl Trait and dyn Trait

`impl Trait` in a function parameter means the compiler knows the exact type at compile time and generates specialized code — static dispatch, zero runtime overhead. `dyn Trait` (a trait object) means the exact type is determined at runtime, using a vtable (pointer to method implementations) — dynamic dispatch, with a small runtime cost per call.

Use `impl Trait` by default. Use `Box<dyn Trait>` when you need a heterogeneous collection of different types that all implement the same trait, or when the concrete type is not known until runtime.

## Key Concepts

### Defining and Implementing a Trait

```rust
trait Animal {
    // Required method — must be implemented:
    fn name(&self) -> &str;

    // Default method — can be overridden:
    fn sound(&self) -> String {
        String::from("...")
    }

    // Default that uses required methods:
    fn describe(&self) -> String {
        format!("I am a {} and I say '{}'", self.name(), self.sound())
    }
}

struct Dog;
struct Cat;

impl Animal for Dog {
    fn name(&self) -> &str { "dog" }
    fn sound(&self) -> String { String::from("Woof") }
}

impl Animal for Cat {
    fn name(&self) -> &str { "cat" }
    // Uses default sound() implementation ("...")
}

let d = Dog;
let c = Cat;
println!("{}", d.describe()); // "I am a dog and I say 'Woof'"
println!("{}", c.describe()); // "I am a cat and I say '...'"
```

### Trait Bounds

```rust
// impl Trait syntax (shorthand):
fn print_summary(item: &impl Summary) {
    println!("{}", item.summarize());
}

// Generic bound syntax (equivalent, more flexible):
fn print_summary<T: Summary>(item: &T) {
    println!("{}", item.summarize());
}

// Multiple bounds with +:
fn print_debug_summary<T: Summary + fmt::Debug>(item: &T) {
    println!("{:?}", item);
    println!("{}", item.summarize());
}

// Where clause (cleaner for complex bounds):
fn complex<T, U>(t: T, u: U)
where
    T: Summary + Clone,
    U: fmt::Display + fmt::Debug,
{
    println!("{}", t.summarize());
    println!("{}", u);
}

// Return impl Trait (caller gets something that implements the trait):
fn make_summary() -> impl Summary {
    Tweet { username: String::from("user"), content: String::from("hi") }
}
```

### Key Standard Library Traits

```rust
// Display — custom {} formatting
use std::fmt;
impl fmt::Display for MyType {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "MyType({})", self.value)
    }
}

// Debug — {:?} formatting (usually derived):
#[derive(Debug)]
struct Point { x: f64, y: f64 }

// Clone — .clone() deep copy:
#[derive(Clone)]
struct Config { debug: bool }

// Copy — implicit copy on assignment (for small stack types):
#[derive(Copy, Clone)]
struct Pixel { r: u8, g: u8, b: u8 }

// PartialEq — == and != operators:
#[derive(PartialEq)]
struct Version { major: u32, minor: u32 }

// Iterator — for loops, map, filter, fold, collect, and 70+ more methods:
impl Iterator for Counter {
    type Item = u32;
    fn next(&mut self) -> Option<u32> {
        // return Some(next_item) or None when done
    }
}
// Implementing just next() gives you ALL iterator adapters for free!

// From/Into — type conversions:
impl From<Celsius> for Fahrenheit {
    fn from(c: Celsius) -> Self { Fahrenheit(c.0 * 9.0/5.0 + 32.0) }
}
// Auto-provides: let f: Fahrenheit = celsius.into();

// Default — zero/empty initialization:
#[derive(Default)]
struct Config { debug: bool, port: u16 } // bool defaults to false, u16 to 0
let c = Config::default(); // Config { debug: false, port: 0 }
```

### Trait Objects (dyn Trait)

```rust
// Heterogeneous collection of types sharing a trait:
let shapes: Vec<Box<dyn Shape>> = vec![
    Box::new(Circle { radius: 3.0 }),
    Box::new(Rectangle { width: 4.0, height: 5.0 }),
    Box::new(Triangle { base: 6.0, height: 2.0 }),
];

for shape in &shapes {
    println!("Area: {:.2}", shape.area()); // dynamic dispatch
}

// Dynamic dispatch cost: one extra pointer dereference per method call.
// Not measurable in most real-world code, but consider static dispatch first.

// Trait objects can also be parameters:
fn total_area(shapes: &[Box<dyn Shape>]) -> f64 {
    shapes.iter().map(|s| s.area()).sum()
}
```

### Operator Overloading

```rust
use std::ops::{Add, Sub, Mul, Neg};

#[derive(Debug, Clone, Copy)]
struct Vec2 { x: f64, y: f64 }

impl Add for Vec2 {
    type Output = Self;
    fn add(self, other: Self) -> Self {
        Self { x: self.x + other.x, y: self.y + other.y }
    }
}

// Now you can use +: let v3 = v1 + v2;
// Similarly: Sub for -, Mul for *, Neg for unary -, etc.
// Index/IndexMut for [], Deref/DerefMut for *, etc.
```

## Common Mistakes

**Mistake 1: Forgetting to import the trait before calling its methods.**
```rust
use std::io::Write; // must import Write to call .write_all()
let mut buf: Vec<u8> = Vec::new();
buf.write_all(b"hello").unwrap();
// Without `use std::io::Write`, you get: method not found in `Vec<u8>`
```

**Mistake 2: Mixing up impl Trait and dyn Trait.**
```rust
// impl Trait in return position: ONE concrete type, decided at compile time
fn make_animal() -> impl Animal { Dog } // can only return Dog

// dyn Trait in return position: can return different types at runtime
fn make_animal(kind: &str) -> Box<dyn Animal> {
    if kind == "dog" { Box::new(Dog) } else { Box::new(Cat) }
}
```

**Mistake 3: Object-safety violations with dyn Trait.**
```rust
trait Bad {
    fn copy_self(&self) -> Self; // NOT object-safe — Self in return position
}
// Cannot use `dyn Bad` — the compiler doesn't know the size of Self.
// Fix: use generics (impl Bad) instead of trait objects, or restructure the trait.
```

**Mistake 4: Orphan rule — can't implement foreign traits for foreign types.**
```rust
// You CANNOT implement Display for Vec<T> — both are from std.
// You can only implement a trait for a type if:
//   - You defined the trait, OR
//   - You defined the type
// This prevents conflicting implementations across crates.
```

## Try It

1. Define a `Shape` trait with `area(&self) -> f64` and `perimeter(&self) -> f64`. Implement it for `Circle`, `Rectangle`, and `Triangle`. Write a function that takes `&impl Shape` and prints both.
2. Add a default `describe` method to `Shape` that prints "This shape has area X and perimeter Y."
3. Create a `Vec<Box<dyn Shape>>` with mixed shape types. Compute the total area using `.iter().map().sum()`.
4. Implement the `Iterator` trait for a `Fibonacci` struct. Use it with `.take(10).collect::<Vec<_>>()`.
5. Implement `Display` for your `Rectangle` struct so it prints like `Rectangle(4.0 x 6.0)`.
6. Implement the `Add` operator for a `Money` struct (with `amount: i64` in cents). Test that `Money(100) + Money(50) == Money(150)`.

## Summary

Traits define shared behavior — the methods a type must implement to be considered "a thing that can do X." They enable generic programming (write code once, works for any type that implements the trait), code reuse via default implementations, and polymorphism without inheritance.

The standard library's most important traits — `Display`, `Debug`, `Clone`, `PartialEq`, `Iterator`, `From`/`Into` — integrate directly with the language. Implementing `Iterator` gives you 70+ methods for free. Implementing `Display` makes your type work with `println!`. Implementing `From` makes your type work with `.into()`.

Use `impl Trait` for static dispatch (the default — zero overhead). Use `Box<dyn Trait>` when you need to store different concrete types at runtime. Traits are the foundation of Rust's type system: almost every advanced Rust feature (closures, iterators, async/await, error handling) is built on traits.
