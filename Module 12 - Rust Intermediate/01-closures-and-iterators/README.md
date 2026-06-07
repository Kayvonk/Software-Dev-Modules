# Closures and Iterators

## What You'll Learn
- How to define closures and how they differ from regular functions
- The three closure traits: `Fn`, `FnMut`, `FnOnce`
- How closures capture their environment (by reference, mutable reference, or move)
- The `Iterator` trait and how to implement it
- Iterator adapters: `map`, `filter`, `flat_map`, `zip`, `chain`, `take`, `skip`, and more
- Iterator consumers: `collect`, `sum`, `fold`, `any`, `all`, `find`
- Why Rust iterators are lazy and zero-cost

## Explanation

### Closures: Anonymous Functions That Remember Their Scope

A closure is an anonymous function that can capture variables from its surrounding environment. The syntax `|params| expression` defines a closure inline, without needing a name or a separate function declaration. Closures are most useful when passed to iterator methods, used as callbacks, or returned from functions.

Unlike regular functions, closures can reference (or own) variables from the scope where they were defined. This capturing happens in three modes: by immutable reference (`&T`), by mutable reference (`&mut T`), or by ownership (with the `move` keyword). The Rust compiler infers the capture mode automatically — the least restrictive mode that satisfies the closure's usage. If the closure only reads a variable, it borrows immutably. If it writes, it borrows mutably. If you use `move`, it takes ownership regardless.

The three closure traits — `Fn`, `FnMut`, and `FnOnce` — correspond to these capture modes. All closures implement `FnOnce` (they can be called at least once). Closures that don't mutate captures also implement `FnMut` and `Fn`. When writing functions that accept closures, use the least restrictive trait bound that satisfies your usage.

### Iterators: Lazy Sequences

The `Iterator` trait defines one method: `next()`, which returns `Option<Self::Item>` — either the next value, or `None` when the sequence is exhausted. Implementing just `next()` gives you access to over 70 methods for free: `map`, `filter`, `fold`, `collect`, `sum`, `any`, `all`, `find`, `zip`, `chain`, and many more.

The critical property of Rust iterators is **laziness**: no work is done until you consume the iterator. A call to `.map(|x| x * 2).filter(|x| x > 5)` does not allocate any intermediate storage or process any elements. It builds a description of transformations. Only when you call `.collect()`, `.sum()`, `.for_each()`, or another consuming method does any actual computation happen — and only the elements needed to produce the result are ever processed.

### Zero-Cost Abstraction

Rust's iterator chains compile down to the same machine code as hand-written loops. The compiler monomorphizes each closure (generates a specific version for the captured type), inlines the iterator methods, and optimizes the resulting code. There is no heap allocation for intermediate results, no virtual dispatch, and no overhead compared to writing the loop yourself. This is what "zero-cost abstraction" means in practice: the high-level code is as fast as the low-level equivalent.

## Key Concepts

### Closure Syntax

```rust
// Minimal — types inferred:
let add = |x, y| x + y;

// With types — explicit:
let add: fn(i32, i32) -> i32 = |x, y| x + y;

// Multi-line:
let process = |x: i32| {
    let doubled = x * 2;
    doubled + 1
};

// Closures capture the environment:
let base = 10;
let add_base = |x| x + base;  // borrows `base`
println!("{}", add_base(5));   // 15

// move — take ownership:
let data = vec![1, 2, 3];
let owns_data = move || println!("{:?}", data);
// data is moved into the closure — cannot use data here anymore
```

### The Three Closure Traits

```rust
// FnOnce — called once, consumes captured values:
fn call_once<F: FnOnce() -> String>(f: F) -> String { f() }

// FnMut — called multiple times, mutates captures:
fn call_many<F: FnMut(i32) -> i32>(mut f: F, v: &[i32]) -> Vec<i32> {
    v.iter().map(|&x| f(x)).collect()
}

// Fn — called many times, doesn't mutate:
fn apply<F: Fn(i32) -> bool>(f: F, v: &[i32]) -> Vec<&i32> {
    v.iter().filter(|&&x| f(x)).collect()
}

// Returning a closure from a function (must use move):
fn make_multiplier(factor: i32) -> impl Fn(i32) -> i32 {
    move |x| x * factor   // factor must be owned by closure to survive the function
}
let triple = make_multiplier(3);
println!("{}", triple(5)); // 15
```

### Iterator Adapters (lazy — do nothing until consumed)

```rust
let v = vec![1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

// map — transform each element:
v.iter().map(|&x| x * 2)

// filter — keep matching elements:
v.iter().filter(|&&x| x % 2 == 0)

// flat_map — map + flatten:
v.iter().flat_map(|&x| vec![x, x * 10])

// chain — concatenate two iterators:
v.iter().chain([11, 12, 13].iter())

// zip — pair elements from two iterators:
v.iter().zip(["a","b","c","d","e"].iter())

// enumerate — add index:
v.iter().enumerate()   // yields (0, &1), (1, &2), ...

// take(n) — first n elements:
v.iter().take(3)        // &1, &2, &3

// skip(n) — after first n elements:
v.iter().skip(3)        // &4, &5, ..., &10

// take_while / skip_while — predicate-based:
v.iter().take_while(|&&x| x < 5)  // &1, &2, &3, &4
v.iter().skip_while(|&&x| x < 5)  // &5, &6, ..., &10

// step_by — custom step:
(0..20).step_by(3)    // 0, 3, 6, 9, 12, 15, 18

// peekable — look ahead without consuming:
let mut it = v.iter().peekable();
it.peek();   // returns Option<&&i32> without advancing
it.next();   // advances

// windows / chunks (on slices):
v.windows(3)   // [1,2,3], [2,3,4], ...
v.chunks(3)    // [1,2,3], [4,5,6], ...
```

### Iterator Consumers (eager — trigger computation)

```rust
// collect — gather into a collection:
let v: Vec<i32>          = (1..=5).collect();
let s: HashSet<i32>      = (1..=5).collect();
let m: HashMap<i32, i32> = (1..=5).map(|x| (x, x*x)).collect();

// sum / product:
let sum: i32  = (1..=10).sum();         // 55
let prod: i64 = (1..=5).map(|x| x as i64).product(); // 120

// count:
let n = (1..=10).filter(|x| x % 2 == 0).count(); // 5

// min / max:
(1..=10).min(); // Some(1)
(1..=10).max(); // Some(10)

// find — first matching element:
(1..=10).find(|&x| x > 5); // Some(6)

// position — index of first match:
[1,3,5,6,7].iter().position(|&x| x % 2 == 0); // Some(3)

// any / all:
(1..=10).any(|x| x > 9);  // true
(1..=10).all(|x| x > 0);  // true

// fold — general accumulation:
(1..=5).fold(0, |acc, x| acc + x);  // 15

// for_each — side effects:
(1..=5).for_each(|x| println!("{}", x));
```

### Laziness — Why It Matters

```rust
// This processes 1,000,000 numbers:
let slow: Vec<i32> = (0..1_000_000).collect();
let result = slow.iter().filter(|&&x| x % 2 == 0).take(5).collect::<Vec<_>>();

// This processes only 10 numbers (stops early, thanks to laziness):
let fast: Vec<i32> = (0..1_000_000)
    .filter(|&x| x % 2 == 0)
    .take(5)
    .collect();   // only processes 0,1,2,3,4,5,6,7,8,9 — finds 0,2,4,6,8 and stops

// Infinite iterators are only possible because of laziness:
let naturals = 0u64..;                     // infinite!
let first: Vec<u64> = naturals.take(5).collect(); // fine — takes only 5
```

## Common Mistakes

**Mistake 1: Forgetting that iterators are lazy — calling map without consuming.**
```rust
let v = vec![1, 2, 3];
v.iter().map(|x| println!("{}", x)); // NOTHING HAPPENS — no warning!
// Fix: add .for_each() or collect():
v.iter().for_each(|x| println!("{}", x));
// The compiler will warn: "unused `Map` that must be used"
```

**Mistake 2: Confusion between iter(), iter_mut(), and into_iter().**
```rust
let v = vec![1, 2, 3];
v.iter()        // yields &i32     — v still usable after
v.iter_mut()    // yields &mut i32 — v still usable, elements mutable
v.into_iter()   // yields i32      — v is CONSUMED, no longer usable
```

**Mistake 3: Forgetting to dereference when using &T from iter().**
```rust
let v = vec![1, 2, 3];
let doubled: Vec<i32> = v.iter().map(|x| x * 2).collect(); // error: x is &i32
// Fix option 1: dereference: map(|x| *x * 2)
// Fix option 2: destructure: map(|&x| x * 2)
// Fix option 3: use copied(): v.iter().copied().map(|x| x * 2)
```

**Mistake 4: Trying to collect into the wrong type without specifying.**
```rust
let result = (1..=5).collect(); // error: type must be known at collection point
// Fix: annotate the type:
let result: Vec<i32> = (1..=5).collect();
// Or use turbofish:
let result = (1..=5).collect::<Vec<_>>();
```

## Try It

1. Write a closure that takes two integers and returns their product. Store it in a variable and call it several times.
2. Use `make_adder` (a function that returns a closure) to create `add5` and `add10`. Apply them to a vector using `.map()`.
3. Given `vec![1..=10]`, use a single iterator chain to compute the sum of squares of all odd numbers.
4. Implement the `Iterator` trait for a `Countdown` struct that counts from N down to 1.
5. Use `.zip()` to pair a `Vec<&str>` of names with a `Vec<u32>` of scores. Collect into a `Vec<String>` formatted as `"Alice: 95"`.
6. Find the first number in `(1..1_000_000)` that is divisible by both 7 and 13. Use `.find()`.

## Summary

Closures are anonymous functions that capture their environment. They implement `Fn`, `FnMut`, or `FnOnce` depending on how they use captured variables. Use `move` when the closure needs to own its captures.

Iterators are lazy sequences: adapter methods (`map`, `filter`, `chain`, `zip`, etc.) describe transformations without doing work. Consuming methods (`collect`, `sum`, `for_each`, `fold`, etc.) trigger computation. This laziness enables short-circuiting, infinite sequences, and efficient pipelines.

Rust's iterators compile to the same code as hand-written loops — zero abstraction cost. A chain of `map` and `filter` is not slower than a `for` loop with `if` statements. It is the same code, expressed more clearly.
