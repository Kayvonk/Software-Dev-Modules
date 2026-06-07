// Module 11.02 — Setup and Hello World
// This is your first Rust program. Let's walk through the fundamentals.

// Every Rust program starts with a `main` function.
// `fn` is how you declare a function.
// `main` is special — it is the entry point of every executable Rust program.
fn main() {
    // =========================================================
    // println! — The print macro
    // =========================================================
    // The exclamation mark means println! is a MACRO, not a function.
    // Macros are expanded at compile time. println! is more powerful than
    // a regular function because it can accept any number of arguments
    // and format strings at compile time (the format is checked by the compiler).

    println!("Hello, World!");

    // Formatted output using {} as placeholders
    println!("Hello, {}!", "Rust");
    println!("The answer is: {}", 42);
    println!("Pi is approximately: {:.2}", 3.14159); // .2 = 2 decimal places

    // Debug formatting with {:?} — prints the debug representation
    // Almost every type in Rust can be printed this way if it implements Debug
    println!("Debug format: {:?}", (1, "hello", true));

    // =========================================================
    // Variables — let
    // =========================================================
    // Variables in Rust are IMMUTABLE by default.
    // This is the opposite of most languages. Immutability is the safe default.
    let x = 5;
    println!("x = {}", x);

    // This would NOT compile — x is immutable:
    // x = 6; // error[E0384]: cannot assign twice to immutable variable `x`

    // =========================================================
    // Mutability — mut
    // =========================================================
    // If you need to change a variable, you must explicitly mark it `mut`.
    // This makes mutation visible and intentional in your code.
    let mut counter = 0;
    println!("counter before: {}", counter);
    counter += 1;
    counter += 1;
    println!("counter after: {}", counter);

    // =========================================================
    // Basic Types
    // =========================================================

    // --- Integer types ---
    // Rust has signed (i) and unsigned (u) integers of various sizes.
    // The number indicates the bit width.
    let a: i8   = -128;          // 8-bit signed:   -128 to 127
    let b: i16  = -32_000;       // 16-bit signed
    let c: i32  = -2_000_000;    // 32-bit signed  (default integer type)
    let d: i64  = -9_000_000_000; // 64-bit signed
    let e: i128 = 170_141_183_460_469_231_731; // 128-bit signed
    let f: isize = 42;           // pointer-sized signed (platform-dependent)

    let g: u8   = 255;           // 8-bit unsigned:  0 to 255
    let h: u16  = 65_535;        // 16-bit unsigned
    let i: u32  = 4_294_967_295; // 32-bit unsigned
    let j: u64  = 18_446_744_073_709_551_615; // 64-bit unsigned
    let k: usize = 100;          // pointer-sized unsigned (used for indexing)

    // Note: underscores in numbers are for readability — 1_000_000 = 1000000
    println!("Integers: {} {} {} {} {} {} {} {} {} {} {}", a, b, c, d, e, f, g, h, i, j, k);

    // --- Floating point types ---
    let float32: f32 = 3.14;        // 32-bit float
    let float64: f64 = 3.14159265;  // 64-bit float (default float type)
    println!("Floats: {} {}", float32, float64);

    // --- Boolean ---
    let is_rust_great: bool = true;
    let is_hard: bool = false;
    println!("Rust is great: {}, Rust is hard: {}", is_rust_great, is_hard);

    // --- Character ---
    // Rust's char is a Unicode scalar value — 4 bytes, not 1 like in C.
    // Single quotes for chars, double quotes for strings.
    let letter: char = 'R';
    let emoji: char = '🦀'; // Rust's mascot: the crab!
    println!("Char: {} {}", letter, emoji);

    // --- Tuples ---
    // Fixed-size, can hold different types
    let tup: (i32, f64, bool) = (42, 3.14, true);
    let (x_val, y_val, z_val) = tup; // destructuring
    println!("Tuple: {}, {}, {}", x_val, y_val, z_val);
    println!("Tuple index: {}", tup.0); // access by index

    // --- Arrays ---
    // Fixed-size, same type, stored on the stack
    let arr: [i32; 5] = [1, 2, 3, 4, 5];
    println!("Array: {:?}", arr);
    println!("First element: {}", arr[0]);
    println!("Array length: {}", arr.len());

    // Array filled with the same value
    let zeros = [0; 10]; // [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    println!("Zeros: {:?}", zeros);

    // =========================================================
    // String types — a quick introduction
    // =========================================================
    // Rust has two main string types. We'll cover them in depth in 11.04.

    // &str — a string slice, a reference to string data. Immutable, fixed size.
    let greeting: &str = "Hello, Rust!";

    // String — a heap-allocated, growable string
    let mut owned_string = String::from("Hello");
    owned_string.push_str(", World!");
    println!("{}", greeting);
    println!("{}", owned_string);

    // =========================================================
    // Comments
    // =========================================================
    // Single-line comment: starts with //

    /* Multi-line comment:
       starts with /* and ends with */
       Less common in Rust — // is preferred */

    /// This is a doc comment — used to generate documentation with `cargo doc`
    /// Doc comments support Markdown.

    // =========================================================
    // Expressions vs Statements
    // =========================================================
    // In Rust, almost everything is an EXPRESSION — it returns a value.
    // A block {} is an expression whose value is the last line (no semicolon).

    let result = {
        let a = 10;
        let b = 20;
        a + b // No semicolon — this is the value of the block
    };
    println!("Block expression result: {}", result);

    // if is also an expression
    let number = 7;
    let description = if number > 5 { "big" } else { "small" };
    println!("The number is {}", description);

    // =========================================================
    // panic! — Unrecoverable errors
    // =========================================================
    // panic! immediately stops the current thread and unwinds the stack.
    // It is for truly unrecoverable situations — bugs, not expected errors.
    // For expected errors, use Result<T, E> (covered in 11.09).

    // Uncomment the line below to see what a panic looks like:
    // panic!("Something went terribly wrong!");

    // Rust will also panic on:
    // - Array out-of-bounds access: arr[10] when arr has 5 elements
    // - Integer overflow in debug mode
    // - Calling .unwrap() on a None or Err value

    // The panic! message, file name, and line number are all printed.

    println!("\nProgram completed successfully — no panics!");
}
