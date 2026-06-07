// Module 12.02 — Collections
//
// Rust's standard library provides efficient, safe collection types.
// All collections are generic, heap-allocated, and owned by a single variable.
//
// WHEN TO USE WHICH COLLECTION:
//   Vec<T>        — ordered list; access by index; push/pop from end
//   VecDeque<T>   — queue/deque; push/pop from BOTH ends efficiently
//   LinkedList<T> — rarely used; prefer Vec or VecDeque
//   HashMap<K,V>  — key-value store; O(1) lookup by key
//   BTreeMap<K,V> — key-value store; sorted by key; O(log n) lookup
//   HashSet<T>    — unique values; O(1) membership test
//   BTreeSet<T>   — unique values; sorted
//   BinaryHeap<T> — priority queue; always yields max first
//
// In practice: Vec, HashMap, and HashSet cover 90% of use cases.

use std::collections::{HashMap, HashSet, VecDeque, BTreeMap};

fn main() {
    demonstrate_vec();
    demonstrate_hashmap();
    demonstrate_hashset();
    demonstrate_vecdeque();
    demonstrate_btreemap();
    demonstrate_collection_patterns();
}

// =========================================================
// Vec<T> — The most commonly used collection
// =========================================================

fn demonstrate_vec() {
    println!("=== Vec<T> ===");

    // Creating a Vec:
    let mut v: Vec<i32> = Vec::new();       // empty, type annotated
    let v2 = vec![1, 2, 3, 4, 5];          // with the vec! macro
    let v3: Vec<i32> = (1..=10).collect(); // from an iterator
    let zeros = vec![0; 5];                // [0, 0, 0, 0, 0] — 5 zeros

    println!("v2: {:?}", v2);
    println!("v3: {:?}", v3);
    println!("zeros: {:?}", zeros);

    // Adding elements:
    v.push(10);
    v.push(20);
    v.push(30);
    println!("After push: {:?}", v);

    // Inserting at a position (shifts elements right — O(n)):
    v.insert(1, 15); // insert 15 at index 1
    println!("After insert at 1: {:?}", v);

    // Removing elements:
    let popped = v.pop();       // removes and returns the last element
    println!("Popped: {:?}, vec: {:?}", popped, v);

    let removed = v.remove(1);  // removes element at index 1, shifts left (O(n))
    println!("Removed index 1: {}, vec: {:?}", removed, v);

    v.push(100);
    v.push(200);
    let swapped = v.swap_remove(0); // fast remove (swaps with last, O(1)), changes order
    println!("swap_remove at 0: {}, vec: {:?}", swapped, v);

    // Accessing elements:
    let v = vec![10, 20, 30, 40, 50];

    // Index access (panics if out of bounds):
    println!("v[2] = {}", v[2]);

    // Safe access (returns Option):
    println!("v.get(2) = {:?}", v.get(2));   // Some(&30)
    println!("v.get(99) = {:?}", v.get(99)); // None — no panic!

    // Iteration:
    print!("Iterate: ");
    for &x in &v {
        print!("{} ", x);
    }
    println!();

    // Slices — references to a range of the Vec:
    let slice: &[i32] = &v[1..4]; // [20, 30, 40]
    println!("Slice [1..4]: {:?}", slice);

    // Useful methods:
    let mut sortable = vec![3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5];
    sortable.sort();
    println!("Sorted: {:?}", sortable);

    sortable.dedup(); // remove CONSECUTIVE duplicates (sort first for all-dedup)
    println!("Deduped: {:?}", sortable);

    sortable.sort_by(|a, b| b.cmp(a)); // sort descending
    println!("Sorted desc: {:?}", sortable);

    let mut v2 = vec![1, 2, 3];
    v2.extend([4, 5, 6]); // add multiple elements
    println!("Extended: {:?}", v2);

    v2.retain(|&x| x % 2 != 0); // keep only odd numbers
    println!("Retained odd: {:?}", v2);

    // len, is_empty, capacity:
    let cap_demo = Vec::<i32>::with_capacity(100); // pre-allocate 100 slots
    println!("len: {}, capacity: {}", cap_demo.len(), cap_demo.capacity());

    // contains:
    let v = vec![1, 2, 3, 4, 5];
    println!("contains 3: {}", v.contains(&3));
    println!("contains 9: {}", v.contains(&9));

    // split_at, windows, chunks:
    let (left, right) = v.split_at(3); // [1,2,3] and [4,5]
    println!("split_at(3): {:?} | {:?}", left, right);

    // Concatenating Vecs:
    let a = vec![1, 2, 3];
    let mut b = vec![4, 5, 6];
    b.extend_from_slice(&a); // append a into b
    println!("concat: {:?}", b);

    // Flattening:
    let nested = vec![vec![1, 2], vec![3, 4], vec![5]];
    let flat: Vec<i32> = nested.into_iter().flatten().collect();
    println!("flat: {:?}", flat);
}

// =========================================================
// HashMap<K, V> — Key-value store
// =========================================================

fn demonstrate_hashmap() {
    println!("\n=== HashMap<K, V> ===");

    // Creating a HashMap:
    let mut scores: HashMap<String, i32> = HashMap::new();

    // Inserting (insert returns the OLD value if key existed):
    scores.insert(String::from("Alice"), 95);
    scores.insert(String::from("Bob"), 87);
    scores.insert(String::from("Carol"), 92);
    println!("scores: {:?}", scores);

    // Building from iterator:
    let names = vec!["Dave", "Eve", "Frank"];
    let vals = vec![78, 91, 85];
    let more_scores: HashMap<&str, i32> = names.into_iter().zip(vals.into_iter()).collect();
    println!("more_scores: {:?}", more_scores);

    // Accessing values:
    // Index access panics if key not found:
    println!("Alice: {}", scores["Alice"]);

    // .get() returns Option<&V>:
    println!("Bob: {:?}", scores.get("Bob"));       // Some(&87)
    println!("Unknown: {:?}", scores.get("Zara"));  // None

    // Checking existence:
    println!("contains Alice: {}", scores.contains_key("Alice"));
    println!("contains Zara: {}", scores.contains_key("Zara"));

    // Updating values:
    scores.insert(String::from("Alice"), 98); // overwrite existing
    println!("Alice updated: {:?}", scores.get("Alice"));

    // The Entry API — the most elegant pattern for conditional inserts:
    // .entry(key).or_insert(default) — insert if not present, return &mut V
    scores.entry(String::from("Grace")).or_insert(75); // Grace not present — inserted
    scores.entry(String::from("Alice")).or_insert(0);  // Alice present — NOT changed

    println!("After entry API: {:?}", scores.get("Grace")); // Some(&75)
    println!("Alice unchanged: {:?}", scores.get("Alice")); // Some(&98)

    // .entry().or_insert() returns &mut V — use it to modify in place:
    let alice_score = scores.entry(String::from("Alice")).or_insert(0);
    *alice_score += 2; // increment
    println!("Alice after increment: {:?}", scores.get("Alice")); // Some(&100)

    // Word count example using entry API:
    let text = "the quick brown fox jumps over the lazy dog the fox";
    let mut word_count: HashMap<&str, u32> = HashMap::new();

    for word in text.split_whitespace() {
        let count = word_count.entry(word).or_insert(0);
        *count += 1;
    }
    println!("Word count: {:?}", word_count);

    // Removing entries:
    let removed = scores.remove("Bob");
    println!("Removed Bob: {:?}", removed); // Some(87)

    // Iterating:
    println!("All scores:");
    for (name, score) in &scores {
        println!("  {}: {}", name, score);
    }

    // Keys and values:
    let keys: Vec<&String> = scores.keys().collect();
    let values: Vec<&i32> = scores.values().collect();
    println!("Keys: {:?}", keys);
    println!("Values: {:?}", values);

    // len and is_empty:
    println!("Count: {}, empty: {}", scores.len(), scores.is_empty());
}

// =========================================================
// HashSet<T> — Unique values
// =========================================================

fn demonstrate_hashset() {
    println!("\n=== HashSet<T> ===");

    // HashSet stores unique values. Inserting a duplicate has no effect.

    let mut set_a: HashSet<i32> = HashSet::new();
    set_a.insert(1);
    set_a.insert(2);
    set_a.insert(3);
    set_a.insert(2); // duplicate — ignored silently
    println!("set_a: {:?}", set_a);

    // Building from a Vec (removes duplicates):
    let vec_with_dups = vec![1, 2, 2, 3, 3, 3, 4];
    let unique: HashSet<i32> = vec_with_dups.into_iter().collect();
    println!("Deduped via HashSet: {:?}", unique);

    let set_b: HashSet<i32> = [2, 3, 4, 5, 6].iter().cloned().collect();
    println!("set_b: {:?}", set_b);

    // Set operations:
    let union: HashSet<&i32> = set_a.union(&set_b).collect();
    println!("union: {:?}", union); // {1, 2, 3, 4, 5, 6}

    let intersection: HashSet<&i32> = set_a.intersection(&set_b).collect();
    println!("intersection: {:?}", intersection); // {2, 3}

    let difference: HashSet<&i32> = set_a.difference(&set_b).collect();
    println!("a - b: {:?}", difference); // {1}

    let sym_diff: HashSet<&i32> = set_a.symmetric_difference(&set_b).collect();
    println!("symmetric difference: {:?}", sym_diff); // {1, 4, 5, 6}

    // Subset / superset:
    let small: HashSet<i32> = [2, 3].iter().cloned().collect();
    println!("small is subset of a: {}", small.is_subset(&set_a));
    println!("a is superset of small: {}", set_a.is_superset(&small));
    println!("a and b are disjoint: {}", set_a.is_disjoint(&set_b));

    // Membership:
    println!("a contains 2: {}", set_a.contains(&2));
    println!("a contains 9: {}", set_a.contains(&9));

    // Remove:
    set_a.remove(&1);
    println!("After remove 1: {:?}", set_a);
}

// =========================================================
// VecDeque<T> — Double-ended queue
// =========================================================

fn demonstrate_vecdeque() {
    println!("\n=== VecDeque<T> (Queue / Deque) ===");

    // VecDeque supports O(1) push/pop from BOTH ends.
    // Vec only has O(1) push/pop from the BACK.
    // Use VecDeque when you need a queue (FIFO) or deque.

    let mut deque: VecDeque<i32> = VecDeque::new();

    // Push to either end:
    deque.push_back(1);
    deque.push_back(2);
    deque.push_back(3);
    deque.push_front(0); // push to FRONT — this is O(1) (unlike Vec::insert(0, x))
    println!("deque: {:?}", deque); // [0, 1, 2, 3]

    // Pop from either end:
    println!("pop_front: {:?}", deque.pop_front()); // Some(0)
    println!("pop_back: {:?}", deque.pop_back());   // Some(3)
    println!("deque: {:?}", deque);                 // [1, 2]

    // BFS example — classic use case for a queue:
    println!("\nBFS simulation:");
    let mut queue: VecDeque<&str> = VecDeque::new();
    queue.push_back("start");
    queue.push_back("node A");
    queue.push_back("node B");

    while let Some(node) = queue.pop_front() {
        println!("  Visiting: {}", node);
    }

    // Convert between Vec and VecDeque:
    let v = vec![1, 2, 3, 4, 5];
    let mut d: VecDeque<i32> = v.into(); // Vec -> VecDeque
    d.push_front(0);
    let v2: Vec<i32> = d.into(); // VecDeque -> Vec
    println!("Converted back to Vec: {:?}", v2);
}

// =========================================================
// BTreeMap<K, V> — Sorted key-value store
// =========================================================

fn demonstrate_btreemap() {
    println!("\n=== BTreeMap<K, V> (Sorted) ===");

    // BTreeMap stores keys in sorted order. Use when you need:
    // - Sorted iteration
    // - Range queries
    // - Predictable order (HashMap order is random)

    let mut map: BTreeMap<&str, i32> = BTreeMap::new();
    map.insert("banana", 3);
    map.insert("apple", 5);
    map.insert("cherry", 2);
    map.insert("date", 7);

    // Iteration is always in sorted key order:
    println!("BTreeMap (sorted):");
    for (key, val) in &map {
        println!("  {}: {}", key, val);
    }

    // Range queries:
    use std::ops::Bound::Included;
    let range: Vec<(&&str, &i32)> = map
        .range((Included(&"apple"), Included(&"cherry")))
        .collect();
    println!("Range apple..=cherry: {:?}", range);

    // All API is the same as HashMap: get, insert, remove, contains_key, entry, etc.
}

// =========================================================
// Common Collection Patterns
// =========================================================

fn demonstrate_collection_patterns() {
    println!("\n=== Common Patterns ===");

    // --- Pattern 1: Group items by a key ---
    let words = vec!["hello", "world", "hi", "hey", "wow", "woo", "help"];
    let mut by_first_letter: HashMap<char, Vec<&str>> = HashMap::new();

    for word in &words {
        let first = word.chars().next().unwrap();
        by_first_letter.entry(first).or_insert_with(Vec::new).push(word);
    }
    println!("Grouped by first letter: {:?}", by_first_letter);

    // --- Pattern 2: Count occurrences ---
    let items = vec!["apple", "banana", "apple", "cherry", "banana", "apple"];
    let counts: HashMap<&&str, usize> = items.iter()
        .fold(HashMap::new(), |mut map, item| {
            *map.entry(item).or_insert(0) += 1;
            map
        });
    println!("Counts: {:?}", counts);

    // --- Pattern 3: Deduplicate while preserving order ---
    let data = vec![3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5];
    let mut seen = HashSet::new();
    let unique_ordered: Vec<i32> = data.into_iter()
        .filter(|x| seen.insert(*x)) // insert returns false if already present
        .collect();
    println!("Unique ordered: {:?}", unique_ordered);

    // --- Pattern 4: Find most common element ---
    let data = vec!["a", "b", "a", "c", "a", "b", "a"];
    let mut freq: HashMap<&&str, i32> = HashMap::new();
    for item in &data {
        *freq.entry(item).or_insert(0) += 1;
    }
    let most_common = freq.iter().max_by_key(|(_, &count)| count);
    println!("Most common: {:?}", most_common);

    // --- Pattern 5: Partition into two Vecs ---
    let numbers = vec![1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
    let (evens, odds): (Vec<i32>, Vec<i32>) = numbers.into_iter().partition(|&x| x % 2 == 0);
    println!("Evens: {:?}", evens);
    println!("Odds: {:?}", odds);

    // --- Pattern 6: Sort by a derived value ---
    let mut words = vec!["banana", "apple", "kiwi", "elderberry", "fig"];
    words.sort_by_key(|s| s.len()); // sort by string length
    println!("Sorted by length: {:?}", words);

    // Sort descending:
    words.sort_by(|a, b| b.len().cmp(&a.len()));
    println!("Sorted by length desc: {:?}", words);
}
