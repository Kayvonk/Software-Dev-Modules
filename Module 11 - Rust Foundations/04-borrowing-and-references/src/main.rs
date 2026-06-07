// Module 11.04 — Borrowing and References
//
// Ownership (Module 11.03) established that values have a single owner.
// But if we had to MOVE every value into every function, code would be
// extremely cumbersome. Borrowing solves this.
//
// BORROWING: Temporarily access a value without taking ownership.
//
// THE LIBRARY ANALOGY:
//   - MOVING = handing your library book to someone else permanently.
//   - BORROWING = letting someone read over your shoulder, or
//                 lending the book temporarily while you keep the checkout.
//
// BORROW CHECKER RULES (enforced at compile time):
//   Rule 1: You can have MANY immutable references (&T) at the same time.
//   Rule 2: OR you can have EXACTLY ONE mutable reference (&mut T).
//   Rule 3: But NEVER both at the same time.
//   Rule 4: References must always be valid (no dangling references).
//
// ANALOGY for Rule 1/2/3:
//   A library book can have many readers at once (immutable borrows — &T).
//   OR it can have one person writing notes in the margins (mutable borrow — &mut T).
//   You can't have someone reading while another is rewriting the text — chaos!

fn main() {
    // =========================================================
    // Immutable References — &T
    // =========================================================
    // A reference is like a pointer, but guaranteed to be valid.
    // The & creates a reference. The function "borrows" the value.
    // When the borrow ends, ownership is NOT transferred.

    let s = String::from("hello world");

    // Pass a REFERENCE — s is borrowed, not moved
    let length = calculate_length(&s);
    println!("The string '{}' has length {}.", s, length);
    // s is still valid here! We only lent it, we didn't give it away.

    // Multiple immutable references are allowed simultaneously
    let s1 = String::from("data");
    let r1 = &s1; // first immutable reference
    let r2 = &s1; // second immutable reference — this is FINE
    let r3 = &s1; // third — still fine!
    println!("Multiple borrows: {}, {}, {}", r1, r2, r3);
    // Analogy: three people reading the same book at the same time — no conflict.

    // =========================================================
    // Mutable References — &mut T
    // =========================================================
    // To modify borrowed data, you need a mutable reference.
    // The variable being borrowed must also be `mut`.

    let mut greeting = String::from("hello");
    modify_string(&mut greeting); // pass a mutable reference
    println!("After modification: {}", greeting);

    // RULE: Only ONE mutable reference at a time in the same scope.
    let mut data = String::from("rust");

    let mr1 = &mut data;
    // This would NOT compile — only one &mut allowed at a time:
    // let mr2 = &mut data; // error[E0499]: cannot borrow `data` as mutable more than once

    mr1.push_str("aceans"); // using the one valid &mut reference
    println!("data = {}", data);

    // =========================================================
    // You CANNOT mix & and &mut at the same time
    // =========================================================
    let mut value = String::from("hello");

    let imm = &value;        // immutable reference

    // This would NOT compile while `imm` is still in use:
    // let m = &mut value;   // error[E0502]: cannot borrow `value` as mutable
    //                        // because it is also borrowed as immutable

    println!("Immutable borrow: {}", imm); // imm is last used here
    // After this point, `imm` is no longer active (Non-Lexical Lifetimes)

    // Now we CAN take a mutable reference — the immutable one is gone:
    let m = &mut value;
    m.push_str(", world");
    println!("After mutable borrow: {}", value);

    // =========================================================
    // Why these rules? (No iterator invalidation)
    // =========================================================
    // In C++, you can have a reference to a vector element and then
    // modify the vector — the reference becomes invalid. This is undefined behavior.
    // Rust prevents this:

    let mut v = vec![1, 2, 3];
    // let first = &v[0]; // immutable borrow
    // v.push(4);         // error: cannot borrow `v` as mutable because
    //                    // it is also borrowed as immutable
    // println!("{}", first); // would be a dangling reference if allowed

    // The correct approach: don't hold the reference across the mutation
    let first = v[0]; // copy the i32 (Copy type), not a reference
    v.push(4);
    println!("first = {}, v = {:?}", first, v);

    // =========================================================
    // Function Borrowing
    // =========================================================
    demonstrate_function_borrowing();

    // =========================================================
    // String Slices — &str
    // =========================================================
    demonstrate_string_slices();
}

// =========================================================
// Functions with References
// =========================================================

// Takes an immutable reference — borrows the String, does NOT take ownership
// &String means "reference to a String"
fn calculate_length(s: &String) -> usize {
    s.len() // we can read through the reference
    // s is not dropped here — we don't own it, we only borrowed it
}

// Takes a mutable reference — can modify the value
fn modify_string(s: &mut String) {
    s.push_str(", world!"); // push_str appends to the String
    // We can modify through &mut reference
}

// Demonstrates borrowing in practice
fn demonstrate_function_borrowing() {
    println!("\n--- Function Borrowing ---");

    let sentence = String::from("Rust is amazing");

    // We can call multiple functions that borrow the same data
    println!("Length: {}", get_length(&sentence));
    println!("First word: {}", first_word(&sentence));
    println!("Uppercase: {}", to_uppercase_copy(&sentence));

    // `sentence` is still valid and unchanged (unless we passed &mut)
    println!("Original: {}", sentence);
}

fn get_length(s: &String) -> usize {
    s.len()
}

fn first_word(s: &String) -> &str {
    // Return a reference to part of the input string
    // The lifetime of the return value is tied to `s`
    let bytes = s.as_bytes();
    for (i, &byte) in bytes.iter().enumerate() {
        if byte == b' ' {
            return &s[..i]; // slice up to the first space
        }
    }
    &s[..] // whole string is one word
}

fn to_uppercase_copy(s: &String) -> String {
    s.to_uppercase() // creates a NEW String — doesn't modify the original
}

// =========================================================
// String Slices
// =========================================================

fn demonstrate_string_slices() {
    println!("\n--- String Slices: &str vs String ---");

    // &str — an immutable reference to a slice of UTF-8 string data
    // It's a "view" into string data, not an owned String.
    // String literals are &str — they're embedded in the binary.
    let literal: &str = "Hello, world!"; // stored in binary, type is &str

    // String — heap-allocated, growable, owned string
    let owned: String = String::from("Hello, world!");

    println!("literal: {}", literal);
    println!("owned: {}", owned);

    // You can slice a String to get a &str
    let s = String::from("hello world");
    let hello: &str = &s[0..5];  // indices are byte positions
    let world: &str = &s[6..11];
    println!("hello = '{}', world = '{}'", hello, world);

    // &s[0..5] is the same as &s[..5]
    // &s[6..11] is the same as &s[6..]
    // &s[..] is the whole string as &str

    // String slices are references — they point INTO the original String.
    // The slice is only valid as long as the original String is valid.

    // Why prefer &str in function signatures?
    // If a function accepts &str, it can take BOTH &str literals AND &String.
    // If it accepts &String, it can ONLY take &String.

    // This function accepts a &String:
    fn takes_string_ref(s: &String) -> usize { s.len() }

    // This function accepts a &str (more flexible):
    fn takes_str_slice(s: &str) -> usize { s.len() }

    takes_string_ref(&owned);         // works
    // takes_string_ref(literal);     // error: expected &String, found &str

    takes_str_slice(literal);         // works with &str
    takes_str_slice(&owned);          // works with &String (auto-deref coercion)
    takes_str_slice(&owned[0..5]);    // works with a slice of String

    println!("Length via &str fn: {}", takes_str_slice(&owned));

    // Converting between the two:
    let s: String = "hello".to_string();      // &str -> String
    let s: String = String::from("hello");    // &str -> String
    let slice: &str = &s;                     // &String -> &str (deref coercion)
    let slice: &str = s.as_str();             // &String -> &str explicit

    println!("Conversions work: {}", slice);

    // Common pattern: store data as String, pass as &str
    let data = String::from("some data");
    process(&data); // pass a reference, keep ownership

    fn process(s: &str) {
        println!("Processing: {}", s);
    }

    // =========================================================
    // Slice of arrays — the same concept applies!
    // =========================================================
    let arr = [10, 20, 30, 40, 50];
    let slice: &[i32] = &arr[1..4]; // a slice of the array: [20, 30, 40]
    println!("Array slice: {:?}", slice);
}
