// Module 11.07 — Pattern Matching
//
// Pattern matching is one of Rust's most powerful features.
// The `match` expression is exhaustive — the compiler FORCES you to handle
// every possible case. If you forget a case, it's a compile error.
//
// Pattern matching works with:
//   - Enums (Option, Result, custom enums)
//   - Integers, characters, booleans
//   - Tuples and structs
//   - Ranges
//   - References
//   - Guards (if conditions on patterns)

fn main() {
    basic_match();
    matching_on_enums();
    matching_ranges();
    destructuring_in_match();
    if_let_and_while_let();
    matches_macro();
    match_guards();
    nested_patterns();
    binding_with_at();
}

// =========================================================
// Basic match expression
// =========================================================

fn basic_match() {
    println!("=== Basic Match ===");

    let number = 7;

    // match is an EXPRESSION — it returns a value.
    // Every arm must return the same type.
    // The _ wildcard matches anything not covered above it.
    let description = match number {
        1 => "one",
        2 => "two",
        3 => "three",
        4 | 5 | 6 => "four, five, or six", // | = OR pattern
        7 => "seven",
        _ => "something else", // wildcard — must handle remaining cases
    };
    println!("{} is {}", number, description);

    // Exhaustiveness — WITHOUT the wildcard, this would NOT compile
    // if any value of the matched type isn't covered:
    //
    // let x: i32 = 5;
    // match x {
    //     1 => println!("one"),
    //     // error: non-exhaustive patterns: `i32::MIN..=0_i32`
    //     //        and `2_i32..=i32::MAX` not covered
    // }

    // Matching booleans:
    let flag = true;
    match flag {
        true => println!("flag is true"),
        false => println!("flag is false"),
    }
    // Both arms required — no wildcard needed because bool has only 2 values.

    // Matching characters:
    let ch = 'a';
    let kind = match ch {
        'a'..='z' => "lowercase letter",
        'A'..='Z' => "uppercase letter",
        '0'..='9' => "digit",
        _ => "other character",
    };
    println!("'{}' is a {}", ch, kind);
}

// =========================================================
// Matching on enums
// =========================================================

#[derive(Debug)]
enum Coin {
    Penny,
    Nickel,
    Dime,
    Quarter(String), // Quarter can have a state name
}

fn value_in_cents(coin: &Coin) -> u32 {
    match coin {
        Coin::Penny => {
            println!("Lucky penny!");
            1
        }
        Coin::Nickel => 5,
        Coin::Dime => 10,
        Coin::Quarter(state) => {
            // `state` is bound to the data inside the Quarter variant
            println!("State quarter from {}!", state);
            25
        }
    }
}

fn matching_on_enums() {
    println!("\n=== Matching on Enums ===");

    let coins = vec![
        Coin::Penny,
        Coin::Quarter(String::from("Alaska")),
        Coin::Dime,
        Coin::Nickel,
    ];

    let total: u32 = coins.iter().map(value_in_cents).sum();
    println!("Total: {} cents", total);

    // Option<T> matching — the most common pattern in Rust:
    let some_value: Option<i32> = Some(42);
    let no_value: Option<i32> = None;

    // MUST handle both Some and None — compiler enforces this:
    match some_value {
        Some(n) => println!("Got value: {}", n),
        None => println!("No value"),
    }

    match no_value {
        Some(n) => println!("Got value: {}", n),
        None => println!("No value — handled!"),
    }

    // Result<T, E> matching:
    let result: Result<i32, &str> = Ok(100);
    match result {
        Ok(value) => println!("Success: {}", value),
        Err(e) => println!("Error: {}", e),
    }

    // Nested Option matching:
    let nested: Option<Option<i32>> = Some(Some(5));
    match nested {
        Some(Some(n)) => println!("Got nested value: {}", n),
        Some(None) => println!("Got Some(None)"),
        None => println!("Got None"),
    }
}

// =========================================================
// Matching ranges
// =========================================================

fn matching_ranges() {
    println!("\n=== Matching Ranges ===");

    let age: u32 = 25;

    let life_stage = match age {
        0..=2 => "infant",
        3..=12 => "child",
        13..=17 => "teenager",
        18..=64 => "adult",
        65..=u32::MAX => "senior",
    };
    println!("Age {} is a {}", age, life_stage);

    // Ranges in match use ..= (inclusive).
    // Using .. (exclusive) in match patterns is not allowed — use ..= instead.

    let score: u8 = 87;
    let grade = match score {
        90..=100 => 'A',
        80..=89 => 'B',
        70..=79 => 'C',
        60..=69 => 'D',
        _ => 'F',
    };
    println!("Score {} = grade {}", score, grade);
}

// =========================================================
// Destructuring in match
// =========================================================

#[derive(Debug)]
struct Point {
    x: i32,
    y: i32,
}

#[derive(Debug)]
enum Message {
    Quit,
    Move { x: i32, y: i32 },
    Write(String),
    ChangeColor(u8, u8, u8),
}

fn destructuring_in_match() {
    println!("\n=== Destructuring in Match ===");

    // Destructuring a struct in match:
    let p = Point { x: 3, y: -5 };
    match p {
        Point { x: 0, y: 0 } => println!("At the origin"),
        Point { x, y: 0 } => println!("On the x-axis at x={}", x),
        Point { x: 0, y } => println!("On the y-axis at y={}", y),
        Point { x, y } => println!("At ({}, {})", x, y),
    }

    // Destructuring a tuple:
    let pair = (0, -5);
    match pair {
        (0, 0) => println!("Origin"),
        (x, 0) | (0, x) => println!("On an axis at {}", x),
        (x, y) => println!("Other: ({}, {})", x, y),
    }

    // Destructuring enum variants with data:
    let messages = vec![
        Message::Quit,
        Message::Move { x: 10, y: 20 },
        Message::Write(String::from("hello")),
        Message::ChangeColor(255, 128, 0),
    ];

    for msg in &messages {
        match msg {
            Message::Quit => println!("Quit"),
            Message::Move { x, y } => println!("Move to ({}, {})", x, y),
            Message::Write(text) => println!("Write: {}", text),
            Message::ChangeColor(r, g, b) => println!("Color: #{:02X}{:02X}{:02X}", r, g, b),
        }
    }

    // Destructuring a struct in a let binding (not just match):
    let Point { x, y } = p;
    println!("Destructured: x={}, y={}", x, y);

    // Ignore fields with ..:
    let p2 = Point { x: 1, y: 2 };
    let Point { x, .. } = p2; // ignore y
    println!("Just x: {}", x);

    // Destructuring a tuple struct:
    struct Color(u8, u8, u8);
    let Color(r, g, b) = Color(100, 200, 50);
    println!("RGB: {}, {}, {}", r, g, b);

    // Nested destructuring:
    let ((a, b), Point { x, y }) = ((1, 2), Point { x: 3, y: 4 });
    println!("Nested: a={}, b={}, x={}, y={}", a, b, x, y);
}

// =========================================================
// if let — concise single-case matching
// =========================================================

fn if_let_and_while_let() {
    println!("\n=== if let and while let ===");

    // if let is syntactic sugar for a match with only one arm you care about.
    // Use it when you want to handle just ONE variant and ignore the rest.

    let config_max: Option<u8> = Some(3u8);

    // With match (verbose if you only care about Some):
    match config_max {
        Some(max) => println!("Max configured: {}", max),
        _ => (),  // do nothing — we don't care about None
    }

    // With if let (more concise):
    if let Some(max) = config_max {
        println!("Max configured (if let): {}", max);
    }

    // if let with else:
    let coin = Coin::Quarter(String::from("California"));
    if let Coin::Quarter(state) = &coin {
        println!("State quarter: {}", state);
    } else {
        println!("Not a quarter");
    }

    // while let — loop as long as the pattern matches:
    let mut stack = Vec::new();
    stack.push(1);
    stack.push(2);
    stack.push(3);

    // .pop() returns Option<T> — Some(item) until empty, then None
    while let Some(top) = stack.pop() {
        println!("Popped: {}", top); // 3, then 2, then 1
    }

    // while let with a channel (common pattern in concurrent code):
    // while let Ok(msg) = receiver.recv() { process(msg); }

    // if let chains (Rust 2021 edition):
    let value: Option<i32> = Some(42);
    if let Some(n) = value {
        if n > 0 {
            println!("Positive value: {}", n);
        }
    }

    // Alternatively with a guard:
    if let Some(n) = value && n > 0 {
        // Note: this syntax requires Rust 1.64+ with let chains
        // (may need #![feature(let_chains)] on older stable — simplify to above)
        println!("Positive: {}", n);
    }
}

// =========================================================
// matches! macro — boolean pattern matching
// =========================================================

fn matches_macro() {
    println!("\n=== matches! Macro ===");

    // matches!(expr, pattern) returns true if expr matches pattern.
    // It's a cleaner alternative to: match expr { pattern => true, _ => false }

    let c = 'x';
    println!("Is lowercase: {}", matches!(c, 'a'..='z'));
    println!("Is digit: {}", matches!(c, '0'..='9'));

    let opt: Option<i32> = Some(5);
    println!("Is Some: {}", matches!(opt, Some(_)));
    println!("Is None: {}", matches!(opt, None));
    println!("Is Some > 3: {}", matches!(opt, Some(n) if n > 3));

    // Useful in filter() with iterators:
    let numbers = vec![Some(1), None, Some(3), None, Some(5)];
    let somes: Vec<_> = numbers.iter().filter(|x| matches!(x, Some(_))).collect();
    println!("Number of Some values: {}", somes.len());

    // More readable than:
    // numbers.iter().filter(|x| x.is_some()).collect()
    // (though .is_some() is fine here — matches! shines with complex patterns)
}

// =========================================================
// Match guards — adding conditions to patterns
// =========================================================

fn match_guards() {
    println!("\n=== Match Guards ===");

    // A guard is an extra `if condition` on a match arm.
    // The arm only matches if BOTH the pattern AND the condition are true.

    let pair = (2, -2);

    match pair {
        (x, y) if x == y => println!("Equal: ({}, {})", x, y),
        (x, y) if x + y == 0 => println!("Opposites: ({}, {})", x, y),
        (x, _) if x % 2 == 0 => println!("Even x: {}", x),
        _ => println!("Other"),
    }

    // Guard with Option:
    let num: Option<i32> = Some(4);
    match num {
        Some(x) if x < 5 => println!("Less than 5: {}", x),
        Some(x) => println!("{} is >= 5", x),
        None => println!("None"),
    }

    // Guard with OR patterns:
    let n = 6;
    match n {
        x if x % 15 == 0 => println!("{}: FizzBuzz", x),
        x if x % 3 == 0 => println!("{}: Fizz", x),
        x if x % 5 == 0 => println!("{}: Buzz", x),
        x => println!("{}", x),
    }
}

// =========================================================
// Nested patterns
// =========================================================

fn nested_patterns() {
    println!("\n=== Nested Patterns ===");

    // You can nest patterns as deeply as you need.

    #[derive(Debug)]
    enum Color {
        Red,
        Green,
        Blue,
        Custom(u8, u8, u8),
    }

    #[derive(Debug)]
    enum Shape {
        Circle { radius: f64, color: Color },
        Square { side: f64, color: Color },
    }

    let shape = Shape::Circle {
        radius: 5.0,
        color: Color::Custom(100, 200, 50),
    };

    match shape {
        Shape::Circle { radius, color: Color::Red } => {
            println!("Red circle, radius {}", radius);
        }
        Shape::Circle { radius, color: Color::Custom(r, g, b) } => {
            println!("Custom-colored circle, radius {}, rgb({},{},{})", radius, r, g, b);
        }
        Shape::Circle { radius, .. } => {
            println!("Other-colored circle, radius {}", radius);
        }
        Shape::Square { side, .. } => {
            println!("Square with side {}", side);
        }
    }

    // Matching references (&):
    let references = vec![1, 2, 3, 4, 5];
    for &val in &references { // destructure the & in the for loop
        print!("{} ", val);
    }
    println!();
}

// =========================================================
// @ bindings — bind AND test a pattern
// =========================================================

fn binding_with_at() {
    println!("\n=== @ Bindings ===");

    // The @ operator lets you bind a matched value to a variable
    // while simultaneously testing it against a pattern.

    let num = 15;
    match num {
        n @ 1..=12 => println!("Month number {} is valid", n),
        n @ 13..=19 => println!("Teen: {}", n),
        n => println!("Number: {}", n),
    }

    // @ binding with enums:
    #[derive(Debug)]
    enum Status {
        Success(u32),
        Error(u32),
    }

    let status = Status::Error(404);
    match status {
        Status::Success(code @ 200..=299) => println!("HTTP {}  — Success", code),
        Status::Success(code) => println!("Unexpected success code: {}", code),
        Status::Error(code @ 400..=499) => println!("Client error: {}", code),
        Status::Error(code @ 500..=599) => println!("Server error: {}", code),
        Status::Error(code) => println!("Unknown error: {}", code),
    }
}
