# Heaps and Priority Queues

## What You'll Learn
- The heap property (min-heap vs max-heap) and why heaps live in arrays
- Parent/child index arithmetic: `parent = (i-1)//2`, `left = 2i+1`, `right = 2i+2`
- Sift-up (insert) and sift-down (extract) in O(log n)
- Why building a heap from an array is O(n), not O(n log n)
- Priority queues in Python (`heapq`) and C++ (`std::priority_queue`)
- Classic heap problems: kth largest, merge k sorted lists, median finder

## Explanation

A heap is a complete binary tree that satisfies the heap property: in a max-heap, every parent is greater than or equal to its children (so the root holds the maximum). In a min-heap, every parent is smaller or equal (root holds the minimum). The brilliant insight is that a complete binary tree maps perfectly to an array — no pointers needed. If a node lives at index `i`, its left child is at `2i+1`, its right child at `2i+2`, and its parent at `(i-1)//2`. The structure is implicit in the arithmetic.

The two core operations are sift-up and sift-down. When you insert a value, you append it to the end of the array and then sift it up: compare with the parent, swap if it violates the heap property, and repeat until it finds its correct level. When you extract the root (maximum in a max-heap), you swap it with the last element, remove that last element, and then sift the new root down: find the largest child, swap if the child is larger, and continue down. Both operations are O(log n) because the tree height is O(log n). A heap is the sweet spot data structure for priority queues — O(log n) for both insert and extract, unlike sorted arrays (O(n) insert, O(1) extract) or unsorted arrays (O(1) insert, O(n) extract).

Building a heap from an existing array (heapify) takes O(n) time — counterintuitively better than inserting each element one by one at O(n log n). The key insight: start from the last non-leaf node and sift each element down. Leaves (the bottom half of the tree) require no work. The few nodes near the top can travel far, but there are exponentially fewer of them. The total work sums to O(n) via a geometric series argument. This O(n) heapify is what makes heap sort practical.

## Key Concepts

```python
# Array represents a complete binary tree — no pointers needed!
# Index:   0   1   2   3   4   5   6
# Array: [90, 80, 70, 40, 50, 60, 30]
#
#              90          ← index 0
#            /    \
#          80      70      ← indices 1, 2
#         /  \    /  \
#       40   50  60   30   ← indices 3, 4, 5, 6

# Python's heapq is always a MIN-heap
import heapq
h = []
heapq.heappush(h, 5)   # O(log n)
heapq.heappush(h, 1)
heapq.heappush(h, 3)
print(heapq.heappop(h))  # 1 — minimum

# Max-heap: negate values
heapq.heappush(h, -10)
print(-heapq.heappop(h))  # 10

# O(n) heapify — faster than n pushes
data = [3, 1, 4, 1, 5, 9, 2, 6]
heapq.heapify(data)   # transforms list in-place, O(n)

# nlargest / nsmallest — efficient for small k
heapq.nlargest(3, data)   # [9, 6, 5]
heapq.nsmallest(3, data)  # [1, 1, 2]
```

```cpp
// C++ priority_queue — MAX-heap by default
#include <queue>
priority_queue<int> max_pq;
max_pq.push(5);
max_pq.push(1);
max_pq.push(9);
cout << max_pq.top();   // 9
max_pq.pop();

// MIN-heap: use greater<int> comparator
priority_queue<int, vector<int>, greater<int>> min_pq;
min_pq.push(5);
min_pq.push(1);
cout << min_pq.top();   // 1
```

```
Heap complexity:
                    Average     Worst case
Insert:             O(log n)    O(log n)
Extract min/max:    O(log n)    O(log n)
Peek min/max:       O(1)        O(1)
Heapify (build):    O(n)        O(n)       ← not O(n log n)!
Heap sort:          O(n log n)  O(n log n) ← O(1) extra space

Why heaps beat other structures for priority queues:
  Sorted array:   insert O(n), extract O(1)
  Unsorted array: insert O(1), extract O(n)
  Heap:           insert O(log n), extract O(log n)  ← balanced!
```

## Common Mistakes

**Mistake 1: Assuming heapq gives a max-heap**
Python's `heapq` is always a min-heap. To simulate a max-heap, negate all values when pushing and negate again when popping. For complex objects, use a wrapper or push `(-priority, item)` tuples.

```python
# WRONG — heapq gives you the minimum, not maximum
import heapq
h = [5, 1, 9]
heapq.heapify(h)
print(heapq.heappop(h))  # Prints 1 (minimum), not 9!

# CORRECT for max behaviour
h = [-5, -1, -9]
heapq.heapify(h)
print(-heapq.heappop(h))  # Prints 9 (maximum)
```

**Mistake 2: Using `operator[]` on `std::priority_queue` in C++**
`std::priority_queue` does not support random access. You can only `top()`, `push()`, and `pop()`. If you need to iterate or update elements, use a `std::vector` with `make_heap`/`push_heap`/`pop_heap`, or just rebuild the heap.

**Mistake 3: Confusing heapify O(n) with n insertions O(n log n)**
Building a heap by calling `push` n times takes O(n log n). Building with `heapify` takes O(n). For large inputs this matters — always use `heapify` when converting an existing array to a heap.

## Try It

1. Implement a `MedianFinder` class that supports `add_num(n)` and `find_median()` in O(1). Maintain two heaps: a max-heap for the lower half and a min-heap for the upper half. Keep them balanced so `find_median()` can read the tops in O(1).

2. Given a list of meeting intervals `(start, end)`, find the minimum number of conference rooms needed to schedule all meetings without conflicts. Use a min-heap of end times.

3. Implement heap sort in-place: build a max-heap from the input array, then repeatedly swap the root with the last element and sift down on the shrinking heap portion. Verify it sorts in O(n log n) with O(1) extra space.

## Summary

A heap is a complete binary tree stored as a flat array, using index arithmetic to navigate parent-child relationships without pointers. The heap property (every parent dominates its children) ensures the extremum is always at index 0, giving O(1) peek. Insert appends and sifts up in O(log n); extract swaps the root to the end, removes it, and sifts the new root down in O(log n). Heapify builds a valid heap from an arbitrary array in O(n) by sifting down from the last non-leaf. Python's `heapq` module provides a min-heap on plain lists; C++'s `std::priority_queue` is a max-heap by default (use `greater<T>` for min). Heaps are the go-to structure for priority queues, heap sort, kth-largest queries, and merging k sorted streams.
