# Sorting Algorithms

## What You'll Learn
- Why O(n log n) is the theoretical lower bound for comparison-based sorting
- Bubble, selection, and insertion sort: O(n²) and when each is useful
- Merge sort: O(n log n) guaranteed, stable, O(n) extra space
- Quick sort: O(n log n) average, O(n²) worst, in-place, fastest in practice
- Heap sort: O(n log n) guaranteed, in-place, poor cache performance
- Counting sort and radix sort: non-comparison sorts that beat O(n log n)
- Python's Timsort and C++'s IntroSort

## Explanation

Sorting is the most studied problem in algorithms. Its theoretical lower bound — Ω(n log n) for comparison-based sorting — is proven by a decision tree argument: any sorting algorithm that only compares elements must make at least log₂(n!) ≈ n log n comparisons to distinguish all n! possible orderings. This is why merge sort, quicksort, and heapsort are all "optimal" in the same class. The differences between them are constant factors, cache behaviour, stability, and worst-case guarantees.

Merge sort is the dependable workhorse: always O(n log n), stable (equal elements preserve their relative order), and straightforward to implement. Its weakness is O(n) extra space for the merge buffer. Quicksort is often faster in practice due to excellent cache locality — it accesses memory sequentially during partitioning. But its O(n²) worst case (triggered by bad pivot choices on sorted input) makes it dangerous without randomization. Modern implementations like C++'s `std::sort` use IntroSort: quicksort normally, but switching to heapsort when recursion depth exceeds 2 log n, guaranteeing O(n log n) worst case. Python's `sorted()` uses Timsort, a merge sort variant that exploits natural runs in nearly-sorted data for O(n) best case.

Non-comparison sorts exploit the structure of integer data to break the O(n log n) barrier. Counting sort tallies occurrences and reconstructs the sorted array in O(n + k) where k is the value range — useless if k is huge. Radix sort extends this by sorting one digit at a time (least significant to most), running counting sort d times for d-digit numbers, giving O(d × n) total. These are used in practice for sorting fixed-width integers (IP addresses, pixel values, database indices) where k and d are known and small.

## Key Concepts

```
Comparison-based sorts:
              Time (best)   Time (avg)    Time (worst)  Space   Stable?
Bubble sort   O(n)          O(n²)         O(n²)         O(1)    Yes
Selection     O(n²)         O(n²)         O(n²)         O(1)    No
Insertion     O(n)          O(n²)         O(n²)         O(1)    Yes
Merge sort    O(n log n)    O(n log n)    O(n log n)    O(n)    Yes
Quick sort    O(n log n)    O(n log n)    O(n²)         O(log n) No
Heap sort     O(n log n)    O(n log n)    O(n log n)    O(1)    No

Non-comparison sorts:
              Time            Space   Stable?   Constraint
Counting      O(n + k)        O(k)    Yes       integers in [0, k]
Radix sort    O(d × n)        O(n)    Yes       fixed-width integers
```

```python
# Merge sort — the reliable O(n log n) sort
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left  = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def merge(left, right):
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:   # <= for stability
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    return result + left[i:] + right[j:]

# Quick sort — fast in practice, O(n²) worst case
def quick_sort(arr):
    if len(arr) <= 1: return arr
    pivot = arr[len(arr) // 2]
    left   = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right  = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)
```

```cpp
// C++ STL — always prefer these in production code
#include <algorithm>
vector<int> v = {5, 2, 8, 1, 9};
sort(v.begin(), v.end());              // IntroSort, O(n log n), not stable
stable_sort(v.begin(), v.end());       // merge sort, O(n log n), stable

// Custom comparator
sort(v.begin(), v.end(), greater<int>());         // descending
sort(v.begin(), v.end(), [](int a, int b){        // custom lambda
    return abs(a) < abs(b);                        // sort by absolute value
});

// Partial sort — O(n log k), only first k elements
partial_sort(v.begin(), v.begin()+3, v.end());    // 3 smallest at front
```

## Common Mistakes

**Mistake 1: Forgetting that `sort()` in C++ is not stable**
`std::sort` may reorder equal elements. If relative order of equal elements matters (e.g., sorting students by grade while preserving name order), use `std::stable_sort`. In Python, `sorted()` and `list.sort()` are always stable (Timsort guarantees this).

**Mistake 2: Quicksort worst case on sorted or nearly-sorted input**
The classic quicksort always picking the last element as pivot degenerates to O(n²) on already-sorted input because every partition is maximally unbalanced. Fix this with randomized pivot selection or use a library sort (which already handles this).

```python
# DANGEROUS for sorted input without randomization
def naive_quick_sort(arr, lo, hi):
    if lo < hi:
        pivot = arr[hi]   # always last — O(n²) on sorted input!
        ...

# SAFE: randomize pivot
import random
rand = random.randint(lo, hi)
arr[rand], arr[hi] = arr[hi], arr[rand]  # swap random element to end
```

**Mistake 3: Using merge sort on linked lists and quicksort on arrays — or vice versa**
Quicksort's random access during partitioning is O(n) on a linked list. Merge sort only needs sequential access, making it O(n log n) on linked lists too. For arrays, quicksort's cache-friendly sequential scans outperform merge sort's auxiliary array allocation.

## Try It

1. Implement three-way quicksort (Dutch National Flag): partition into `< pivot`, `== pivot`, `> pivot`. Test it on an array with many duplicate values. Compare performance to standard quicksort on `[1, 1, 1, 1, 1, 1, 1]`.

2. Implement bottom-up (iterative) merge sort: merge subarrays of size 1, then 2, then 4, etc. This avoids recursion stack overflow and has the same O(n log n) complexity but avoids O(log n) call stack overhead.

3. Sort a list of 1 million random integers using both `sorted()` and your hand-written merge sort. Measure the time difference. Why is the built-in so much faster despite the same asymptotic complexity?

## Summary

Comparison-based sorting has a provable lower bound of Ω(n log n). Bubble and selection sort are O(n²) and mainly educational; insertion sort is O(n²) worst but O(n) best and excellent for small or nearly-sorted arrays. Merge sort guarantees O(n log n) and stability at the cost of O(n) extra space. Quicksort is O(n log n) average with excellent cache performance but requires randomized pivots to avoid O(n²) worst case. Heapsort guarantees O(n log n) and O(1) space but has poor cache locality. Production libraries (C++ IntroSort, Python Timsort) combine multiple approaches to get the best of each. Non-comparison sorts like counting sort and radix sort achieve O(n) time for integers by exploiting value structure rather than comparisons.
