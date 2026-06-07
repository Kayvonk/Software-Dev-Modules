"""
Lesson 06: Heaps and Priority Queues
Module 10 — Data Structures and Algorithms

HEAP — a complete binary tree stored as an array, with the heap property:
  Max-Heap: every parent >= its children  (root = maximum element)
  Min-Heap: every parent <= its children  (root = minimum element)

WHY AN ARRAY? A complete binary tree maps perfectly to an array:
  Parent of index i  →  (i - 1) // 2
  Left child of i   →  2 * i + 1
  Right child of i  →  2 * i + 2

  Index:  0   1   2   3   4   5   6
  Array: [90, 80, 70, 40, 50, 60, 30]

  This is the tree:
           90
          /  \
        80    70
       /  \  /  \
      40  50 60  30

  No pointers needed — the structure is implicit in the indices!

CORE OPERATIONS:
  insert:    add to end, sift UP   — O(log n)
  extract:   swap root with last, sift DOWN — O(log n)
  peek:      read index 0          — O(1)
  heapify:   build heap from array — O(n)  ← not O(n log n)!

WHY O(n) HEAPIFY?
  Most elements are near the bottom and barely move during sift-down.
  Mathematical analysis shows the total work sums to O(n), not O(n log n).

MENTAL MODEL: Think of a tournament bracket. The winner (max) always
  bubbles to the top. When the winner is removed, the runner-up fights
  its way up to fill the gap.
"""

from __future__ import annotations
import heapq
from typing import TypeVar, Generic, Optional
from dataclasses import dataclass, field

T = TypeVar('T')


# =============================================================================
# MAX-HEAP — implemented from scratch using an array
# =============================================================================

class MaxHeap:
    """
    Max-Heap: the largest element is always at index 0.

    Internal array represents a complete binary tree:
      parent(i) = (i-1)//2
      left(i)   = 2*i+1
      right(i)  = 2*i+2
    """

    def __init__(self) -> None:
        self._data: list[int] = []

    # -------------------------------------------------------------------------
    # Index helpers
    # -------------------------------------------------------------------------
    @staticmethod
    def _parent(i: int) -> int:
        return (i - 1) // 2

    @staticmethod
    def _left(i: int) -> int:
        return 2 * i + 1

    @staticmethod
    def _right(i: int) -> int:
        return 2 * i + 2

    # -------------------------------------------------------------------------
    # Sift operations — restore the heap property
    # -------------------------------------------------------------------------
    def _sift_up(self, i: int) -> None:
        """
        Move element at index i UP until the heap property is restored.
        Used after INSERTING at the end of the array.

        Compare with parent — if we're larger, swap and continue upward.
        """
        while i > 0:
            parent = self._parent(i)
            if self._data[i] > self._data[parent]:   # max-heap: child > parent?
                self._data[i], self._data[parent] = self._data[parent], self._data[i]
                i = parent
            else:
                break   # heap property restored

    def _sift_down(self, i: int) -> None:
        """
        Move element at index i DOWN until the heap property is restored.
        Used after REMOVING the root (we put the last element at the root).

        Find the largest child — if it's larger than us, swap and continue.
        """
        n = len(self._data)
        while True:
            largest = i
            left    = self._left(i)
            right   = self._right(i)

            if left  < n and self._data[left]  > self._data[largest]:
                largest = left
            if right < n and self._data[right] > self._data[largest]:
                largest = right

            if largest == i:
                break   # heap property holds — done

            self._data[i], self._data[largest] = self._data[largest], self._data[i]
            i = largest

    # -------------------------------------------------------------------------
    # Public interface
    # -------------------------------------------------------------------------
    def insert(self, value: int) -> None:
        """Insert a value. O(log n) — append then sift up."""
        self._data.append(value)
        self._sift_up(len(self._data) - 1)

    def extract_max(self) -> int:
        """
        Remove and return the maximum element. O(log n).

        Trick: swap root with last element, shrink array, then sift down.
        This keeps the array compact (complete binary tree property).
        """
        if not self._data:
            raise IndexError("extract from empty heap")

        # Swap max (root) with last element
        self._data[0], self._data[-1] = self._data[-1], self._data[0]
        max_val = self._data.pop()   # remove last (was root)
        if self._data:
            self._sift_down(0)       # restore heap property
        return max_val

    def peek(self) -> int:
        """Return the maximum without removing. O(1)."""
        if not self._data:
            raise IndexError("peek at empty heap")
        return self._data[0]

    @classmethod
    def heapify(cls, arr: list[int]) -> 'MaxHeap':
        """
        Build a heap from an existing array. O(n) — not O(n log n)!

        Key insight: leaves (bottom half) need no sifting.
        Start from the last non-leaf and sift down toward the root.
        The work is dominated by the upper levels, and there are few of those.
        """
        h = cls()
        h._data = arr[:]   # copy the array
        n = len(h._data)
        # Last non-leaf index = (n - 2) // 2
        for i in range((n - 2) // 2, -1, -1):
            h._sift_down(i)
        return h

    def heap_sort(self) -> list[int]:
        """
        Sort using the heap. O(n log n).
        Extract max n times — but we do it in-place by building a max-heap
        and swapping the root to the back repeatedly.
        """
        arr = self._data[:]
        n = len(arr)

        # Build max-heap in-place
        for i in range((n - 2) // 2, -1, -1):
            self._sift_down_on(arr, i, n)

        # Extract max n times (shrink the "heap" portion each time)
        for end in range(n - 1, 0, -1):
            arr[0], arr[end] = arr[end], arr[0]
            self._sift_down_on(arr, 0, end)

        return arr   # ascending order

    @staticmethod
    def _sift_down_on(arr: list[int], i: int, size: int) -> None:
        """Sift down within arr[0:size] — used by heap_sort."""
        while True:
            largest = i
            left  = 2 * i + 1
            right = 2 * i + 2
            if left  < size and arr[left]  > arr[largest]: largest = left
            if right < size and arr[right] > arr[largest]: largest = right
            if largest == i: break
            arr[i], arr[largest] = arr[largest], arr[i]
            i = largest

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"MaxHeap({self._data})"


# =============================================================================
# PRIORITY QUEUE using Python's heapq (min-heap)
# =============================================================================

@dataclass(order=True)
class Task:
    """Priority queue task — lower priority number = higher urgency."""
    priority: int
    name: str = field(compare=False)   # don't compare names


class PriorityQueue:
    """
    Min-heap based priority queue using Python's heapq module.

    heapq provides a MIN-heap. For MAX-heap behaviour, negate the priority.
    """

    def __init__(self) -> None:
        self._heap: list[Task] = []

    def push(self, name: str, priority: int) -> None:
        """Add a task. O(log n)."""
        heapq.heappush(self._heap, Task(priority, name))

    def pop(self) -> Task:
        """Remove and return highest-priority (lowest number) task. O(log n)."""
        if not self._heap:
            raise IndexError("pop from empty priority queue")
        return heapq.heappop(self._heap)

    def peek(self) -> Task:
        """View highest-priority task without removing. O(1)."""
        if not self._heap:
            raise IndexError("peek at empty priority queue")
        return self._heap[0]

    def __len__(self) -> int:
        return len(self._heap)

    def __bool__(self) -> bool:
        return bool(self._heap)


# =============================================================================
# PYTHON heapq MODULE — direct usage patterns
# =============================================================================

def demo_heapq() -> None:
    """
    Python's heapq module works on plain lists — it's always a MIN-heap.
    The list IS the heap; heapq just provides the operations.
    """
    print("=== Python heapq (min-heap) ===")

    h: list[int] = []
    for v in [5, 2, 8, 1, 9, 3]:
        heapq.heappush(h, v)
        print(f"  push {v} → heap: {h}")

    print(f"\n  peek (min): {h[0]}")

    print("\n  pops in sorted order:")
    while h:
        print(f"  {heapq.heappop(h)}", end=" ")
    print()

    # heapify: O(n) conversion of a list
    data = [5, 2, 8, 1, 9, 3, 7, 4, 6]
    heapq.heapify(data)
    print(f"\n  heapify([5,2,8,1,9,3,7,4,6]): {data}")

    # nlargest / nsmallest — efficient for small k
    nums = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
    print(f"\n  nlargest(3, ...):  {heapq.nlargest(3, nums)}")
    print(f"  nsmallest(3, ...): {heapq.nsmallest(3, nums)}")

    # Max-heap trick: negate values
    print("\n=== Max-heap via negation ===")
    max_h: list[int] = []
    for v in [5, 2, 8, 1, 9, 3]:
        heapq.heappush(max_h, -v)   # push negated
    print(f"  Max popped: {-heapq.heappop(max_h)}")  # negate when reading


def demo_kth_largest(nums: list[int], k: int) -> int:
    """
    Find the kth largest element. O(n log k) with a size-k min-heap.

    Maintain a min-heap of size k. When it overflows, pop the smallest.
    At the end, the root of the heap is the kth largest.
    """
    min_heap: list[int] = []
    for num in nums:
        heapq.heappush(min_heap, num)
        if len(min_heap) > k:
            heapq.heappop(min_heap)   # discard the smallest
    return min_heap[0]   # smallest in the k-heap = kth largest overall


def demo_merge_sorted_lists(lists: list[list[int]]) -> list[int]:
    """
    Merge k sorted lists. O(n log k) where n = total elements.

    Use a min-heap storing (value, list_index, element_index).
    Always pick the minimum across all current heads.
    """
    result: list[int] = []
    # Seed heap with the first element of each list
    heap: list[tuple[int, int, int]] = []
    for i, lst in enumerate(lists):
        if lst:
            heapq.heappush(heap, (lst[0], i, 0))

    while heap:
        val, list_i, elem_i = heapq.heappop(heap)
        result.append(val)
        next_i = elem_i + 1
        if next_i < len(lists[list_i]):
            heapq.heappush(heap, (lists[list_i][next_i], list_i, next_i))

    return result


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=== Max-Heap Demo ===\n")

    heap = MaxHeap()
    for v in [3, 1, 4, 1, 5, 9, 2, 6]:
        heap.insert(v)
        print(f"  insert {v:2d} → {heap}")

    print(f"\nPeek (max): {heap.peek()}")
    print(f"Extract max: {heap.extract_max()}")
    print(f"After extract: {heap}")

    print("\n--- heapify (O(n) build) ---")
    arr = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
    built = MaxHeap.heapify(arr)
    print(f"Input:  {arr}")
    print(f"Heap:   {built}")

    print("\n--- Heap Sort ---")
    unsorted = [64, 34, 25, 12, 22, 11, 90]
    sorter = MaxHeap.heapify(unsorted)
    print(f"Unsorted: {unsorted}")
    print(f"Sorted:   {sorter.heap_sort()}")

    print("\n=== Priority Queue Demo ===\n")
    pq = PriorityQueue()
    pq.push("Fix critical bug",   priority=1)
    pq.push("Write tests",        priority=3)
    pq.push("Update docs",        priority=5)
    pq.push("Security patch",     priority=1)
    pq.push("Code review",        priority=2)

    print("Processing tasks by priority:")
    while pq:
        task = pq.pop()
        print(f"  [{task.priority}] {task.name}")

    print()
    demo_heapq()

    print("\n=== kth Largest ===")
    nums = [3, 2, 1, 5, 6, 4]
    print(f"  {nums}: 2nd largest = {demo_kth_largest(nums, 2)}")

    print("\n=== Merge Sorted Lists ===")
    lists = [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
    print(f"  Input:  {lists}")
    print(f"  Merged: {demo_merge_sorted_lists(lists)}")


# =============================================================================
# Exercise:
# 1. Implement a MedianFinder class that supports:
#      add_num(n): add a number to the stream.
#      find_median(): return the median in O(1).
#    Hint: maintain two heaps — a max-heap for the lower half and a min-heap
#    for the upper half. Keep them balanced in size.
#
# 2. Implement running_median(stream): given a list of numbers arriving
#    one at a time, yield the median after each insertion.
#
# 3. Given a list of tasks with (arrival_time, duration), simulate a CPU
#    scheduler that always picks the shortest remaining job. Return the
#    average wait time.
# =============================================================================
