"""
Lesson 09: Searching Algorithms
Module 10 — Data Structures and Algorithms

SEARCHING — finding a target value in a collection.

ALGORITHM OVERVIEW:
  Linear search    — O(n)          — works on any array (unsorted OK)
  Binary search    — O(log n)      — requires SORTED array
  Jump search      — O(√n)         — sorted array, better than linear
  Exponential search — O(log n)    — sorted array, great for unbounded/infinite
  Interpolation search — O(log log n) avg — sorted, uniformly distributed
  Ternary search   — O(log n)      — finds max/min of unimodal function

MENTAL MODEL:
  Linear  = looking through every page of a book.
  Binary  = dictionary lookup — open to the middle, decide which half.
  Jump    = skip 10 pages at a time, then linear search the right block.
  Exponential = start at page 1, double (1→2→4→8→16...) until past target,
                then binary search the last block.

WHEN TO USE WHAT:
  - Unsorted, small: linear search
  - Sorted array: binary search (always)
  - Unbounded sorted sequence: exponential search
  - Need to find condition boundary: binary search on answer
"""

from __future__ import annotations
from typing import TypeVar, Optional
import bisect   # Python's built-in binary search

T = TypeVar('T')


# =============================================================================
# LINEAR SEARCH — O(n)
# =============================================================================

def linear_search(arr: list[int], target: int) -> int:
    """
    Scan every element. O(n) worst case.
    Works on UNSORTED arrays. Simple but slow for large data.

    Returns the index of target, or -1 if not found.
    """
    for i, val in enumerate(arr):
        if val == target:
            return i
    return -1


def linear_search_all(arr: list[int], target: int) -> list[int]:
    """Return ALL indices where target appears (linear search variant)."""
    return [i for i, val in enumerate(arr) if val == target]


# =============================================================================
# BINARY SEARCH — O(log n), requires sorted array
# =============================================================================

def binary_search(arr: list[int], target: int) -> int:
    """
    Binary search: compare target to the MIDDLE element.
    If target < middle: search the left half.
    If target > middle: search the right half.
    If equal: found.

    Each comparison eliminates HALF the remaining candidates.
    30 comparisons can handle 2^30 ≈ 1 billion elements.

    CRITICAL: the array must be sorted.
    Returns index of target, or -1 if not found.
    """
    lo, hi = 0, len(arr) - 1

    while lo <= hi:
        mid = lo + (hi - lo) // 2   # avoids integer overflow (vs (lo+hi)//2)
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1   # target is in the RIGHT half
        else:
            hi = mid - 1   # target is in the LEFT half

    return -1   # not found


def binary_search_recursive(arr: list[int], target: int,
                             lo: int = 0, hi: int = -1) -> int:
    """Recursive implementation — same O(log n) complexity."""
    if hi == -1:
        hi = len(arr) - 1
    if lo > hi:
        return -1

    mid = lo + (hi - lo) // 2
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, hi)
    else:
        return binary_search_recursive(arr, target, lo, mid - 1)


def binary_search_leftmost(arr: list[int], target: int) -> int:
    """
    Find the LEFTMOST (first) occurrence of target.
    Useful when the array has duplicates.

    Modified: even when we find target, keep narrowing the right bound
    to push the result further left.
    """
    lo, hi = 0, len(arr) - 1
    result = -1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if arr[mid] == target:
            result = mid
            hi = mid - 1   # keep looking LEFT
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return result


def binary_search_rightmost(arr: list[int], target: int) -> int:
    """Find the RIGHTMOST (last) occurrence of target."""
    lo, hi = 0, len(arr) - 1
    result = -1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if arr[mid] == target:
            result = mid
            lo = mid + 1   # keep looking RIGHT
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return result


def count_occurrences(arr: list[int], target: int) -> int:
    """Count occurrences of target in a sorted array. O(log n)."""
    left  = binary_search_leftmost(arr, target)
    if left == -1:
        return 0
    right = binary_search_rightmost(arr, target)
    return right - left + 1


# =============================================================================
# BINARY SEARCH ON THE ANSWER — a powerful generalization
# =============================================================================

def sqrt_integer(n: int) -> int:
    """
    Integer square root using binary search on the answer.
    Find the largest k such that k*k <= n.

    This pattern — 'binary search on the answer' — applies whenever:
      1. You can check if a value is "feasible" (a predicate)
      2. The predicate is monotonic (once True, always True)
      3. You want the boundary between True and False
    """
    if n < 0:
        raise ValueError("sqrt of negative")
    if n == 0:
        return 0

    lo, hi = 1, n
    result = 0
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if mid * mid <= n:
            result = mid   # mid is a candidate — try going larger
            lo = mid + 1
        else:
            hi = mid - 1
    return result


def min_capacity_for_days(weights: list[int], days: int) -> int:
    """
    'Ship packages within D days' — a classic binary-search-on-answer problem.

    A conveyor belt has packages with given weights. We need to ship all
    packages in order within 'days' days. Find the minimum ship capacity.

    Observation: if capacity C works, any capacity > C also works.
    So we binary search for the minimum C that satisfies the constraint.
    """
    def can_ship(capacity: int) -> bool:
        """Can we ship all packages in 'days' days with this capacity?"""
        current_load = 0
        days_used = 1
        for w in weights:
            if w > capacity:
                return False   # single package exceeds capacity
            if current_load + w > capacity:
                days_used += 1   # start a new day
                current_load = 0
            current_load += w
        return days_used <= days

    lo = max(weights)   # minimum capacity must handle the heaviest package
    hi = sum(weights)   # maximum: ship everything in one day
    result = hi

    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if can_ship(mid):
            result = mid
            hi = mid - 1   # try smaller
        else:
            lo = mid + 1   # need more capacity
    return result


# =============================================================================
# JUMP SEARCH — O(√n), sorted array
# =============================================================================

def jump_search(arr: list[int], target: int) -> int:
    """
    Jump search: jump ahead √n steps at a time to find the block containing
    the target, then do linear search within that block.

    Better than linear (O(n)) but worse than binary (O(log n)).
    Useful when backward jumping is expensive (e.g., on tape or disk).
    """
    import math
    n = len(arr)
    step = int(math.sqrt(n))
    prev = 0

    # Jump forward until we overshoot or find the block
    while prev < n and arr[min(step, n) - 1] < target:
        prev = step
        step += int(math.sqrt(n))
        if prev >= n:
            return -1

    # Linear search within the block [prev, min(step, n))
    for i in range(prev, min(step, n)):
        if arr[i] == target:
            return i
        if arr[i] > target:
            return -1

    return -1


# =============================================================================
# EXPONENTIAL SEARCH — O(log n), sorted array
# =============================================================================

def exponential_search(arr: list[int], target: int) -> int:
    """
    Exponential search: start at index 1 and double until we overshoot,
    then binary search within the found range.

    WHY USEFUL? For unbounded/infinite sorted sequences — you don't know
    the size. Doubling quickly finds an upper bound, then binary search narrows.

    Also good when target is near the beginning.
    """
    n = len(arr)
    if n == 0:
        return -1
    if arr[0] == target:
        return 0

    # Double index until arr[i] >= target or we reach the end
    i = 1
    while i < n and arr[i] < target:
        i *= 2

    # Binary search in arr[i//2 .. min(i, n-1)]
    lo = i // 2
    hi = min(i, n - 1)

    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1

    return -1


# =============================================================================
# PYTHON bisect MODULE — production binary search
# =============================================================================

def demo_bisect() -> None:
    """
    Python's bisect module is the idiomatic way to binary search sorted lists.
    It's implemented in C and is significantly faster than a Python loop.
    """
    print("=== Python bisect module ===\n")

    arr = [1, 3, 3, 5, 7, 7, 7, 9, 11]

    # bisect_left: first position where target can be inserted (leftmost)
    # bisect_right: last position where target can be inserted (rightmost)
    for target in [0, 3, 7, 10, 12]:
        left  = bisect.bisect_left(arr, target)
        right = bisect.bisect_right(arr, target)
        found = left < len(arr) and arr[left] == target
        print(f"  target={target:2d}: left={left}, right={right}, "
              f"found={found}, count={right-left}")

    # insort: insert into sorted list in O(n) (O(log n) search + O(n) shift)
    arr2 = [1, 3, 5, 7, 9]
    bisect.insort(arr2, 4)
    bisect.insort(arr2, 6)
    print(f"\n  After insort(4) and insort(6): {arr2}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=== Searching Algorithms ===\n")

    arr = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
    print(f"Array: {arr}\n")

    tests = [10, 7, 20, 1, 14]
    for target in tests:
        lin  = linear_search(arr, target)
        bin_ = binary_search(arr, target)
        exp  = exponential_search(arr, target)
        jump = jump_search(arr, target)
        print(f"target={target:2d}: linear={lin:2d}, binary={bin_:2d}, "
              f"exponential={exp:2d}, jump={jump:2d}")

    print()
    print("=== Leftmost/Rightmost Occurrence ===\n")
    dups = [1, 2, 2, 2, 3, 4, 4, 5]
    print(f"Array: {dups}")
    print(f"Count of 2:       {count_occurrences(dups, 2)}")
    print(f"Leftmost 2 at:    {binary_search_leftmost(dups, 2)}")
    print(f"Rightmost 2 at:   {binary_search_rightmost(dups, 2)}")
    print(f"Count of 4:       {count_occurrences(dups, 4)}")

    print()
    print("=== Binary Search on the Answer ===\n")
    for n, expected in [(0,0),(1,1),(4,2),(8,2),(9,3),(15,3),(16,4),(25,5)]:
        result = sqrt_integer(n)
        print(f"  sqrt_int({n:2d}) = {result}  (expected {expected})")

    print()
    weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    cap = min_capacity_for_days(weights, days=5)
    print(f"Min ship capacity for {weights} in 5 days: {cap}")

    print()
    demo_bisect()


# =============================================================================
# Exercise:
# 1. Implement search_rotated(arr, target): binary search in a sorted array
#    that has been rotated at an unknown pivot (e.g., [4,5,6,7,0,1,2]).
#    Determine which half is still sorted, then decide which half to recurse on.
#
# 2. Implement find_peak_element(arr): find any index i such that
#    arr[i] >= arr[i-1] and arr[i] >= arr[i+1]. Use binary search O(log n).
#    Hint: if arr[mid] < arr[mid+1], the peak must be to the right.
#
# 3. Given a matrix where each row and each column is sorted in ascending order,
#    implement search_matrix(matrix, target) in O(m + n) using the property
#    that you can start at the top-right corner and eliminate a row or column
#    with each comparison.
# =============================================================================
