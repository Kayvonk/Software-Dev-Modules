# Hash Tables

## What You'll Learn
- How hash tables achieve O(1) average-case operations
- Hash functions, buckets, and collision handling (chaining vs open addressing)
- Load factor and rehashing
- Python's `dict` and C++'s `unordered_map`
- Classic hash table problems: two-sum, word frequency, group anagrams

## Explanation

A hash table maps keys to values in O(1) average time. The trick is a *hash function*: a function that converts any key into an integer, which is then mapped to a bucket index (`index = hash(key) % num_buckets`). To find a value, compute the same hash, go to that bucket, and read the value — no search required.

The problem is *collisions*: two different keys might hash to the same bucket. Separate chaining handles this by making each bucket a linked list — multiple key-value pairs can share a bucket. Open addressing finds the next empty slot in the table. Both strategies ensure correctness; their performance depends on the *load factor* (number of entries divided by number of buckets). When the load factor gets too high (Python uses ~2/3, C++ `unordered_map` uses 1.0), the table *rehashes*: it doubles in size and moves all entries to new bucket positions.

The hash function quality matters enormously. A perfect hash function distributes keys uniformly — each bucket has roughly `n/m` entries on average. A bad hash function (say, always returning the same value) degrades to O(n) because all keys pile into one bucket. Python and C++ have good built-in hash functions for strings and integers. For custom types, you must implement `__hash__` (Python) or specialize `std::hash` (C++).

## Key Concepts

```python
# Python dict — implemented as a hash table
d = {}
d["alice"] = 95      # O(1) insert
d["alice"]           # O(1) lookup
"alice" in d         # O(1) membership test
del d["alice"]       # O(1) delete

# Safe access patterns
d.get("missing", 0)  # returns 0 if not found (no KeyError)
d.setdefault("new", [])  # initialize if not present

# Counting with defaultdict
from collections import defaultdict
freq = defaultdict(int)
for word in text.split():
    freq[word] += 1
```

```python
# Two-sum in O(n) using a hash table
def two_sum(nums, target):
    seen = {}   # value → index
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return (seen[complement], i)
        seen[num] = i
    return None
```

```cpp
/* C++ unordered_map */
#include <unordered_map>
unordered_map<string, int> m;
m["alice"] = 95;              // insert/update
m.at("alice");                // lookup, throws if missing
m.count("alice");             // 1 if exists, 0 if not
m.find("alice");              // returns iterator
m.erase("alice");             // delete
for (auto &[k, v] : m) {}    // iterate
```

```
Hash table complexity:
            Average     Worst case
Insert:      O(1)         O(n)    ← all keys collide
Lookup:      O(1)         O(n)
Delete:      O(1)         O(n)
Space:       O(n)

"Worst case" only happens with a bad hash function or adversarial input.
In practice, with a good hash function: O(1) for everything.
```

## Common Mistakes

**Mistake 1: Using mutable objects as dict keys**
Dict keys must be *hashable* — immutable in Python. Lists, sets, and dicts cannot be keys because their hash would change as they're modified.

```python
d = {}
d[[1, 2]] = "value"    # TypeError: unhashable type: 'list'
d[(1, 2)] = "value"    # OK: tuple is immutable and hashable
```

**Mistake 2: Relying on dict ordering in Python < 3.7**
Python 3.7+ guarantees insertion order. Earlier versions don't. If you need sorted order, use `sorted(d.items())`.

**Mistake 3: Not checking for key existence before access in C++**
`unordered_map::operator[]` inserts a default value if the key is missing — which modifies the map silently.

```cpp
unordered_map<string, int> m;
// BAD: inserts "missing" = 0 into the map!
if (m["missing"] == 0) { /* ... */ }

// CORRECT: check with count() or find()
if (m.count("missing") == 0) { /* key doesn't exist */ }
if (m.find("missing") == m.end()) { /* key doesn't exist */ }
```

## Try It

1. Implement `first_non_repeating_char(s)`: find the first character that appears exactly once. Use a hash map to count frequencies, then scan the string again.

2. Given two lists, find their intersection (elements in both): implement it using a set for O(n + m) time instead of O(n × m) with nested loops.

3. Design a phone book with `add(name, number)`, `lookup(name)`, and `delete(name)`. Handle the case where a person has multiple phone numbers.

## Summary

Hash tables deliver O(1) average-case insert, lookup, and delete by using a hash function to map keys to bucket indices. Collisions are resolved by chaining (linked lists in buckets) or open addressing (probing for empty slots). The load factor governs performance — too high means more collisions; rehashing at a threshold keeps average performance constant. Python's `dict` and `set`, and C++'s `unordered_map` and `unordered_set`, are highly optimized hash table implementations. Use hash tables whenever you need O(1) lookup by a key, counting frequencies, or membership testing.
