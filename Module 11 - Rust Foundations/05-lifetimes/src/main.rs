// Module 11.05 — Lifetimes
//
// Lifetimes are Rust's way of tracking "how long does this reference stay valid?"
// They prevent use-after-free bugs by ensuring no reference outlives the data it points to.
//
// KEY INSIGHT:
//   Every reference in Rust has a lifetime — a scope for which it is valid.
//   Most of the time, lifetimes are INFERRED by the compiler (lifetime elision).
//   You only write lifetime annotations when the compiler cannot figure them out.
//
// Lifetime annotations do NOT change how long data lives.
// They describe relationships between lifetimes so the compiler can verify them.
//
// SYNTAX: 'a (tick + lowercase letter)
//   'a is the most common lifetime name (conventional, like T for type parameters).
//   'b, 'c, etc. for additional lifetimes.
//   'static is a special lifetime meaning "lives for the entire program".

fn main() {
    // =========================================================
    // Why lifetimes are necessary — The dangling reference problem
    // =========================================================
    // Without lifetime tracking, this would be legal but crash:
    //
    //   let r;
    //   {
    //       let x = 5;
    //       r = &x;    // r points to x
    //   }              // x is dropped here! r is now dangling!
    //   println!("{}", r);  // use-after-free!
    //
    // Rust catches this at compile time:

    // This would NOT compile:
    // let r;
    // {
    //     let x = 5;
    //     r = &x; // error[E0597]: `x` does not live long enough
    // }
    // println!("{}", r);

    // The compiler uses lifetime analysis to see that `r` would outlive `x`.
    // This is the entire purpose of lifetimes.

    // =========================================================
    // Lifetime annotations in function signatures
    // =========================================================
    // When a function takes multiple references AND returns a reference,
    // the compiler needs to know: which input reference does the output live as long as?
    // That's what lifetime annotations tell it.

    let string1 = String::from("long string is long");
    let result;
    {
        let string2 = String::from("xyz");
        result = longest(string1.as_str(), string2.as_str());
        // result is valid here because both string1 and string2 are valid
        println!("The longest string is: '{}'", result);
    }
    // result cannot be used here — string2 has been dropped,
    // and result MIGHT point to string2 (the compiler is conservative).

    // Simple usage where both strings live long enough:
    let s1 = String::from("hello");
    let s2 = String::from("world, how are you?");
    let winner = longest(s1.as_str(), s2.as_str());
    println!("Longest: '{}'", winner);

    // =========================================================
    // Lifetime annotations in structs
    // =========================================================
    // If a struct holds a reference, it needs a lifetime annotation.
    // This ensures the struct cannot outlive the data it references.

    let novel = String::from("Call me Ishmael. Some years ago...");
    let first_sentence;
    {
        let i = novel.find('.').unwrap_or(novel.len());
        first_sentence = &novel[..i]; // &str pointing into `novel`
    }
    // first_sentence is just a &str slice, so it's fine to use here
    // as long as novel is still alive

    let excerpt = ImportantExcerpt {
        part: first_sentence, // references `novel`
    };
    println!("Excerpt: '{}'", excerpt.part);
    // `novel` must live at least as long as `excerpt` — and it does.

    // =========================================================
    // The 'static lifetime
    // =========================================================
    // 'static means the reference is valid for the ENTIRE duration of the program.
    // String literals are 'static — they are embedded in the binary.

    let s: &'static str = "I have a static lifetime";
    // This is baked into the binary. It exists from program start to exit.
    println!("{}", s);

    // You can use 'static as a trait bound:
    // fn print_static(s: &'static str) { println!("{}", s); }
    // This means: the function only accepts references that live for the whole program.
    // In practice, this is usually only string literals.

    // WARNING: Don't use 'static as a lazy fix for lifetime errors.
    // If you force 'static where it isn't needed, you may leak memory.

    // =========================================================
    // Lifetime elision — when you DON'T need to write lifetimes
    // =========================================================
    // Rust has three rules that allow it to infer lifetimes in many cases.
    // You don't need to annotate lifetimes when the rules can figure it out.

    // Rule 1: Each input reference gets its own lifetime.
    //   fn foo(x: &i32) becomes fn foo<'a>(x: &'a i32)

    // Rule 2: If there is exactly ONE input lifetime, it is assigned to all outputs.
    //   fn foo(x: &i32) -> &i32 becomes fn foo<'a>(x: &'a i32) -> &'a i32
    //   This function compiles without explicit lifetime annotations:
    fn first_word(s: &str) -> &str {  // elided: both have same lifetime
        let bytes = s.as_bytes();
        for (i, &item) in bytes.iter().enumerate() {
            if item == b' ' {
                return &s[0..i];
            }
        }
        &s[..]
    }

    // Rule 3: If one of the inputs is &self or &mut self, the output gets that lifetime.
    //   This is why methods that return references usually don't need annotations.

    let sentence = String::from("hello world rust");
    println!("First word: '{}'", first_word(&sentence));

    // =========================================================
    // Methods with lifetime annotations
    // =========================================================
    let novel_text = String::from("Great Expectations. A Dickens novel...");
    let first_dot = novel_text.find('.').unwrap_or(novel_text.len());
    let excerpt2 = ImportantExcerpt {
        part: &novel_text[..first_dot],
    };
    println!("Level: {}", excerpt2.level(3));
    println!("Announce: {}", excerpt2.announce_and_return("Attention everyone!"));

    // =========================================================
    // Generic types + lifetimes + trait bounds together
    // =========================================================
    // In complex functions, you might combine all three.
    // This is the general form of a function in Rust:

    use std::fmt::Display;

    fn longest_with_announcement<'a, T>(
        x: &'a str,
        y: &'a str,
        ann: T,
    ) -> &'a str
    where
        T: Display,
    {
        println!("Announcement: {}", ann);
        if x.len() > y.len() { x } else { y }
    }

    let s1 = String::from("long string");
    let s2 = String::from("xy");
    let result = longest_with_announcement(
        s1.as_str(),
        s2.as_str(),
        "Comparing two strings today!",
    );
    println!("Result: '{}'", result);

    // =========================================================
    // Summary of lifetime rules
    // =========================================================
    println!("\n--- Lifetime Rules Summary ---");
    println!("1. Every reference has a lifetime (often inferred).");
    println!("2. Annotate when the compiler cannot infer the relationship.");
    println!("3. The annotation says 'this output lives AT LEAST as long as...'");
    println!("4. Lifetimes describe constraints, they don't extend or shorten lifetimes.");
    println!("5. 'static = valid for the entire program (only for truly static data).");
}

// =========================================================
// Functions with explicit lifetime annotations
// =========================================================

// This function returns the longer of two string slices.
// The compiler needs to know: how long is the RETURN VALUE valid?
// Answer: as long as BOTH inputs are valid (the shorter of the two).
// The lifetime 'a means: "the output lives at most as long as the shorter input."
//
// WITHOUT the annotation, the compiler can't figure out whether the return
// points to x or y — so it can't verify the caller won't use it after
// one of the inputs is freed.
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    // 'a is the overlap of x's lifetime and y's lifetime
    if x.len() > y.len() {
        x
    } else {
        y
    }
}

// This function only has ONE input reference, so Rule 2 applies:
// the output implicitly has the same lifetime as the input.
// No explicit annotation needed:
fn first_char(s: &str) -> &str {
    if s.is_empty() { "" } else { &s[..1] }
}

// =========================================================
// Struct with a lifetime annotation
// =========================================================
// The struct holds a reference (&str), so it needs a lifetime.
// 'a says: "an ImportantExcerpt cannot outlive the &str it holds in `part`"
struct ImportantExcerpt<'a> {
    part: &'a str,
}

// impl block also needs the lifetime annotation:
impl<'a> ImportantExcerpt<'a> {
    // Rule 3 (method): &self's lifetime is assigned to the return value.
    // No explicit annotation needed here:
    fn announce_and_return(&self, announcement: &str) -> &str {
        println!("Attention: {}!", announcement);
        self.part // returns a reference to self.part — same lifetime as &self
    }

    // This method doesn't return a reference, so no lifetime issues:
    fn level(&self, n: i32) -> i32 {
        n + 1
    }
}
