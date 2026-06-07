# Collections in Rust

## What You'll Learn
- How to store multiple values with `Vec<T>`
- Key-value lookups with `HashMap<K, V>`
- Unique value sets with `HashSet<T>`
- Double-ended queues with `VecDeque<T>`
- How to iterate over collections efficiently
- When to reach for each collection type

## Explanation

Rust's standard library provides a set of heap-allocated collection types. Unlike arrays and tuples (which live on the stack and have fixed size), collections grow and shrink at runtime. Ownership and borrowing rules apply fully — a collection owns its elements.

All collections are in `std::collections`. `Vec<T>` is used so often it is in the prelude; the rest require an explicit `use`.

## Key Concepts

### Vec<T> — the workhorse dynamic array

```rust
// Create and populate a Vec
let mut scores: Vec<i32> = Vec::new();
scores.push(10);
scores.push(20);
scores.push(30);

// Shorthand macro — type inferred
let colors = vec!["red", "green", "blue"];

// Indexing — panics on out-of-bounds
let first = scores[0]; // 10

// Safe access returns Option<&T>
match scores.get(99) {
    Some(val) => println!("Got {val}"),
    None      => println!("Index out of range"),
}

// Iterating — immutable borrow
for score in &scores {
    println!("{score}");
}

// Iterating — mutable borrow
for score in &mut scores {
    *score += 5; // dereference to modify
}

// Common methods
scores.len();            // number of elements
scores.is_empty();       // bool
scores.contains(&10);    // bool
scores.pop();            // Option<T> — removes last
scores.remove(1);        // removes by index, returns T
scores.retain(|&x| x > 10); // keep only elements > 10
scores.sort();
scores.dedup();          // remove consecutive duplicates (sort first)
scores.extend([100, 200, 300]);
let sliced = &scores[1..3]; // &[i32] slice — zero-copy view
```

### HashMap<K, V> — key-value store

```rust
use std::collections::HashMap;

let mut online_users: HashMap<String, bool> = HashMap::new();

// Insert
online_users.insert("alice".to_string(), true);
online_users.insert("bob".to_string(), false);

// Lookup — returns Option<&V>
if let Some(status) = online_users.get("alice") {
    println!("alice online: {status}");
}

// Insert only if key is absent — very common pattern
online_users.entry("carol".to_string()).or_insert(true);

// Modify in place via entry API
let count = online_users.entry("dave".to_string()).or_insert(false);
// count is &mut V

// Iteration — order is NOT guaranteed
for (user, status) in &online_users {
    println!("{user}: {status}");
}

// Check existence
online_users.contains_key("alice"); // true
online_users.remove("bob");

// Build from an iterator of pairs
let pairs = vec![("x", 1), ("y", 2)];
let map: HashMap<&str, i32> = pairs.into_iter().collect();
```

### HashSet<T> — unique values, O(1) lookup

```rust
use std::collections::HashSet;

let mut admins: HashSet<String> = HashSet::new();
admins.insert("alice".to_string());
admins.insert("alice".to_string()); // duplicate — silently ignored
admins.insert("bob".to_string());

println!("{}", admins.len()); // 2

// Set operations
let moderators: HashSet<String> = vec!["bob".to_string(), "carol".to_string()]
    .into_iter()
    .collect();

let privileged = admins.union(&moderators);          // alice, bob, carol
let overlap    = admins.intersection(&moderators);   // bob
let only_admin = admins.difference(&moderators);     // alice
let xor        = admins.symmetric_difference(&moderators); // alice, carol

// Membership test
if admins.contains("alice") {
    println!("alice is an admin");
}
```

### VecDeque<T> — double-ended queue

```rust
use std::collections::VecDeque;

// Efficient push/pop from BOTH ends — O(1) amortized
// Vec only has O(1) push/pop at the back; front is O(n)
let mut queue: VecDeque<String> = VecDeque::new();

queue.push_back("message-1".to_string());
queue.push_back("message-2".to_string());
queue.push_front("priority".to_string()); // goes to front

// Dequeue from front — FIFO
while let Some(msg) = queue.pop_front() {
    println!("Processing: {msg}");
}
```

### Iterating collections — the iterator adapter chain

```rust
let messages = vec![
    ("alice", "hello"),
    ("bob", "world"),
    ("alice", "bye"),
];

// Filter and collect — ownership transferred
let alice_msgs: Vec<&str> = messages
    .iter()
    .filter(|(author, _)| *author == "alice")
    .map(|(_, content)| *content)
    .collect();

// Count without collecting
let count = messages.iter().filter(|(a, _)| *a == "bob").count();

// Find first match
let found = messages.iter().find(|(a, _)| *a == "alice");

// Any / all
let has_alice = messages.iter().any(|(a, _)| *a == "alice");
let all_alice = messages.iter().all(|(a, _)| *a == "alice"); // false

// Fold (reduce with accumulator)
let total_len: usize = messages.iter().fold(0, |acc, (_, msg)| acc + msg.len());
```

### When to use each

| Collection | Use when |
|---|---|
| `Vec<T>` | Ordered list, append-heavy, random access by index |
| `HashMap<K,V>` | Fast lookup by key, frequency counting, caching |
| `HashSet<T>` | Uniqueness enforcement, membership tests, set math |
| `VecDeque<T>` | Queue/deque — need efficient front AND back operations |
| `BTreeMap<K,V>` | HashMap but keys must stay sorted |
| `BTreeSet<T>` | HashSet but iteration in sorted order |

## Common Mistakes

**1. Indexing a Vec when `.get()` is safer**
```rust
// Panics at runtime if out of bounds
let val = my_vec[999];

// Use .get() for safe access
if let Some(val) = my_vec.get(999) { /* ... */ }
```

**2. Mutating a Vec while holding a reference to it**
```rust
let mut v = vec![1, 2, 3];
let first = &v[0]; // immutable borrow
v.push(4);         // ERROR: mutable borrow while immutable exists
println!("{first}");
```

**3. Forgetting to `use std::collections::HashMap`**
`Vec` and `String` are in the prelude; other collections are not.

**4. Expecting HashMap to preserve insertion order**
It does not. Use `IndexMap` from the `indexmap` crate if you need ordered keys.

**5. Using `.clone()` instead of `.entry()` for HashMap updates**
```rust
// Clunky — double lookup
if !map.contains_key(&key) {
    map.insert(key.clone(), 0);
}

// Idiomatic — single lookup
map.entry(key).or_insert(0);
```

## Try It

1. Build a word-frequency counter: read a string of words, split on whitespace, and use a `HashMap<String, usize>` to count how many times each word appears. Print the top 3 most frequent words.
2. Given two `Vec<i32>`, find all values that appear in both (intersection) without using `HashSet` first, then solve it again using `HashSet`. Compare the approach.
3. Implement a simple FIFO message queue using `VecDeque<String>`. Add 5 messages and then process them one at a time.
4. Use iterator adapters (`.filter()`, `.map()`, `.collect()`) to take a `Vec<i32>`, keep only even numbers, double them, and collect into a new `Vec<i32>`.

## Summary

Rust's collections own their data and enforce borrowing rules like everything else. `Vec<T>` covers most use cases. `HashMap` is the go-to for lookups. `HashSet` enforces uniqueness and enables set algebra. `VecDeque` is the right tool when you need a queue. The iterator API (`filter`, `map`, `collect`, `fold`, `any`, `all`) lets you chain operations over any collection without intermediate allocations.
