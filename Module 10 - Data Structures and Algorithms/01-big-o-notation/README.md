# Big-O Notation

## What You'll Learn
- What Big-O notation measures and why it matters
- The common complexity classes: O(1), O(log n), O(n), O(n log n), O(n²), O(2ⁿ)
- How to analyze the time complexity of code you write
- Space complexity — measuring memory usage
- Why constant factors don't matter in Big-O but matter in practice

## Explanation

Big-O notation describes how the *runtime* or *memory usage* of an algorithm scales as the input size grows. It answers the question: "If I double the input size, does the runtime double? Quadruple? Stay the same?" This matters enormously in practice — an algorithm that processes 1,000 items in 1 second might take 1 billion seconds for 1,000,000 items if it's O(n²), or just 2 seconds if it's O(n).

Big-O is about the *dominant term* and the *worst case*. If an algorithm takes `3n² + 7n + 100` operations, we say it's O(n²) — the `3` constant and the `7n` and `100` terms become negligible when n is large. Think of it this way: if you're comparing a car trip (O(n) time with distance) to a teleport (O(1)), the car's exact speed (40 mph vs 60 mph) matters less than the fundamental relationship between time and distance. At intercontinental scale, any constant-speed vehicle is slower than instantaneous teleport by an infinite margin.

Space complexity is the same idea applied to memory. A function that creates one extra variable is O(1) space regardless of input size. A function that creates a new array the same size as the input is O(n) space. Both time and space matter when choosing algorithms — sometimes you trade one for the other (memoization trades space for time).

## Key Concepts

```
Complexity classes (best to worst for large inputs):

O(1)       — Constant time
             Array access: arr[5]
             Hash map lookup: map["key"]
             Stack push/pop

O(log n)   — Logarithmic time
             Binary search
             Balanced BST operations (insert, find)
             Heap operations

O(n)       — Linear time
             Array scan/search
             Printing all elements
             Single-pass algorithms

O(n log n) — "Linearithmic" time
             Merge sort, heap sort, quicksort (average)
             Optimal comparison-based sorting

O(n²)      — Quadratic time
             Bubble sort, insertion sort, selection sort
             Naive string matching
             Checking all pairs in a set

O(2ⁿ)      — Exponential time
             All subsets of a set
             Brute-force password cracking

O(n!)      — Factorial time
             All permutations of a sequence
             Naive traveling salesman
```

```
How to analyze code:

// O(1): single operation
int first = arr[0];

// O(n): one loop through all elements
for (int i = 0; i < n; i++) {
    process(arr[i]);
}

// O(n²): nested loops, each touching all elements
for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
        if (arr[i] == arr[j]) { /* ... */ }
    }
}

// O(log n): halving the search space each step
int lo = 0, hi = n - 1;
while (lo <= hi) {
    int mid = (lo + hi) / 2;
    if (arr[mid] == target) return mid;
    else if (arr[mid] < target) lo = mid + 1;
    else hi = mid - 1;
}

// O(n log n): sort then scan
sort(arr, arr + n);   // O(n log n)
for (int i = 0; i < n; i++) { /* O(n) */ }
// Total: O(n log n) + O(n) = O(n log n)
```

```
Common container operation complexities:

Container         | Access | Search | Insert | Delete
------------------+--------+--------+--------+-------
Array/vector      | O(1)   | O(n)   | O(n)   | O(n)
Sorted array      | O(1)   | O(log n)| O(n)  | O(n)
Linked list       | O(n)   | O(n)   | O(1)*  | O(1)*
Hash table        | O(1)†  | O(1)†  | O(1)†  | O(1)†
BST (balanced)    | O(log n)| O(log n)| O(log n)| O(log n)
Heap              | O(1)‡  | O(n)   | O(log n)| O(log n)

* O(1) insert/delete for linked list assumes you already have an iterator
† O(1) average case for hash table; O(n) worst case (all collisions)
‡ O(1) for accessing the min/max only
```

## Common Mistakes

**Mistake 1: Ignoring constant factors in practice**
Big-O ignores constants, but constants matter for real performance. An O(n log n) algorithm with a small constant can be faster than an O(n) algorithm with a huge constant for typical input sizes. Always benchmark before optimizing.

```
O(n) with constant 100:   100n      operations
O(n²) with constant 0.001: 0.001n²  operations

At n = 100:   O(n) = 10,000 ; O(n²) = 10 → O(n²) is FASTER
At n = 10000: O(n) = 1,000,000; O(n²) = 100,000,000 → O(n) wins
```

**Mistake 2: Counting the wrong loop variable**
When a loop halves (or doubles) its variable each iteration, it's O(log n), not O(n).

```python
# This looks like O(n) but is O(log n) — i doubles each iteration
i = 1
while i < n:
    print(i)
    i *= 2      # Not n iterations — only log₂(n) iterations
```

**Mistake 3: Assuming O(1) operations are "free"**
Hash table lookups are O(1) *average*, but each lookup involves computing a hash function (which isn't truly free) and potentially chasing pointers. Cache effects, branch mispredictions, and memory latency can make a "slower" algorithm faster in practice if it has better cache behavior.

## Try It

1. Write code that demonstrates O(1), O(n), O(n²), and O(log n) behavior. For each, measure the actual time for n = 1000, n = 10000, n = 100000. Do the ratios match the theoretical predictions?

2. Analyze the complexity of these operations:
   - Finding the maximum of an unsorted array
   - Finding the maximum of a sorted array
   - Checking if a vector contains duplicates (two approaches: O(n²) vs O(n))
   - Computing the nth Fibonacci number recursively vs iteratively

3. A function processes an n×n matrix. It has three nested loops, each going from 0 to n. What is the time complexity? What is it if the innermost loop goes from 0 to a fixed constant K?

## Summary

Big-O notation describes the growth rate of an algorithm's resource usage as input size increases. The dominant term matters; constants are ignored. O(1) is constant (ideal); O(log n) is excellent; O(n) is good; O(n log n) is acceptable for sorting; O(n²) is tolerable for small n but dangerous for large n; O(2ⁿ) and O(n!) are only acceptable for tiny inputs. Always analyze both time and space complexity. Big-O is about *scalability* — choose the right algorithm for your expected input size, but always measure before optimizing.
