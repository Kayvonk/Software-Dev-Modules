// Module 11.08 — Traits
//
// A trait defines shared behavior — a set of methods that a type must implement.
// Traits are similar to interfaces in Java/C# or protocols in Swift.
// But Rust traits are more powerful: they can have default implementations,
// be used as bounds on generic functions, and even be used as dynamic dispatch types.
//
// "Any type that implements this trait can do X."
//
// Traits enable Rust's polymorphism WITHOUT inheritance.
// Rust has no class hierarchy. Instead, you compose behavior through traits.

use std::fmt;

fn main() {
    demonstrate_basic_traits();
    demonstrate_default_implementations();
    demonstrate_trait_bounds();
    demonstrate_standard_traits();
    demonstrate_trait_objects();
    demonstrate_operator_overloading();
}

// =========================================================
// Defining and Implementing a Trait
// =========================================================

// Define a trait: a collection of method signatures (and optionally, bodies).
trait Greet {
    // Required method — must be implemented by each type
    fn hello(&self) -> String;

    // Optional method — has a default implementation
    // Types can override this, or use the default.
    fn goodbye(&self) -> String {
        String::from("Goodbye!")
    }

    // Default that calls required methods:
    fn greet_fully(&self) {
        println!("{}", self.hello());
        println!("{}", self.goodbye());
    }
}

struct English;
struct Spanish;
struct Robot {
    model: String,
}

// Implement the trait for English:
impl Greet for English {
    fn hello(&self) -> String {
        String::from("Hello!")
    }
    // goodbye() and greet_fully() use the defaults
}

// Implement the trait for Spanish:
impl Greet for Spanish {
    fn hello(&self) -> String {
        String::from("Hola!")
    }
    fn goodbye(&self) -> String {
        String::from("Adios!") // override the default
    }
}

// Implement the trait for Robot (overrides all methods):
impl Greet for Robot {
    fn hello(&self) -> String {
        format!("BEEP BOOP. I AM {}.", self.model)
    }
    fn goodbye(&self) -> String {
        format!("SHUTTING DOWN {}.", self.model)
    }
}

fn demonstrate_basic_traits() {
    println!("=== Basic Traits ===");

    let en = English;
    let es = Spanish;
    let bot = Robot { model: String::from("R2D2") };

    // All three types implement Greet, so all can call these methods:
    println!("English: {}", en.hello());
    println!("English goodbye: {}", en.goodbye()); // uses default

    println!("Spanish: {}", es.hello());
    println!("Spanish goodbye: {}", es.goodbye()); // uses override

    bot.greet_fully(); // uses Robot's implementations
}

// =========================================================
// A More Realistic Trait — Summarizable content
// =========================================================

trait Summary {
    fn summarize_author(&self) -> String;

    // Default implementation that calls the required method:
    fn summarize(&self) -> String {
        format!("(Read more from {}...)", self.summarize_author())
    }
}

#[derive(Debug)]
struct NewsArticle {
    headline: String,
    author: String,
    content: String,
}

#[derive(Debug)]
struct Tweet {
    username: String,
    content: String,
}

impl Summary for NewsArticle {
    fn summarize_author(&self) -> String {
        self.author.clone()
    }
    // Override the default summarize:
    fn summarize(&self) -> String {
        format!("{}, by {} — {}", self.headline, self.author, &self.content[..50.min(self.content.len())])
    }
}

impl Summary for Tweet {
    fn summarize_author(&self) -> String {
        format!("@{}", self.username)
    }
    // Uses default summarize() which calls summarize_author()
}

fn demonstrate_default_implementations() {
    println!("\n=== Default Implementations ===");

    let article = NewsArticle {
        headline: String::from("Rust is the Most Loved Language"),
        author: String::from("Jane Doe"),
        content: String::from("For the eighth year running, Rust tops the survey."),
    };

    let tweet = Tweet {
        username: String::from("rustlang"),
        content: String::from("Exciting new features in Rust 2024 edition!"),
    };

    println!("Article: {}", article.summarize());
    println!("Tweet: {}", tweet.summarize()); // uses default
}

// =========================================================
// Trait Bounds — Generic functions constrained by traits
// =========================================================

// This function works with ANY type that implements Summary:
// fn notify(item: &impl Summary) — shorthand syntax (impl Trait)
fn notify(item: &impl Summary) {
    println!("Breaking news! {}", item.summarize());
}

// Equivalent using a generic with trait bound syntax (more flexible for complex cases):
fn notify_generic<T: Summary>(item: &T) {
    println!("Breaking (generic): {}", item.summarize());
}

// Multiple trait bounds with +:
fn notify_debug<T: Summary + fmt::Debug>(item: &T) {
    println!("Debug view: {:?}", item);
    println!("Summary: {}", item.summarize());
}

// Where clause — cleaner for complex bounds:
fn complex_function<T, U>(t: &T, u: &U) -> String
where
    T: Summary + fmt::Debug,
    U: fmt::Display + Clone,
{
    format!("{:?} | {}", t, u)
}

// Return a type that implements a trait (impl Trait in return position):
fn create_summarizable() -> impl Summary {
    Tweet {
        username: String::from("rust_lang"),
        content: String::from("Traits are awesome!"),
    }
    // The caller gets something that implements Summary,
    // but doesn't know the concrete type.
    // NOTE: you can only return ONE concrete type from such a function —
    // you can't conditionally return a Tweet or a NewsArticle.
    // For that, use trait objects (Box<dyn Summary>).
}

fn demonstrate_trait_bounds() {
    println!("\n=== Trait Bounds ===");

    let article = NewsArticle {
        headline: String::from("Generics are powerful"),
        author: String::from("Alice"),
        content: String::from("Generics let you write code that works for many types."),
    };
    let tweet = Tweet {
        username: String::from("alice"),
        content: String::from("Learning Rust traits today!"),
    };

    notify(&article);
    notify(&tweet);
    notify_generic(&article);
    notify_debug(&tweet);

    let s = create_summarizable();
    println!("Created: {}", s.summarize());
}

// =========================================================
// Common Standard Library Traits
// =========================================================

// --- Display: Custom string formatting with {} ---
#[derive(Debug, Clone, PartialEq)]
struct Temperature {
    celsius: f64,
}

impl Temperature {
    fn new(celsius: f64) -> Self {
        Self { celsius }
    }
    fn to_fahrenheit(&self) -> f64 {
        self.celsius * 9.0 / 5.0 + 32.0
    }
}

// Implementing Display allows println!("{}", temp)
impl fmt::Display for Temperature {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{:.1}°C ({:.1}°F)", self.celsius, self.to_fahrenheit())
    }
}

// --- Iterator: Make your type work with for loops and all iterator methods ---
struct Counter {
    count: u32,
    max: u32,
}

impl Counter {
    fn new(max: u32) -> Self {
        Self { count: 0, max }
    }
}

// Implementing Iterator gives you for loops AND map/filter/fold/collect/etc. for free:
impl Iterator for Counter {
    type Item = u32; // The type that the iterator yields

    fn next(&mut self) -> Option<Self::Item> {
        if self.count < self.max {
            self.count += 1;
            Some(self.count)
        } else {
            None // signals end of iteration
        }
    }
}

// --- From/Into: Type conversions ---
#[derive(Debug)]
struct Celsius(f64);

#[derive(Debug)]
struct Fahrenheit(f64);

impl From<Celsius> for Fahrenheit {
    fn from(c: Celsius) -> Self {
        Fahrenheit(c.0 * 9.0 / 5.0 + 32.0)
    }
}
// Implementing From<A> for B automatically gives you Into<B> for A.

fn demonstrate_standard_traits() {
    println!("\n=== Standard Traits ===");

    // Display:
    let temp = Temperature::new(100.0);
    println!("Temperature: {}", temp);   // uses Display
    println!("Debug: {:?}", temp);        // uses Debug (derived)

    // Clone:
    let temp2 = temp.clone();
    println!("Cloned: {}", temp2);

    // PartialEq:
    println!("Equal: {}", temp == temp2);
    println!("Not equal: {}", temp != Temperature::new(0.0));

    // Iterator:
    let counter = Counter::new(5);
    let sum: u32 = counter.sum(); // .sum() comes for free from Iterator!
    println!("Counter sum 1-5: {}", sum);

    // All iterator methods work automatically:
    let evens: Vec<u32> = Counter::new(10)
        .filter(|n| n % 2 == 0)
        .collect();
    println!("Even numbers 1-10: {:?}", evens);

    let squared: Vec<u32> = Counter::new(5)
        .map(|n| n * n)
        .collect();
    println!("Squares 1-5: {:?}", squared);

    // for loop works too (calls next() internally):
    print!("Counter: ");
    for n in Counter::new(5) {
        print!("{} ", n);
    }
    println!();

    // From/Into:
    let boiling = Celsius(100.0);
    let f: Fahrenheit = boiling.into(); // uses the From impl via Into
    println!("100°C = {:?}", f);

    let freezing = Celsius(0.0);
    let f2 = Fahrenheit::from(freezing); // direct From usage
    println!("0°C = {:?}", f2);
}

// =========================================================
// Trait Objects — Dynamic Dispatch
// =========================================================
// Sometimes you need a collection of DIFFERENT types that all implement the same trait.
// You can't use Vec<T: Summary> because each element could be a different size.
// Solution: Box<dyn Trait> — heap-allocate the values, store a pointer.
//
// dyn Trait = dynamic dispatch (vtable, like C++ virtual functions)
// impl Trait = static dispatch (compiled to each concrete type, faster)

fn demonstrate_trait_objects() {
    println!("\n=== Trait Objects (dyn Trait) ===");

    // This vec holds DIFFERENT types (NewsArticle and Tweet) through a common trait:
    let items: Vec<Box<dyn Summary>> = vec![
        Box::new(NewsArticle {
            headline: String::from("Trait objects enable heterogeneous collections"),
            author: String::from("Bob"),
            content: String::from("Box<dyn Trait> lets you mix types in a Vec."),
        }),
        Box::new(Tweet {
            username: String::from("carol"),
            content: String::from("Loving dynamic dispatch!"),
        }),
    ];

    for item in &items {
        println!("Summary: {}", item.summarize());
    }

    // In contrast, impl Trait in function parameters is STATIC dispatch:
    // The compiler generates a separate version for each concrete type.
    // This is faster (no vtable lookup) but requires knowing the type at compile time.

    // When to use dyn Trait vs impl Trait:
    // - impl Trait: when the concrete type is known at compile time (prefer this)
    // - dyn Trait:  when you need to store different types together,
    //               or when the concrete type is only known at runtime
}

// =========================================================
// Operator Overloading via Traits
// =========================================================
// Rust operator overloading is done by implementing traits from std::ops.

use std::ops::Add;

#[derive(Debug, Clone, Copy, PartialEq)]
struct Vec2 {
    x: f64,
    y: f64,
}

impl Vec2 {
    fn new(x: f64, y: f64) -> Self {
        Self { x, y }
    }
    fn length(&self) -> f64 {
        (self.x * self.x + self.y * self.y).sqrt()
    }
}

// Implement + operator via the Add trait:
impl Add for Vec2 {
    type Output = Vec2;
    fn add(self, other: Vec2) -> Vec2 {
        Vec2 {
            x: self.x + other.x,
            y: self.y + other.y,
        }
    }
}

// Implement {} formatting via Display:
impl fmt::Display for Vec2 {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "({:.1}, {:.1})", self.x, self.y)
    }
}

fn demonstrate_operator_overloading() {
    println!("\n=== Operator Overloading via Traits ===");

    let v1 = Vec2::new(1.0, 2.0);
    let v2 = Vec2::new(3.0, 4.0);
    let v3 = v1 + v2; // uses our Add implementation

    println!("{} + {} = {}", v1, v2, v3);
    println!("Length of {}: {:.2}", v3, v3.length());
}
