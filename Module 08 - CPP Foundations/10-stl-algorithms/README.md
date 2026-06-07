# STL Algorithms

## What You'll Learn
- How STL algorithms work with iterators to operate on any container
- Searching: `find`, `find_if`, `binary_search`, `lower_bound`
- Sorting: `sort`, `partial_sort`, `nth_element`
- Transforming: `transform`, `fill`, `iota`, `reverse`, `rotate`
- Reducing: `accumulate`, `min_element`, `max_element`, `all_of`, `any_of`
- The erase-remove idiom: `remove_if` + `erase`

## Explanation

STL algorithms live in `<algorithm>` and `<numeric>` and operate on *ranges* defined by two iterators: `[first, last)`. The half-open interval means `first` points to the first element and `last` points *one past* the last element. This design lets algorithms compose cleanly — the output of one algorithm (a new end iterator) can become the input of another.

The power of the iterator model is that the same algorithm works on any compatible container. `std::sort` sorts a `vector`, an `array`, or any sequence with random-access iterators. `std::find` searches a `vector`, a `list`, or any range with input iterators. You write the algorithm once (or use the library's version), and it works everywhere. This is the opposite of a HashMap that has its own `sort()` method, a LinkedList with its own `search()` method, and a BinaryTree with its own `find()` — duplicated, inconsistent, and hard to learn.

Lambdas (anonymous functions, covered in Module 09) are the key to unlocking algorithms' full power. Instead of writing a named comparison function for `sort`, you write an inline lambda: `sort(v.begin(), v.end(), [](int a, int b){ return a > b; })`. This makes the intent visible right at the call site without cluttering the code with dozens of tiny helper functions.

## Key Concepts

```cpp
#include <algorithm>
#include <numeric>

vector<int> v = {3, 1, 4, 1, 5, 9, 2, 6};

/* Searching */
auto it = find(v.begin(), v.end(), 5);   // returns iterator to 5 or end()
int n   = count_if(v.begin(), v.end(), [](int x){ return x > 3; });

/* Sorting */
sort(v.begin(), v.end());               // ascending, O(n log n)
sort(v.begin(), v.end(), greater<int>()); // descending

/* Sorting by custom key */
sort(words.begin(), words.end(),
     [](const string &a, const string &b){ return a.size() < b.size(); });

/* Transforming */
vector<int> out(v.size());
transform(v.begin(), v.end(), out.begin(), [](int x){ return x * x; });

/* Reducing */
int sum  = accumulate(v.begin(), v.end(), 0);
int prod = accumulate(v.begin(), v.end(), 1, multiplies<int>());
auto mi  = min_element(v.begin(), v.end());

/* Boolean queries */
all_of(v.begin(), v.end(), [](int x){ return x > 0; });
any_of(v.begin(), v.end(), [](int x){ return x > 5; });
none_of(v.begin(), v.end(), [](int x){ return x < 0; });
```

```cpp
/* Erase-remove idiom — the standard way to remove elements from vector */
vector<int> v = {1, 2, 3, 4, 5, 6};
// remove_if moves non-matching elements to front, returns iterator to "trash"
auto it = remove_if(v.begin(), v.end(), [](int x){ return x % 2 == 0; });
v.erase(it, v.end());   // physically delete the trash
// v is now {1, 3, 5}
```

```cpp
/* Numeric algorithms from <numeric> */
vector<int> v(10);
iota(v.begin(), v.end(), 1);   // fill with 1, 2, 3, ..., 10
```

## Common Mistakes

**Mistake 1: Calling `std::sort` on a container that doesn't support random access**
`std::sort` requires random-access iterators. `std::list` doesn't have them — you must use `list.sort()` (its own method).

```cpp
list<int> lst = {3, 1, 2};
sort(lst.begin(), lst.end());  // COMPILE ERROR: list has no random-access iterators
lst.sort();                    // correct: list's own sort
```

**Mistake 2: Forgetting to erase after `remove_if`**
`std::remove_if` does NOT remove elements from the container. It moves matching elements to the end and returns an iterator to the new logical end. Without the subsequent `erase`, the vector still has the same size.

```cpp
vector<int> v = {1, 2, 3, 4, 5};
remove_if(v.begin(), v.end(), [](int x){ return x > 3; });
// v.size() is STILL 5! Elements not erased.
cout << v.size();  // 5 — BUG if you expected 3

// Correct: erase-remove idiom
v.erase(remove_if(v.begin(), v.end(), [](int x){ return x > 3; }), v.end());
cout << v.size();  // 3 — correct
```

**Mistake 3: Using `binary_search` on an unsorted range**
`binary_search`, `lower_bound`, and `upper_bound` require a sorted range. Calling them on unsorted data produces undefined behavior (garbage results, no crash).

```cpp
vector<int> v = {5, 2, 8, 1, 9};   // unsorted!
binary_search(v.begin(), v.end(), 8);  // UNDEFINED BEHAVIOR — must sort first

sort(v.begin(), v.end());            // sort first
binary_search(v.begin(), v.end(), 8); // now correct
```

## Try It

1. Given a `vector<string>` of names, use `transform` to lowercase all of them, `sort` to alphabetize, then `unique`+`erase` to remove duplicates. Print the final deduplicated list.

2. Use `accumulate` with a lambda to find the longest string in a `vector<string>`. The accumulator should keep track of the longest string seen so far.

3. Write a function `vector<int> top_k(vector<int> v, int k)` that returns the k largest elements using `partial_sort`. Test it with k=3 from a 10-element vector.

## Summary

STL algorithms operate on `[first, last)` ranges defined by iterators, making them container-agnostic. `sort` handles sorting with optional custom comparators. `find`/`find_if` search linearly; `binary_search` searches sorted ranges in O(log n). `transform` applies a function to every element. `accumulate` reduces a range to a single value. The erase-remove idiom (`remove_if` + `erase`) is the correct way to filter elements from a vector. Lambdas and these algorithms together form a powerful, declarative style of data manipulation that replaces most hand-written loops.
