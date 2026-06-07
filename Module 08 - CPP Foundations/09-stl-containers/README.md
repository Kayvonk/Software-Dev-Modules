# STL Containers

## What You'll Learn
- The most important STL containers and when to use each
- `vector`, `map`, `set`, `unordered_map`, `stack`, `queue`, and `priority_queue`
- Iterator patterns and range-based for loops
- Structured bindings (C++17) for map iteration
- Choosing the right container based on access pattern and performance needs

## Explanation

The STL (Standard Template Library) gives you a set of battle-tested, highly optimized container classes that handle the grunt work of data management. Before the STL, C++ programmers implemented their own linked lists, hash tables, and dynamic arrays — error-prone work repeated in every project. The STL eliminated this duplication and gave every C++ programmer the same high-quality, interoperable containers.

The choice of container is one of the most important decisions in a program's design. Think of it in terms of questions: "Do I need random access?" → `vector`. "Do I need to look things up by a key?" → `map` or `unordered_map`. "Do I need all elements unique and sorted?" → `set`. "Do I need LIFO?" → `stack`. "Do I need the maximum quickly?" → `priority_queue`. Each container is a trade-off between the speed of different operations — understanding these trade-offs is what separates programmers who write correct code from those who write *fast and correct* code.

The most important container to understand deeply is `vector`. It's essentially a smarter version of a C array: it grows automatically when elements are pushed in, it stores elements contiguously (so cache-friendly iteration is fast), and it has O(1) random access with `[]`. When in doubt, `vector` is usually the right choice — it's fast for most use cases, and switching later is easy because all STL containers share a similar interface. Only reach for `list`, `deque`, or other containers when you have a specific performance need that `vector` can't meet.

## Key Concepts

```cpp
#include <vector>
#include <map>
#include <set>
#include <unordered_map>

/* vector — dynamic array, contiguous memory */
vector<int> v = {1, 2, 3};
v.push_back(4);              // O(1) amortized — appends
v.insert(v.begin(), 0);      // O(n) — inserts at front
cout << v[2] << '\n';        // O(1) random access (unchecked)
cout << v.at(2) << '\n';     // O(1) random access (bounds-checked)
v.reserve(100);              // pre-allocate — avoids reallocation
```

```cpp
/* map — sorted key→value, O(log n) operations */
map<string, int> scores;
scores["Alice"] = 95;
scores["Bob"]   = 87;
scores.at("Alice");          // lookup — throws if key missing
scores.count("Bob");         // 1 if exists, 0 if not
scores.find("Eve");          // returns iterator to end() if not found

for (const auto &[key, val] : scores) {  // C++17 structured binding
    cout << key << ": " << val << '\n';  // sorted alphabetically
}
```

```cpp
/* set — sorted unique values, O(log n) */
set<int> s = {5, 2, 8, 1, 5};  // duplicates silently ignored
s.insert(10);
s.erase(2);
bool found = s.count(5) > 0;   // membership test
```

```cpp
/* unordered_map — hash map, O(1) average */
unordered_map<string, int> freq;
freq["hello"]++;    // creates entry if missing, then increments

/* Container choice summary */
// vector:          random access, O(1) push_back, O(n) insert/erase
// list:            O(1) insert anywhere (if you have iterator), no random access
// set:             sorted unique, O(log n) everything
// map:             sorted key-value, O(log n) everything
// unordered_map:   O(1) average lookup, unsorted, possible hash collisions
// stack/queue:     adapter containers, restricted interface
// priority_queue:  max (or min) always at top, O(log n) push, O(1) top
```

## Common Mistakes

**Mistake 1: Using `map[key]` for lookup when you want to check if the key exists**
`operator[]` on a `map` inserts a default-constructed value if the key doesn't exist! Use `.count()` or `.find()` for safe existence checks.

```cpp
map<string, int> m;
m["hello"] = 5;

// BUG: inserts "world" = 0 into the map!
if (m["world"] == 0) { cout << "not found\n"; }

// CORRECT: count returns 0 or 1
if (m.count("world") == 0) { cout << "not found\n"; }
// OR: find returns end() if missing
if (m.find("world") == m.end()) { cout << "not found\n"; }
```

**Mistake 2: Invalidating iterators by modifying a container during iteration**
Adding or removing elements from a `vector` during a loop can invalidate all iterators, causing crashes or undefined behavior.

```cpp
vector<int> v = {1, 2, 3, 4, 5};
for (auto it = v.begin(); it != v.end(); ++it) {
    v.push_back(*it);  // UNDEFINED BEHAVIOR: push_back may reallocate!
}

// Fix: collect changes and apply after the loop
vector<int> to_add;
for (int x : v) { to_add.push_back(x); }
for (int x : to_add) v.push_back(x);
```

**Mistake 3: Using `list` when `vector` is faster**
Many programmers use `list` thinking "linked lists are faster for insertion." In practice, `vector`'s cache-friendly layout makes it faster for almost all operations, including insertion in the middle, unless you already have an iterator to the position.

## Try It

1. Write a word frequency counter: split a sentence into words, count each word using `unordered_map<string, int>`, then find and print the 3 most frequent words.

2. Implement a "browser history" using a `vector<string>` for the history and a current index. Implement `navigate(url)`, `back()`, `forward()`, and `current()` — navigating forward from an old point discards the forward history.

3. Use a `priority_queue<pair<int,string>>` to implement a simple task scheduler where higher-priority tasks (higher number) run first. Add 5 tasks with priorities 3, 1, 5, 2, 4 and process them in order.

## Summary

STL containers are generic, type-safe, and highly optimized. `vector` is the default choice for sequences — contiguous, fast, flexible. `map` and `unordered_map` solve key-value lookups at O(log n) and O(1) respectively. `set` maintains sorted unique collections. Stack, queue, and priority_queue are adapters over other containers. Always choose the container that matches your access pattern: O(1) random access, O(log n) sorted lookup, O(1) hash lookup, or O(1) front/back operations. Avoid using `map[]` for reads (it inserts) and never modify a container while iterating over it.
