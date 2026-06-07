"""
Lesson 08: Sorting Algorithms
Module 10 — Data Structures and Algorithms

WHY STUDY SORTING?
  Sorting is the most thoroughly studied problem in computer science.
  Understanding it teaches:
    - How to analyze and prove algorithm correctness
    - The gap between O(n²) naive and O(n log n) optimal comparison-based sorts
    - Why the theoretical lower bound for comparison sorting is Ω(n log n)
    - When non-comparison sorts (radix, counting) can beat that bound

ALGORITHM OVERVIEW:
  Bubble sort    — O(n²) average/worst, O(n) best — educational only
  Selection sort — O(n²) always — minimal swaps (useful for flash memory)
  Insertion sort — O(n²) worst, O(n) best — excellent for small/nearly sorted
  Merge sort     — O(n log n) always — stable, good for linked lists
  Quick sort     — O(n log n) average, O(n²) worst — fast in practice, in-place
  Heap sort      — O(n log n) always — in-place, but poor cache performance
  Counting sort  — O(n + k) — non-comparison, only works on integers in range [0,k]
  Radix sort     — O(d × n) — non-comparison, works on integers/strings

MENTAL MODEL:
  Bubble sort = bubble sort  — heaviest bubbles sink to the bottom each pass.
  Selection sort = find the smallest card, place it first, repeat.
  Insertion sort = sorting a hand of playing cards — pick up each card and
                   insert it into the right spot in your already-sorted hand.
  Merge sort = split the deck in half, sort each half, then merge.
  Quick sort = pick a pivot, partition smaller to left / larger to right,
               recurse on each side.

The Python built-in sorted() and list.sort() use Timsort — a hybrid of
merge sort and insertion sort, O(n log n) worst, O(n) best on nearly-sorted data.
"""

from __future__ import annotations
import random
import time
from typing import Callable


# =============================================================================
# O(n²) SORTS — slow but instructive
# =============================================================================

def bubble_sort(arr: list[int]) -> list[int]:
    """
    Bubble sort: in each pass, the largest unsorted element 'bubbles' to its
    correct position at the end. After k passes, the last k elements are sorted.

    Optimization: if a pass makes NO swaps, the array is sorted — stop early.
    This gives O(n) best case on already-sorted input.

    Time: O(n²) worst/average, O(n) best
    Space: O(1) in-place
    Stable: YES (equal elements don't swap)
    """
    arr = arr[:]
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):   # last i elements already sorted
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break   # early exit — array is sorted
    return arr


def selection_sort(arr: list[int]) -> list[int]:
    """
    Selection sort: find the minimum element in the unsorted portion,
    swap it to the front. After k iterations, the first k elements are sorted.

    Notable property: MINIMUM NUMBER OF SWAPS — O(n) swaps total.
    Useful for flash memory where writes are expensive.

    Time: O(n²) always (always scans the full unsorted portion)
    Space: O(1) in-place
    Stable: NO (swap can move equal elements out of order)
    """
    arr = arr[:]
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


def insertion_sort(arr: list[int]) -> list[int]:
    """
    Insertion sort: maintain a sorted prefix. For each new element,
    shift larger elements right and insert in the correct position.

    This is how you sort a hand of playing cards naturally.
    Excellent for: small arrays, nearly-sorted arrays (O(n) if already sorted).
    Python's built-in Timsort calls insertion sort for subarrays of size <= 64.

    Time: O(n²) worst, O(n) best (already sorted)
    Space: O(1) in-place
    Stable: YES
    """
    arr = arr[:]
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]   # shift right
            j -= 1
        arr[j + 1] = key          # insert
    return arr


# =============================================================================
# O(n log n) SORTS — efficient
# =============================================================================

def merge_sort(arr: list[int]) -> list[int]:
    """
    Merge sort: divide in half, sort each half recursively, then merge.
    The merge step is the key: merging two sorted arrays takes O(n).

    Recurrence: T(n) = 2T(n/2) + O(n) → O(n log n)

    Advantages: O(n log n) GUARANTEED (unlike quicksort), STABLE.
    Disadvantages: O(n) extra space for the auxiliary array.
    Best for linked lists (no random access needed) and external sorting.

    Time: O(n log n) always
    Space: O(n) auxiliary
    Stable: YES
    """
    if len(arr) <= 1:
        return arr[:]

    mid = len(arr) // 2
    left  = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left: list[int], right: list[int]) -> list[int]:
    """Merge two sorted arrays into one sorted array. O(n)."""
    result: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:   # <= preserves stability
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quick_sort(arr: list[int]) -> list[int]:
    """
    Quick sort: pick a pivot, partition elements around it
    (< pivot on left, > pivot on right), recurse on each side.

    Average case: O(n log n) — pivot splits the array roughly in half.
    Worst case: O(n²) — pivot always picks the smallest/largest (sorted input).
    Solution: randomized pivot selection makes worst case extremely unlikely.

    In practice, quicksort is often the fastest in-place sort due to
    excellent cache performance and low constant factors.

    Time: O(n log n) average, O(n²) worst
    Space: O(log n) call stack average
    Stable: NO (standard partition is not stable)
    """
    arr = arr[:]
    _quick_sort(arr, 0, len(arr) - 1)
    return arr


def _quick_sort(arr: list[int], lo: int, hi: int) -> None:
    if lo < hi:
        pivot_idx = _partition(arr, lo, hi)
        _quick_sort(arr, lo, pivot_idx - 1)
        _quick_sort(arr, pivot_idx + 1, hi)


def _partition(arr: list[int], lo: int, hi: int) -> int:
    """
    Lomuto partition: use last element as pivot.
    Move all elements < pivot to the left, then place pivot.
    Returns the final index of the pivot.
    """
    # Randomize pivot to avoid worst-case on sorted input
    rand_idx = random.randint(lo, hi)
    arr[rand_idx], arr[hi] = arr[hi], arr[rand_idx]

    pivot = arr[hi]
    i = lo - 1   # boundary between "less than pivot" and "greater"

    for j in range(lo, hi):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    arr[i + 1], arr[hi] = arr[hi], arr[i + 1]
    return i + 1


def heap_sort(arr: list[int]) -> list[int]:
    """
    Heap sort: build a max-heap, then extract max n times.
    Each extract: swap root to end, sift down on shrinking heap.

    Time: O(n log n) always
    Space: O(1) in-place
    Stable: NO
    Note: poor cache performance makes it slower than quicksort in practice.
    """
    arr = arr[:]
    n = len(arr)

    def sift_down(i: int, size: int) -> None:
        while True:
            largest = i
            l, r = 2*i+1, 2*i+2
            if l < size and arr[l] > arr[largest]: largest = l
            if r < size and arr[r] > arr[largest]: largest = r
            if largest == i: break
            arr[i], arr[largest] = arr[largest], arr[i]
            i = largest

    # Build max-heap
    for i in range((n - 2) // 2, -1, -1):
        sift_down(i, n)

    # Extract max to end repeatedly
    for end in range(n - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]
        sift_down(0, end)

    return arr


# =============================================================================
# NON-COMPARISON SORTS — can beat O(n log n) for specific inputs
# =============================================================================

def counting_sort(arr: list[int], max_val: int | None = None) -> list[int]:
    """
    Counting sort: for integers in range [0, max_val].
    Count occurrences, then reconstruct the sorted array.

    WHY O(n + k)? We scan the array once (O(n)) and scan the count array
    once (O(k)). No comparisons needed — we exploit the structure of integers.

    Time: O(n + k) where k = max_val
    Space: O(n + k)
    Stable: YES (with the prefix-sum variant)
    Limitation: only works on non-negative integers, inefficient if k >> n
    """
    if not arr:
        return []
    k = max_val if max_val is not None else max(arr)
    count = [0] * (k + 1)
    for x in arr:
        count[x] += 1

    result: list[int] = []
    for val, cnt in enumerate(count):
        result.extend([val] * cnt)
    return result


def radix_sort(arr: list[int]) -> list[int]:
    """
    Radix sort: sort by each digit (least significant to most significant).
    Uses counting sort as a stable subroutine for each digit.

    WHY IT WORKS: Sorting by the least significant digit first, then next, etc.
    Stability is crucial — equal digits preserve the order from the previous pass.

    Time: O(d × n) where d = number of digits
    Space: O(n + base)
    Stable: YES
    Limitation: only works on integers (or things reducible to integers)
    """
    if not arr:
        return []

    arr = arr[:]
    max_val = max(arr)
    exp = 1   # 1 → tens → hundreds → ...

    while max_val // exp > 0:
        arr = _counting_sort_by_digit(arr, exp)
        exp *= 10

    return arr


def _counting_sort_by_digit(arr: list[int], exp: int) -> list[int]:
    """Stable counting sort by a single digit (given place value exp)."""
    n = len(arr)
    output = [0] * n
    count = [0] * 10   # digits 0-9

    for x in arr:
        digit = (x // exp) % 10
        count[digit] += 1

    # Prefix sums: count[i] = number of elements with digit <= i
    for i in range(1, 10):
        count[i] += count[i - 1]

    # Build output right-to-left (preserves stability)
    for i in range(n - 1, -1, -1):
        digit = (arr[i] // exp) % 10
        output[count[digit] - 1] = arr[i]
        count[digit] -= 1

    return output


# =============================================================================
# BENCHMARKING
# =============================================================================

def benchmark(name: str, sort_fn: Callable, data: list[int]) -> None:
    arr = data[:]
    start = time.perf_counter()
    sort_fn(arr)
    elapsed = time.perf_counter() - start
    print(f"  {name:20s}: {elapsed*1000:.2f} ms")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=== Sorting Algorithm Demos ===\n")

    sample = [64, 34, 25, 12, 22, 11, 90, 3, 50, 7]
    print(f"Input: {sample}\n")

    sorts = [
        ("Bubble Sort",    bubble_sort),
        ("Selection Sort", selection_sort),
        ("Insertion Sort", insertion_sort),
        ("Merge Sort",     merge_sort),
        ("Quick Sort",     quick_sort),
        ("Heap Sort",      heap_sort),
    ]

    for name, fn in sorts:
        result = fn(sample)
        print(f"{name:20s}: {result}")

    # Counting sort (requires non-negative integers)
    result = counting_sort(sample)
    print(f"{'Counting Sort':20s}: {result}")

    # Radix sort
    result = radix_sort(sample)
    print(f"{'Radix Sort':20s}: {result}")

    print()
    print("=== Benchmark (n=5000 random integers) ===\n")
    random.seed(42)
    big = [random.randint(0, 10000) for _ in range(5000)]

    benchmark("Bubble Sort",    lambda a: bubble_sort(a),    big)
    benchmark("Insertion Sort", lambda a: insertion_sort(a), big)
    benchmark("Merge Sort",     lambda a: merge_sort(a),     big)
    benchmark("Quick Sort",     lambda a: quick_sort(a),     big)
    benchmark("Heap Sort",      lambda a: heap_sort(a),      big)
    benchmark("Python sorted()", lambda a: sorted(a),        big)

    print()
    print("=== Edge Cases ===\n")
    print(f"Empty:          {merge_sort([])}")
    print(f"Single:         {merge_sort([42])}")
    print(f"Already sorted: {insertion_sort([1,2,3,4,5])}")
    print(f"Reverse sorted: {merge_sort([5,4,3,2,1])}")
    print(f"All same:       {quick_sort([3,3,3,3,3])}")


# =============================================================================
# Exercise:
# 1. Implement a stable version of quicksort using the three-way partition
#    (Dutch National Flag problem) — partition into three groups:
#    < pivot, == pivot, > pivot. This makes quicksort O(n) on arrays with
#    many duplicate elements.
#
# 2. Implement binary insertion sort: use binary search to find the insertion
#    position (O(log n) comparisons per element) but still O(n²) shifts.
#    How does this compare to regular insertion sort in practice?
#
# 3. Given a list of strings, sort them so that anagrams are grouped together.
#    e.g., ["eat","tea","tan","ate","nat","bat"] → groups of anagrams.
#    What sort should you use for the grouping key?
# =============================================================================
