// Module 11.06 — Structs and Enums
//
// Structs and enums are Rust's primary tools for defining custom data types.
// Together they form the foundation of Rust's type system.
//
// STRUCTS: Group related fields into a named type.
// ENUMS:   Define a type that can be one of several variants — each variant
//          can carry different data. This is called an "algebraic data type."
//
// Rust's enums are FAR more powerful than enums in C, Java, or C#.
// Instead of just naming integers, Rust enums can CARRY DATA.
// This replaces the need for tagged unions, null checks, and exception types.

fn main() {
    demonstrate_structs();
    demonstrate_tuple_structs();
    demonstrate_unit_structs();
    demonstrate_enums();
    demonstrate_option();
    demonstrate_result();
}

// =========================================================
// STRUCTS
// =========================================================

// A struct groups related fields under a single named type.
// Each field has a name and a type.
struct User {
    username: String,
    email: String,
    active: bool,
    login_count: u32,
}

// Structs can also hold references, but then need lifetime annotations (Module 11.05).
// For simplicity here, we use owned Strings.

// You define methods and associated functions in an `impl` block.
impl User {
    // ASSOCIATED FUNCTION (like a static method in other languages):
    // Does NOT take self as a parameter. Called with User::new(...)
    fn new(username: String, email: String) -> User {
        User {
            username,       // field init shorthand: same as username: username,
            email,          // same as email: email,
            active: true,
            login_count: 0,
        }
    }

    // METHOD: takes &self (immutable borrow of the instance)
    // &self is shorthand for self: &User
    fn display(&self) {
        println!("User: {} ({}), active: {}, logins: {}",
            self.username, self.email, self.active, self.login_count);
    }

    // METHOD: takes &mut self to modify the instance
    fn increment_login(&mut self) {
        self.login_count += 1;
    }

    // METHOD: takes self (consumes the instance — moves it)
    // Use this when the method should destroy or transform the value.
    fn deactivate(mut self) -> User {
        self.active = false;
        self // return the modified user (still owned)
    }

    fn is_active(&self) -> bool {
        self.active
    }
}

fn demonstrate_structs() {
    println!("=== Structs ===");

    // Create an instance using struct literal syntax:
    let mut user1 = User {
        username: String::from("alice"),
        email: String::from("alice@example.com"),
        active: true,
        login_count: 0,
    };

    // Access fields with dot notation:
    println!("Username: {}", user1.username);
    user1.login_count += 1; // whole struct must be mut to mutate any field

    // Using the associated function (constructor):
    let mut user2 = User::new(
        String::from("bob"),
        String::from("bob@example.com"),
    );

    // Using methods:
    user2.display();
    user2.increment_login();
    user2.increment_login();
    user2.display();

    println!("Is active: {}", user2.is_active());

    // Struct update syntax — create a new struct from an existing one.
    // Copies the fields not listed, MOVES the rest.
    let user3 = User {
        email: String::from("alice2@example.com"),
        ..user1 // copy remaining fields from user1
        // WARNING: user1.username is MOVED here (String is not Copy).
        // user1.email is moved. user1.active and login_count are copied.
        // After this, user1 is partially moved — you can still use
        // user1.active and user1.login_count, but NOT user1.username or user1.email.
    };
    println!("User3 username: {}, email: {}", user3.username, user3.email);

    // Struct debug printing (requires #[derive(Debug)]):
    // See Rectangle example below.

    // Using the consuming method:
    let user4 = User::new(String::from("carol"), String::from("carol@example.com"));
    let deactivated = user4.deactivate(); // user4 is consumed (moved into the method)
    // println!("{}", user4.username); // error: user4 was moved
    println!("Deactivated: {} active={}", deactivated.username, deactivated.active);
}

// =========================================================
// Deriving traits — Debug, Clone, PartialEq, etc.
// =========================================================

// #[derive(Debug)] lets you print the struct with {:?} or {:#?}
// #[derive(Clone)] lets you call .clone() on the struct
// #[derive(PartialEq)] lets you use == and != on the struct
#[derive(Debug, Clone, PartialEq)]
struct Rectangle {
    width: f64,
    height: f64,
}

impl Rectangle {
    fn new(width: f64, height: f64) -> Self {
        // `Self` is an alias for the type being implemented (Rectangle)
        Self { width, height }
    }

    fn area(&self) -> f64 {
        self.width * self.height
    }

    fn perimeter(&self) -> f64 {
        2.0 * (self.width + self.height)
    }

    fn is_square(&self) -> bool {
        self.width == self.height
    }

    // A method that takes another instance as parameter:
    fn can_hold(&self, other: &Rectangle) -> bool {
        self.width > other.width && self.height > other.height
    }

    // Scale returns a NEW Rectangle (does not modify self):
    fn scale(&self, factor: f64) -> Rectangle {
        Rectangle {
            width: self.width * factor,
            height: self.height * factor,
        }
    }
}

// =========================================================
// Tuple Structs — named tuples
// =========================================================

// Tuple structs have a name but no named fields.
// Useful when you want a distinct type that wraps primitive values.
#[derive(Debug)]
struct Color(u8, u8, u8);   // RGB color

#[derive(Debug)]
struct Point(f64, f64, f64); // 3D point

// Even though both have the same inner types, they are DIFFERENT types.
// You can't accidentally pass a Color where a Point is expected.

fn demonstrate_tuple_structs() {
    println!("\n=== Tuple Structs ===");

    let red = Color(255, 0, 0);
    let origin = Point(0.0, 0.0, 0.0);

    println!("Color: {:?}", red);
    println!("Point: {:?}", origin);

    // Access fields by index:
    println!("Red channel: {}", red.0);
    println!("X coordinate: {}", origin.0);

    // Destructure like a tuple:
    let Color(r, g, b) = red;
    println!("RGB: {}, {}, {}", r, g, b);
}

// =========================================================
// Unit Structs — no fields
// =========================================================

// A unit struct has no fields. It is used as a marker type —
// a type that exists just to implement traits or be part of a type system.
struct AlwaysEqual; // no fields, no braces needed

impl AlwaysEqual {
    fn check(&self) -> bool {
        true
    }
}

fn demonstrate_unit_structs() {
    println!("\n=== Unit Structs ===");

    let _subject = AlwaysEqual; // creates an instance — zero bytes in memory
    // Unit structs are commonly used with generics and traits.
    // For example: struct PhantomData<T> is a unit-like struct in std.
    println!("Unit struct instantiated.");
}

// =========================================================
// ENUMS — Algebraic Data Types
// =========================================================

// A basic enum (like C enum):
#[derive(Debug)]
enum Direction {
    North,
    South,
    East,
    West,
}

// Enums with data — each variant can hold different types of data:
#[derive(Debug)]
enum Message {
    Quit,                            // no data
    Move { x: i32, y: i32 },        // named fields (like a struct variant)
    Write(String),                   // one String
    ChangeColor(u8, u8, u8),         // three u8 values (like a tuple variant)
}

impl Message {
    fn process(&self) {
        match self {
            Message::Quit => println!("Quitting!"),
            Message::Move { x, y } => println!("Moving to ({}, {})", x, y),
            Message::Write(text) => println!("Writing: {}", text),
            Message::ChangeColor(r, g, b) => println!("Color: ({}, {}, {})", r, g, b),
        }
    }
}

// A more realistic example: a shape type
#[derive(Debug)]
enum Shape {
    Circle { radius: f64 },
    Rectangle { width: f64, height: f64 },
    Triangle { base: f64, height: f64 },
}

impl Shape {
    fn area(&self) -> f64 {
        match self {
            Shape::Circle { radius } => std::f64::consts::PI * radius * radius,
            Shape::Rectangle { width, height } => width * height,
            Shape::Triangle { base, height } => 0.5 * base * height,
        }
    }

    fn name(&self) -> &str {
        match self {
            Shape::Circle { .. } => "Circle",
            Shape::Rectangle { .. } => "Rectangle",
            Shape::Triangle { .. } => "Triangle",
        }
    }
}

fn demonstrate_enums() {
    println!("\n=== Enums ===");

    // Basic enum usage:
    let dir = Direction::North;
    println!("Direction: {:?}", dir);

    // Enum with data:
    let messages = vec![
        Message::Quit,
        Message::Move { x: 10, y: 20 },
        Message::Write(String::from("hello")),
        Message::ChangeColor(255, 128, 0),
    ];

    for msg in &messages {
        msg.process();
    }

    // Shape enum:
    let shapes = vec![
        Shape::Circle { radius: 5.0 },
        Shape::Rectangle { width: 4.0, height: 6.0 },
        Shape::Triangle { base: 3.0, height: 8.0 },
    ];

    for shape in &shapes {
        println!("{}: area = {:.2}", shape.name(), shape.area());
    }
}

// =========================================================
// Option<T> — Rust has NO null
// =========================================================
// Instead of null (which can crash programs when dereferenced),
// Rust uses Option<T>. It is defined as:
//
//   enum Option<T> {
//       Some(T),   // contains a value
//       None,      // no value
//   }
//
// The compiler FORCES you to handle the None case before using the value.
// "Null pointer exception" is eliminated by design.

fn find_user(id: u32) -> Option<String> {
    // Simulate a database lookup
    match id {
        1 => Some(String::from("alice")),
        2 => Some(String::from("bob")),
        _ => None, // no user found
    }
}

fn demonstrate_option() {
    println!("\n=== Option<T> — No More Null ===");

    // Using match to handle Option:
    match find_user(1) {
        Some(name) => println!("Found user: {}", name),
        None => println!("User not found"),
    }

    match find_user(99) {
        Some(name) => println!("Found user: {}", name),
        None => println!("User 99 not found"),
    }

    // Common Option methods:
    let maybe_value: Option<i32> = Some(42);
    let no_value: Option<i32> = None;

    // .unwrap() — gets the value, PANICS if None (use sparingly!)
    println!("Unwrapped: {}", maybe_value.unwrap());

    // .unwrap_or(default) — returns the value or a default
    println!("With default: {}", no_value.unwrap_or(0));

    // .unwrap_or_else(|| expr) — compute the default lazily
    println!("Lazy default: {}", no_value.unwrap_or_else(|| 100 * 2));

    // .map(|v| v + 1) — transform the inner value if Some
    let doubled = maybe_value.map(|v| v * 2);
    println!("Doubled: {:?}", doubled); // Some(84)

    // .is_some() and .is_none():
    println!("Is some: {}, Is none: {}", maybe_value.is_some(), no_value.is_none());

    // .and_then() — chain operations that return Option (flatMap):
    let result = maybe_value
        .and_then(|v| if v > 10 { Some(v) } else { None })
        .and_then(|v| Some(v.to_string()));
    println!("Chained: {:?}", result); // Some("42")

    // if let — concise way to handle one case of Option:
    if let Some(name) = find_user(2) {
        println!("if let found: {}", name);
    }
}

// =========================================================
// Result<T, E> — Errors as values, not exceptions
// =========================================================
// Rust has no exceptions. Errors are represented as values.
// Result<T, E> is defined as:
//
//   enum Result<T, E> {
//       Ok(T),    // success — contains the value
//       Err(E),   // failure — contains the error
//   }
//
// The compiler FORCES you to handle errors. No "forgot to check the error" bugs.

#[derive(Debug)]
enum ParseError {
    Empty,
    InvalidFormat(String),
    OutOfRange(i32),
}

fn parse_age(s: &str) -> Result<u8, ParseError> {
    if s.is_empty() {
        return Err(ParseError::Empty);
    }

    let n: i32 = s.parse().map_err(|_| ParseError::InvalidFormat(s.to_string()))?;
    // The ? operator propagates the error if parse fails (covered in Module 11.09)

    if n < 0 || n > 150 {
        return Err(ParseError::OutOfRange(n));
    }

    Ok(n as u8)
}

fn demonstrate_result() {
    println!("\n=== Result<T, E> — Errors as Values ===");

    let inputs = vec!["25", "abc", "", "200", "42"];

    for input in inputs {
        match parse_age(input) {
            Ok(age) => println!("Valid age '{}': {}", input, age),
            Err(ParseError::Empty) => println!("Error '{}': input was empty", input),
            Err(ParseError::InvalidFormat(s)) => println!("Error '{}': invalid format", s),
            Err(ParseError::OutOfRange(n)) => println!("Error '{}': {} is out of range", input, n),
        }
    }

    // Common Result methods (mirror Option):
    let ok: Result<i32, String> = Ok(42);
    let err: Result<i32, String> = Err(String::from("oops"));

    println!("\nResult methods:");
    println!("ok.is_ok(): {}", ok.is_ok());
    println!("err.is_err(): {}", err.is_err());
    println!("ok.unwrap_or(0): {}", ok.unwrap_or(0));
    println!("err.unwrap_or(0): {}", err.unwrap_or(0));
    println!("ok.map(|v| v * 2): {:?}", ok.map(|v| v * 2));
}
