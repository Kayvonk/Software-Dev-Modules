// Module 12.01 — Closures and Iterators
//
// CLOSURES: Anonymous functions that can capture variables from their enclosing scope.
// ITERATORS: A trait that defines how to produce a sequence of values.
//
// Together these form the backbone of functional-style programming in Rust.
//
// KEY INSIGHT: Rust's iterators are LAZY and ZERO-COST.
//   - Lazy: no work is done until you consume the iterator (call .collect(), .sum(), etc.)
//   - Zero-cost: the compiler compiles iterator chains down to the SAME code as a
//     hand-written loop — no heap allocation, no virtual dispatch, no overhead.
//
// A chain like:
//   v.iter().map(|x| x * 2).filter(|x| x > 10).sum()
// compiles to the same machine code as:
//   let mut sum = 0;
//   for x in &v { let y = x * 2; if y > 10 { sum += y; } }

fn main() {
    demonstrate_closures();
    demonstrate_closure_capture();
    demonstrate_fn_traits();
    demonstrate_iterators();
    demonstrate_iterator_adapters();
    demonstrate_iterator_consumers();
    demonstrate_lazy_evaluation();
    demonstrate_chaining();
}

// =========================================================
// Closures
// =========================================================

fn demonstrate_closures() {
    println!("=== Closures ===");

    // A closure is an anonymous function defined inline with |params| body syntax.

    // Simple closure — parameter types and return type are INFERRED:
    let add_one = |x| x + 1;
    println!("add_one(5) = {}", add_one(5));

    // Explicit types (optional but sometimes needed):
    let add_two = |x: i32| -> i32 { x + 2 };
    println!("add_two(5) = {}", add_two(5));

    // Multi-line closure with a block:
    let multiply_and_add = |x: i32, y: i32| {
        let product = x * y;
        product + 10 // last expression is the return value
    };
    println!("multiply_and_add(3, 4) = {}", multiply_and_add(3, 4));

    // Closures vs functions:
    fn add_three(x: i32) -> i32 { x + 3 } // regular function
    let add_three_closure = |x| x + 3;     // closure (same behavior)
    println!("function: {}, closure: {}", add_three(5), add_three_closure(5));

    // A closure type is inferred from first use — cannot be called with different types:
    let identity = |x| x;
    let s = identity("hello"); // inferred as |x: &str| -> &str
    println!("identity: {}", s);
    // identity(5); // error: expected &str, found integer
}

// =========================================================
// Closures capture their environment
// =========================================================

fn demonstrate_closure_capture() {
    println!("\n=== Closure Capture ===");

    let threshold = 5;

    // Immutable capture — closure borrows `threshold` by reference:
    let is_big = |x: i32| x > threshold;
    println!("10 > {}: {}", threshold, is_big(10));
    println!("3 > {}: {}", threshold, is_big(3));
    // threshold is still accessible after the closure because it was borrowed:
    println!("threshold = {}", threshold);

    // Mutable capture:
    let mut count = 0;
    let mut increment = || {
        count += 1; // captures `count` by mutable reference
        count
    };
    println!("increment: {}", increment()); // 1
    println!("increment: {}", increment()); // 2
    println!("increment: {}", increment()); // 3
    // count cannot be used while increment is alive (mutable borrow)

    // After increment is done:
    println!("Final count: {}", count); // 3

    // `move` closures — take ownership of captured variables:
    let data = vec![1, 2, 3];
    let owns_data = move || {
        // data is MOVED into this closure
        println!("Closure owns: {:?}", data);
    };
    owns_data();
    // data is no longer accessible here — it was moved into the closure:
    // println!("{:?}", data); // error: borrow of moved value: `data`

    // `move` closures are required when:
    // 1. The closure outlives the current scope (e.g., spawned on a thread)
    // 2. You want the closure to own its captured data

    // Closures in higher-order functions (functions that take closures as parameters):
    let numbers = vec![1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
    let multiplier = 3;

    // The closure captures `multiplier` by reference:
    let result: Vec<i32> = numbers.iter()
        .map(|&x| x * multiplier)
        .collect();
    println!("Multiplied by {}: {:?}", multiplier, result);
}

// =========================================================
// Fn, FnMut, FnOnce — The three closure traits
// =========================================================
// Every closure implements one or more of these traits:
//
//   FnOnce: Can be called ONCE. Takes ownership of captured variables.
//           All closures implement this (you can always call a closure at least once).
//
//   FnMut:  Can be called MULTIPLE times. Mutates captured variables.
//           Closures that mutably capture implement this (and FnOnce).
//
//   Fn:     Can be called MULTIPLE times. Does not mutate captures.
//           Pure closures implement this (and FnMut and FnOnce).
//
// When writing generic functions that accept closures, use the least restrictive bound:
//   - If you call the closure once: FnOnce
//   - If you call it multiple times and it might mutate: FnMut
//   - If you call it multiple times and it doesn't mutate: Fn

fn apply_once<F: FnOnce() -> String>(f: F) -> String {
    f() // can only call f once (FnOnce)
}

fn apply_many<F: Fn(i32) -> i32>(f: F, values: &[i32]) -> Vec<i32> {
    values.iter().map(|&v| f(v)).collect()
}

fn apply_with_mutation<F: FnMut(i32)>(mut f: F, values: &[i32]) {
    for &v in values {
        f(v); // calls the potentially-mutating closure
    }
}

fn demonstrate_fn_traits() {
    println!("\n=== Fn, FnMut, FnOnce ===");

    // FnOnce — closure that consumes a captured value:
    let greeting = String::from("Hello");
    let greeter = move || format!("{}, World!", greeting); // greeting is moved in
    println!("{}", apply_once(greeter));
    // greeter has been consumed — cannot call again

    // Fn — pure closure:
    let factor = 10;
    let multiplied = apply_many(|x| x * factor, &[1, 2, 3, 4, 5]);
    println!("Multiplied: {:?}", multiplied);

    // FnMut — mutating closure:
    let mut sum = 0;
    apply_with_mutation(|v| sum += v, &[1, 2, 3, 4, 5]);
    println!("Sum: {}", sum);

    // Returning closures from functions:
    fn make_adder(n: i32) -> impl Fn(i32) -> i32 {
        move |x| x + n // `move` because `n` must be owned by the closure
    }
    let add5 = make_adder(5);
    let add10 = make_adder(10);
    println!("add5(3) = {}", add5(3));
    println!("add10(3) = {}", add10(3));
}

// =========================================================
// The Iterator Trait
// =========================================================

fn demonstrate_iterators() {
    println!("\n=== Iterators ===");

    // Any type that implements Iterator can be used in for loops
    // and has access to map, filter, fold, collect, and 70+ other methods.
    //
    // The Iterator trait has one required method:
    //   fn next(&mut self) -> Option<Self::Item>

    let v = vec![1, 2, 3, 4, 5];

    // iter() — iterates over REFERENCES (&T):
    let mut iter = v.iter();
    println!("Manual next calls:");
    println!("  {:?}", iter.next()); // Some(&1)
    println!("  {:?}", iter.next()); // Some(&2)
    println!("  {:?}", iter.next()); // Some(&3)
    // ... and so on until None

    // for loop uses .into_iter() automatically:
    print!("for loop: ");
    for x in &v {  // &v gives an iterator over &i32
        print!("{} ", x);
    }
    println!();

    // Three iterator methods on collections:
    // .iter()       -> iterates over &T (borrows)
    // .iter_mut()   -> iterates over &mut T (mutable borrows)
    // .into_iter()  -> iterates over T (consumes, takes ownership)

    let mut mutable_v = vec![1, 2, 3, 4, 5];
    for x in mutable_v.iter_mut() {
        *x *= 2; // dereference to modify through &mut i32
    }
    println!("Doubled in place: {:?}", mutable_v);

    // into_iter consumes the vec:
    let owned_v = vec!["hello", "world"];
    for s in owned_v.into_iter() { // owned_v is consumed
        println!("Owned: {}", s);
    }
    // owned_v is no longer valid

    // Range iterators:
    print!("1..=5: ");
    for i in 1..=5 {
        print!("{} ", i);
    }
    println!();
}

// =========================================================
// Iterator Adapters — lazy transformations
// =========================================================

fn demonstrate_iterator_adapters() {
    println!("\n=== Iterator Adapters (lazy) ===");

    let v = vec![1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

    // .map(|x| ...) — transform each element:
    let doubled: Vec<i32> = v.iter().map(|&x| x * 2).collect();
    println!("map (*2): {:?}", doubled);

    // .filter(|x| ...) — keep elements where predicate is true:
    let evens: Vec<&i32> = v.iter().filter(|&&x| x % 2 == 0).collect();
    println!("filter (even): {:?}", evens);

    // .map + .filter chained:
    let result: Vec<i32> = v.iter()
        .map(|&x| x * 3)
        .filter(|&x| x > 10)
        .collect();
    println!("map(*3).filter(>10): {:?}", result);

    // .chain — concatenate two iterators:
    let a = vec![1, 2, 3];
    let b = vec![4, 5, 6];
    let chained: Vec<&i32> = a.iter().chain(b.iter()).collect();
    println!("chain: {:?}", chained);

    // .zip — pair elements from two iterators:
    let names = vec!["Alice", "Bob", "Carol"];
    let scores = vec![95, 87, 92];
    let pairs: Vec<(&&str, &i32)> = names.iter().zip(scores.iter()).collect();
    println!("zip: {:?}", pairs);

    // .enumerate — add index to each element:
    for (i, &val) in v.iter().enumerate().take(3) {
        println!("  v[{}] = {}", i, val);
    }

    // .take(n) — take only the first n elements:
    let first_three: Vec<&i32> = v.iter().take(3).collect();
    println!("take(3): {:?}", first_three);

    // .skip(n) — skip the first n elements:
    let after_three: Vec<&i32> = v.iter().skip(3).collect();
    println!("skip(3): {:?}", after_three);

    // .flat_map — map + flatten (each element produces an iterator):
    let words = vec!["hello world", "foo bar baz"];
    let all_words: Vec<&str> = words.iter()
        .flat_map(|s| s.split_whitespace())
        .collect();
    println!("flat_map (split words): {:?}", all_words);

    // .flatten — flatten one level of nesting:
    let nested = vec![vec![1, 2], vec![3, 4], vec![5, 6]];
    let flat: Vec<&i32> = nested.iter().flatten().collect();
    println!("flatten: {:?}", flat);

    // .peekable — peek at the next element without consuming:
    let mut peekable = v.iter().peekable();
    println!("peek: {:?}", peekable.peek()); // Some(&1) — not consumed
    println!("next: {:?}", peekable.next()); // Some(&1) — consumed
    println!("next: {:?}", peekable.next()); // Some(&2)

    // .step_by — iterate with a custom step:
    let stepped: Vec<i32> = (0..20).step_by(3).collect();
    println!("step_by(3): {:?}", stepped);

    // .windows — sliding windows of size n:
    let windows: Vec<&[i32]> = [1, 2, 3, 4, 5].windows(3).collect();
    println!("windows(3): {:?}", windows);

    // .chunks — non-overlapping chunks of size n:
    let chunks: Vec<&[i32]> = [1, 2, 3, 4, 5, 6].chunks(2).collect();
    println!("chunks(2): {:?}", chunks);
}

// =========================================================
// Iterator Consumers — methods that finalize the chain
// =========================================================

fn demonstrate_iterator_consumers() {
    println!("\n=== Iterator Consumers ===");

    let v = vec![1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

    // .collect() — gather into a collection:
    let vec_result: Vec<i32> = (1..=5).collect();
    println!("collect Vec: {:?}", vec_result);

    use std::collections::HashMap;
    let map: HashMap<&str, i32> = vec![("a", 1), ("b", 2), ("c", 3)]
        .into_iter()
        .collect();
    println!("collect HashMap: {:?}", map);

    // .sum() — sum all elements:
    let sum: i32 = v.iter().sum();
    println!("sum: {}", sum); // 55

    // .product() — multiply all elements:
    let product: i64 = (1..=5).map(|x| x as i64).product();
    println!("product 1..=5: {}", product); // 120

    // .count() — count elements:
    let count = v.iter().filter(|&&x| x > 5).count();
    println!("count > 5: {}", count); // 5

    // .min() and .max() — find extreme values:
    println!("min: {:?}, max: {:?}", v.iter().min(), v.iter().max());

    // .fold(init, |acc, x| ...) — general accumulation (like reduce):
    let sum_via_fold = v.iter().fold(0, |acc, &x| acc + x);
    println!("fold sum: {}", sum_via_fold);

    // Build a custom structure via fold:
    let csv = v.iter().fold(String::new(), |mut s, &n| {
        if !s.is_empty() { s.push(','); }
        s.push_str(&n.to_string());
        s
    });
    println!("fold to CSV: {}", csv);

    // .any(|x| ...) — true if any element matches:
    println!("any > 5: {}", v.iter().any(|&x| x > 5));    // true
    println!("any > 100: {}", v.iter().any(|&x| x > 100)); // false

    // .all(|x| ...) — true if ALL elements match:
    println!("all > 0: {}", v.iter().all(|&x| x > 0));  // true
    println!("all > 5: {}", v.iter().all(|&x| x > 5));  // false

    // .find(|x| ...) — first element matching predicate:
    println!("find > 5: {:?}", v.iter().find(|&&x| x > 5)); // Some(&6)

    // .position(|x| ...) — index of first matching element:
    println!("position > 5: {:?}", v.iter().position(|&x| x > 5)); // Some(5)

    // .for_each(|x| ...) — like a for loop, used for side effects:
    print!("for_each: ");
    v.iter().take(5).for_each(|&x| print!("{} ", x));
    println!();

    // .reduce(|acc, x| ...) — like fold but uses first element as initial value:
    let max = v.iter().copied().reduce(|a, b| if a > b { a } else { b });
    println!("reduce max: {:?}", max); // Some(10)

    // .unzip() — split an iterator of pairs into two collections:
    let pairs = vec![(1, 'a'), (2, 'b'), (3, 'c')];
    let (nums, chars): (Vec<i32>, Vec<char>) = pairs.into_iter().unzip();
    println!("unzip: {:?} {:?}", nums, chars);
}

// =========================================================
// Demonstrating Lazy Evaluation
// =========================================================

fn demonstrate_lazy_evaluation() {
    println!("\n=== Lazy Evaluation ===");

    // Iterators do NO work until consumed.
    // This means you can build a chain and it costs nothing until you consume it.

    // This creates the adapters but does NO iteration:
    let lazy_chain = (0..1_000_000)
        .filter(|x| x % 2 == 0)
        .map(|x| x * x);
    // Nothing has been computed yet!
    println!("lazy_chain built — no work done yet");

    // Only when we consume it does any work happen:
    let first_five: Vec<i64> = lazy_chain.take(5).collect();
    println!("First 5 even squares: {:?}", first_five);
    // Only processed 10 numbers (0,2,4,6,8) to get 5 even squares.
    // Did NOT process 1,000,000 numbers!

    // Infinite iterators — only possible because of laziness:
    let naturals = 0u64..; // 0, 1, 2, 3, ... infinite!

    // .take() makes it finite before collecting:
    let first_ten: Vec<u64> = naturals.take(10).collect();
    println!("First 10 naturals: {:?}", first_ten);

    // Generate Fibonacci sequence lazily:
    let fibonacci = std::iter::successors(Some((0u64, 1u64)), |&(a, b)| Some((b, a + b)))
        .map(|(a, _)| a);

    let first_fib: Vec<u64> = fibonacci.take(10).collect();
    println!("First 10 Fibonacci: {:?}", first_fib);
}

// =========================================================
// Real-World Example: Processing Data with Iterator Chains
// =========================================================

fn demonstrate_chaining() {
    println!("\n=== Real-World Iterator Chain ===");

    struct Student {
        name: &'static str,
        grade: u32,
        passed: bool,
    }

    let students = vec![
        Student { name: "Alice", grade: 92, passed: true },
        Student { name: "Bob",   grade: 45, passed: false },
        Student { name: "Carol", grade: 87, passed: true },
        Student { name: "Dave",  grade: 73, passed: true },
        Student { name: "Eve",   grade: 61, passed: false },
        Student { name: "Frank", grade: 95, passed: true },
    ];

    // Find names of passing students with grade above 80, sorted, formatted:
    let honor_roll: Vec<String> = students.iter()
        .filter(|s| s.passed && s.grade > 80)
        .map(|s| format!("{} ({})", s.name, s.grade))
        .collect();

    println!("Honor roll: {:?}", honor_roll);

    // Average grade of passing students:
    let passing: Vec<&Student> = students.iter().filter(|s| s.passed).collect();
    let avg = passing.iter().map(|s| s.grade).sum::<u32>() as f64
        / passing.len() as f64;
    println!("Average grade (passing): {:.1}", avg);

    // This ENTIRE chain compiles to a simple loop — zero abstraction overhead.
    // The compiler eliminates the intermediate Vec<&Student> when inlined.
}
