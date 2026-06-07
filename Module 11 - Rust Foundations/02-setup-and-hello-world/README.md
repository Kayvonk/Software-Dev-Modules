# Setup and Hello World

## What You'll Learn
- How to install Rust using rustup
- How to create a new Rust project with Cargo
- How to compile and run a Rust program
- The basics of Rust's compilation model
- Variables, types, mutability, and the println! macro

## Explanation

### Installing Rust

Rust is installed and managed through **rustup**, the official Rust toolchain installer. Rustup handles installing Rust itself, keeping it updated, and managing multiple versions of the compiler (stable, beta, nightly).

Rustup installs three main tools:
- **rustc** — the Rust compiler
- **cargo** — the Rust package manager and build tool
- **rustup** itself — for managing the toolchain

In practice, you will almost never call `rustc` directly. You use `cargo` for everything: creating projects, building, running, testing, and managing dependencies.

### Cargo — Your Build System and Package Manager

Cargo is what makes Rust development pleasant. It handles dependency resolution, building, testing, documentation generation, and publishing packages. It is the standard tool for all Rust projects — there is no ecosystem fragmentation like npm vs yarn vs pnpm.

Every Cargo project has a `Cargo.toml` file (the manifest) that describes your project's name, version, edition, and dependencies. When you add dependencies, Cargo downloads them from **crates.io** (Rust's package registry), compiles them, and links them into your project. A `Cargo.lock` file is generated to lock exact dependency versions.

### The Compilation Model

Rust is a **compiled, ahead-of-time** language. Your source code is compiled to native machine code before it runs — there is no interpreter, no JIT, no VM. The compiler (`rustc`) performs extensive analysis during compilation: type checking, borrow checking, lifetime analysis, and optimization. This is why Rust can guarantee memory safety without a runtime: all the checks happen before the program ever runs.

The compilation process:
1. Your `.rs` source files are parsed and type-checked
2. The borrow checker verifies ownership and lifetime rules
3. The code is lowered to LLVM IR (intermediate representation)
4. LLVM optimizes the IR and generates native machine code
5. The result is a single executable binary with no runtime dependencies

This means Rust binaries can run on any machine with the same architecture — no need to install a runtime or interpreter.

## Key Concepts

### Installing Rust

```bash
# Install rustup (the Rust installer) — run this in your terminal:

# On macOS/Linux:
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# On Windows: Download and run rustup-init.exe from https://rustup.rs

# After installation, verify:
rustc --version    # e.g., rustc 1.75.0 (82e1608df 2023-12-21)
cargo --version    # e.g., cargo 1.75.0 (1d8b05cdd 2023-11-20)
rustup --version   # e.g., rustup 1.26.0 (5af9b9484 2023-04-05)
```

### Creating a New Project

```bash
# Create a new binary (executable) project:
cargo new hello-world

# This creates:
# hello-world/
# ├── Cargo.toml    (project manifest)
# └── src/
#     └── main.rs   (your source code)

# Create a library project (no main.rs):
cargo new my-library --lib

# You can also initialize Cargo in an existing directory:
cargo init
```

### Building and Running

```bash
# Run the project (compiles if needed, then executes):
cargo run

# Build without running (output goes to target/debug/):
cargo build

# Build in release mode (optimized, slower to compile):
cargo build --release
# Output goes to target/release/

# Check for errors WITHOUT producing a binary (much faster):
cargo check

# Run tests:
cargo test
```

### The Cargo.toml Manifest

```toml
[package]
name = "hello-world"      # The name of your crate (package)
version = "0.1.0"         # Semantic versioning: major.minor.patch
edition = "2021"          # Rust edition — always use 2021 for new projects

# Dependencies go here. We'll cover these in Module 12.03.
[dependencies]
```

### Variables and Mutability

```rust
// Immutable by default — cannot be changed after binding
let x = 5;

// Mutable — explicitly opt in to mutation
let mut y = 5;
y = 10; // OK because mut

// Constants — always immutable, must have a type annotation
// Evaluated at compile time
const MAX_POINTS: u32 = 100_000;

// Shadowing — you can re-declare a variable with the same name
// This is different from mut: you can change the TYPE
let spaces = "   ";         // &str
let spaces = spaces.len();  // usize — shadowed, new variable
```

### Basic Types Quick Reference

```rust
// Integers
let n: i32 = -42;       // default integer type
let m: u64 = 1_000_000; // underscores for readability

// Floats
let f: f64 = 3.14;      // default float type

// Boolean
let t: bool = true;

// Character (Unicode scalar value, 4 bytes)
let c: char = '🦀';

// Tuple (fixed size, mixed types)
let tup = (1, 2.0, 'a');

// Array (fixed size, same type, stack-allocated)
let arr = [1, 2, 3, 4, 5];
```

### The println! Macro

```rust
println!("Hello");                          // simple string
println!("Hello, {}!", name);               // {} is a placeholder
println!("x={}, y={}", x, y);              // multiple placeholders
println!("{:?}", some_value);              // Debug format
println!("{:#?}", complex_struct);         // Pretty-printed debug
println!("{:>10}", "right");               // right-aligned, width 10
println!("{:.3}", 3.14159);               // 3 decimal places
```

## Common Mistakes

**Mistake 1: Trying to mutate an immutable variable.**
```rust
let x = 5;
x = 6; // error[E0384]: cannot assign twice to immutable variable `x`
// Fix: let mut x = 5;
```

**Mistake 2: Forgetting that integers don't auto-convert.**
```rust
let x: i32 = 5;
let y: i64 = x; // error: mismatched types
// Fix: let y: i64 = x as i64;
```

**Mistake 3: Array index out of bounds.**
```rust
let arr = [1, 2, 3];
println!("{}", arr[5]); // This panics at runtime!
// Fix: always check bounds, or use arr.get(5) which returns Option<&T>
```

**Mistake 4: Using println (no !) instead of println!.**
```rust
println("Hello"); // error: not found in scope
// Fix: println!("Hello"); — the ! is required, it's a macro
```

**Mistake 5: Forgetting that Rust edition matters.**
Always use `edition = "2021"` in Cargo.toml for new projects. The 2021 edition has cleaner closure captures and other improvements over 2015/2018.

## Try It

1. Install Rust via rustup if you haven't already.
2. Run `cargo new my-first-rust && cd my-first-rust && cargo run`.
3. Modify `src/main.rs` to print your name and age.
4. Try declaring a variable without `mut` and then modifying it. Read the compiler error — Rust errors are some of the most helpful in any language.
5. Add a `panic!("test panic")` call and run the program. Look at the output.
6. Try `cargo check` vs `cargo build` and notice the speed difference.
7. Run `cargo build --release` and compare the binary sizes in `target/debug` vs `target/release`.

## Summary

Rust is installed via **rustup** and managed via **cargo**. Every Rust project is a Cargo project with a `Cargo.toml` manifest. You run your program with `cargo run`, build it with `cargo build`, and check for errors quickly with `cargo check`.

Rust variables are **immutable by default** — you must explicitly add `mut` to allow mutation. This is a deliberate design choice: most values don't need to change, and forcing you to declare mutation intent makes code easier to reason about.

The `println!` macro (note the `!`) formats and prints to stdout. Rust's type system is strict — integers don't auto-convert, arrays are bounds-checked, and the compiler will tell you exactly what went wrong and how to fix it before your program ever runs.
