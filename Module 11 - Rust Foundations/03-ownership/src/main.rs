// Module 11.03 — Ownership
//
// Ownership is the most important concept in Rust.
// It is the mechanism by which Rust achieves memory safety without a GC.
//
// THE THREE OWNERSHIP RULES:
//   1. Each value in Rust has an OWNER (a variable).
//   2. There can only be ONE owner at a time.
//   3. When the owner goes OUT OF SCOPE, the value is DROPPED (memory freed).
//
// THE LIBRARY BOOK ANALOGY:
//   Think of a value (data on the heap) as a library book.
//   - The OWNER is the person who currently has the book checked out.
//   - Only ONE person can have the book at a time (Rule 2).
//   - When that person is done (goes out of scope), the book is
//     returned to the shelf — the memory is freed (Rule 3).
//   - Rust enforces this automatically. You never forget to return the book.
//   - And because only one person has the book, it can never be
//     double-freed (returned twice) or dangling (referring to a book
//     that's already back on the shelf).

fn main() {
    // =========================================================
    // Rule 3: Scope and Drop
    // =========================================================
    // A variable is valid from where it is declared until the end
    // of its enclosing scope (the closing `}`).
    // When the scope ends, Rust calls `drop` on the value automatically.
    // This is deterministic — you always know exactly when memory is freed.

    {
        // Book is checked out:
        let book = String::from("The Rust Programming Language");
        // `book` is valid here — we own it
        println!("I have: {}", book);
    } // <-- scope ends here. `book` is dropped. Memory is freed.
    //     The book is returned to the shelf.

    // This would NOT compile — `book` is out of scope:
    // println!("{}", book); // error[E0425]: cannot find value `book` in this scope

    // =========================================================
    // Stack vs Heap — Why ownership matters for heap data
    // =========================================================
    // Simple types (i32, f64, bool, char, tuples/arrays of these)
    // are stored on the STACK. They are small, fixed-size, and fast to copy.
    //
    // Complex types like String store their data on the HEAP.
    // The Stack holds a "fat pointer": (ptr, length, capacity).
    // The HEAP holds the actual character data.
    // When the owner is dropped, Rust frees the HEAP memory.

    // Stack allocation — copy semantics (explained below)
    let x = 5;     // stored entirely on the stack
    let y = x;     // a COPY is made — both x and y are valid
    println!("x = {}, y = {}", x, y); // both work fine

    // =========================================================
    // Move Semantics — Rule 2: Only one owner at a time
    // =========================================================
    // For heap-allocated types, assigning to another variable
    // MOVES ownership — it does NOT copy the data.
    // After a move, the original variable is no longer valid.
    //
    // Analogy: If you hand someone your library book, you no longer have it.
    // You can't lend it out again, because you don't own it anymore.

    let s1 = String::from("hello");
    let s2 = s1; // s1 is MOVED into s2. s1 is no longer valid.
                 // No heap data is copied — just the stack pointer is transferred.

    // This would NOT compile:
    // println!("{}", s1); // error[E0382]: borrow of moved value: `s1`
    // Rust prevents us from using s1 after it was moved — preventing a double-free.

    println!("s2 = {}", s2); // s2 is the owner now — this is fine

    // =========================================================
    // Clone — Explicit deep copy
    // =========================================================
    // If you DO want a full copy of heap data, call .clone().
    // This is explicit — you see in the code that an allocation is happening.
    // Analogy: You photocopy the library book. Now two people have a copy.

    let original = String::from("hello");
    let deep_copy = original.clone(); // heap data is fully copied

    println!("original = {}, deep_copy = {}", original, deep_copy);
    // Both are valid because both own their own heap memory.

    // =========================================================
    // Copy trait — Stack-only types
    // =========================================================
    // Types that implement the `Copy` trait are COPIED instead of moved.
    // These are types that live entirely on the stack and are cheap to copy.
    //
    // Copy types: i8, i16, i32, i64, i128, isize,
    //             u8, u16, u32, u64, u128, usize,
    //             f32, f64, bool, char,
    //             tuples/arrays of Copy types
    //
    // NOT Copy: String, Vec<T>, Box<T>, any heap type

    let n1: i32 = 42;
    let n2 = n1; // COPIED — not moved. n1 is still valid.
    println!("n1 = {}, n2 = {}", n1, n2); // both work

    let tup1 = (1, 2.0); // (i32, f64) — both Copy, so the tuple is Copy
    let tup2 = tup1;     // copied
    println!("tup1 = {:?}, tup2 = {:?}", tup1, tup2);

    // =========================================================
    // Ownership with Functions — Passing values
    // =========================================================
    // Passing a value to a function MOVES or COPIES it,
    // exactly like assignment.
    //
    // Analogy: Handing your library book to a function means
    // the function now owns it. When the function returns,
    // if it doesn't give it back, the book is returned to the shelf (dropped).

    let my_string = String::from("owned string");
    takes_ownership(my_string); // my_string is MOVED into the function

    // This would NOT compile:
    // println!("{}", my_string); // error: borrow of moved value

    let my_number = 5;
    makes_copy(my_number); // my_number is COPIED — integers implement Copy

    println!("my_number = {}", my_number); // still valid!

    // =========================================================
    // Returning Ownership from Functions
    // =========================================================
    // Functions can return ownership back to the caller.
    // The RETURN value transfers ownership to the caller's variable.
    //
    // Analogy: The function borrows the book AND gives it back.

    let s1 = gives_ownership(); // function creates a String and returns (moves) it
    println!("Returned ownership: {}", s1);

    let s2 = String::from("I'll be taken and returned");
    let s3 = takes_and_gives_back(s2); // s2 moved in, s3 receives ownership back
    // s2 is no longer valid here
    println!("Got back: {}", s3);

    // =========================================================
    // The Problem with Always Moving
    // =========================================================
    // Transferring ownership to every function that needs to use data
    // and returning it every time is verbose and cumbersome.
    // That's why Rust has BORROWING (covered in Module 11.04).

    let str_to_measure = String::from("hello world");

    // Without borrowing, we'd have to do this awkward dance:
    let (str_returned, len) = calculate_length_by_move(str_to_measure);
    println!("'{}' has length {}", str_returned, len);

    // With borrowing (Module 11.04), we can just pass a reference:
    // let len = calculate_length(&str_to_measure);
    // println!("Length: {}", len);
    // println!("Original: {}", str_to_measure); // still valid!

    // =========================================================
    // Ownership Prevents Classic Memory Bugs
    // =========================================================

    demonstrate_no_double_free();
    demonstrate_no_dangling_pointer();
}

// =========================================================
// Helper functions demonstrating ownership rules
// =========================================================

// This function TAKES ownership of the String passed to it.
// When this function ends, `some_string` goes out of scope and is dropped.
// Analogy: someone hands you the book, you read it, and it goes back to the shelf.
fn takes_ownership(some_string: String) {
    println!("Got ownership of: {}", some_string);
} // `some_string` is dropped here. Memory is freed.

// i32 implements Copy, so this function gets a COPY, not the original.
fn makes_copy(some_integer: i32) {
    println!("Got a copy of: {}", some_integer);
} // The copy of `some_integer` is dropped. The caller's original is fine.

// This function GIVES ownership of its return value to the caller.
fn gives_ownership() -> String {
    let new_string = String::from("fresh ownership"); // created here
    new_string // moved to caller — not dropped at end of this scope
}

// This function takes ownership and then gives it back.
fn takes_and_gives_back(a_string: String) -> String {
    a_string // moved back to caller
}

// Clunky workaround before borrowing: return the value AND the result.
fn calculate_length_by_move(s: String) -> (String, usize) {
    let length = s.len();
    (s, length) // return ownership back with the length
}

// =========================================================
// Demonstrating that ownership prevents classic bugs
// =========================================================

fn demonstrate_no_double_free() {
    println!("\n--- No Double Free ---");
    // In C, you might call free() on the same pointer twice — undefined behavior.
    // In Rust, this is structurally impossible:

    let s1 = String::from("data");
    let s2 = s1; // s1 is MOVED. s1 is no longer a valid variable.
    // When s2 goes out of scope, it is freed exactly once.
    // s1 cannot also be freed — it no longer exists as a valid binding.
    println!("s2 = '{}' — freed exactly once when this scope ends", s2);
    // No double-free possible.
}

fn demonstrate_no_dangling_pointer() {
    println!("\n--- No Dangling Pointer ---");
    // In C, you can return a pointer to a local variable.
    // After the function returns, the local is gone — dangling pointer!
    // Rust prevents this at compile time:

    // This function would NOT compile in Rust:
    //
    // fn dangle() -> &String {
    //     let s = String::from("hello");
    //     &s  // error: cannot return reference to local variable `s`
    // }       // s is dropped here, reference would be dangling
    //
    // The fix is to return the String directly (transferring ownership):
    //
    // fn no_dangle() -> String {
    //     let s = String::from("hello");
    //     s   // ownership is moved to caller — not dropped
    // }

    println!("Dangling pointers are a compile-time error in Rust.");
    println!("The borrow checker ensures all references are always valid.");
}
