"""
Lesson 02: Arrays and Linked Lists
Module 10 — Data Structures and Algorithms

ARRAYS:
  - Contiguous block of memory
  - O(1) random access by index
  - O(n) insert/delete (must shift elements)
  - Fixed size in C/C++; Python lists are dynamic arrays

LINKED LISTS:
  - Nodes scattered in memory, each pointing to the next
  - O(n) access (must traverse from head)
  - O(1) insert/delete at a known position
  - Two types: singly-linked, doubly-linked

MENTAL MODEL:
  Array = a row of numbered lockers. Finding locker #7 is instant.
          Adding a locker in the middle means moving everything.

  Linked List = a treasure hunt. Each clue tells you where the next
                clue is. Finding clue #7 means following 6 clues first.
                But adding a new clue between two existing ones is easy —
                just update the pointers.
"""

from __future__ import annotations
from typing import Optional, Iterator, TypeVar, Generic

T = TypeVar('T')


# =============================================================================
# ARRAY OPERATIONS (Python list as dynamic array)
# =============================================================================

def demo_array_operations() -> None:
    print("=== Array / Python List ===")

    # Python list is a dynamic array — backed by a C array internally
    arr = [10, 20, 30, 40, 50]

    # O(1) access by index
    print(f"arr[2] = {arr[2]}")       # 30
    print(f"arr[-1] = {arr[-1]}")     # 50 (Python: negative index from end)

    # O(1) append (amortized) — like push_back in C++ vector
    arr.append(60)
    print(f"After append(60): {arr}")

    # O(n) insert in the middle — must shift elements right
    arr.insert(2, 99)   # insert 99 at index 2
    print(f"After insert(99) at index 2: {arr}")

    # O(n) remove — must shift elements left
    arr.remove(99)
    print(f"After remove(99): {arr}")

    # O(1) pop from end
    last = arr.pop()
    print(f"Popped {last}, array: {arr}")

    # O(n) pop from middle (shifts elements)
    removed = arr.pop(2)
    print(f"Popped index 2 ({removed}), array: {arr}")

    # Slicing — O(k) where k is slice size
    print(f"arr[1:3] = {arr[1:3]}")

    # Searching — O(n)
    print(f"30 in arr: {30 in arr}")
    print(f"index of 40: {arr.index(40)}")

    # List comprehension — O(n)
    doubled = [x * 2 for x in arr]
    print(f"Doubled: {doubled}")

    print()


# =============================================================================
# SINGLY-LINKED LIST IMPLEMENTATION
# =============================================================================

class SinglyNode(Generic[T]):
    """A node in a singly-linked list."""
    def __init__(self, value: T) -> None:
        self.value: T = value
        self.next: Optional[SinglyNode[T]] = None


class SinglyLinkedList(Generic[T]):
    """
    Singly-Linked List:
    head → [val|next] → [val|next] → [val|next] → None

    Operations:
      prepend:  O(1)  — insert at front (new node points to old head)
      append:   O(n)  — insert at end (must traverse to find tail)
      delete:   O(n)  — find the node before the target
      search:   O(n)  — must traverse
      access:   O(n)  — must traverse
    """
    def __init__(self) -> None:
        self.head: Optional[SinglyNode[T]] = None
        self._size: int = 0

    def prepend(self, value: T) -> None:
        """Insert at the front: O(1)"""
        new_node = SinglyNode(value)
        new_node.next = self.head   # new node points to old head
        self.head = new_node        # head is now the new node
        self._size += 1

    def append(self, value: T) -> None:
        """Insert at the back: O(n) — must find the tail"""
        new_node = SinglyNode(value)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:   # traverse to tail
                current = current.next
            current.next = new_node           # attach new node
        self._size += 1

    def delete(self, value: T) -> bool:
        """Remove first occurrence of value: O(n)"""
        if self.head is None:
            return False

        # Special case: deleting the head
        if self.head.value == value:
            self.head = self.head.next
            self._size -= 1
            return True

        # Find the node BEFORE the target (we need to update its .next)
        current = self.head
        while current.next is not None:
            if current.next.value == value:
                current.next = current.next.next  # skip over the target
                self._size -= 1
                return True
            current = current.next

        return False  # not found

    def search(self, value: T) -> bool:
        """Check if value exists: O(n)"""
        current = self.head
        while current is not None:
            if current.value == value:
                return True
            current = current.next
        return False

    def to_list(self) -> list:
        """Convert to Python list for display: O(n)"""
        result = []
        current = self.head
        while current is not None:
            result.append(current.value)
            current = current.next
        return result

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[T]:
        current = self.head
        while current is not None:
            yield current.value
            current = current.next

    def __repr__(self) -> str:
        nodes = ' → '.join(str(v) for v in self)
        return f"[{nodes} → None]"


# =============================================================================
# DOUBLY-LINKED LIST IMPLEMENTATION
# =============================================================================

class DoublyNode(Generic[T]):
    """A node in a doubly-linked list — has both next AND prev pointers."""
    def __init__(self, value: T) -> None:
        self.value: T = value
        self.next: Optional[DoublyNode[T]] = None
        self.prev: Optional[DoublyNode[T]] = None


class DoublyLinkedList(Generic[T]):
    """
    Doubly-Linked List:
    None ← [prev|val|next] ↔ [prev|val|next] ↔ [prev|val|next] → None

    Benefits over singly-linked:
      - O(1) delete if you have the node reference (no need to find prev)
      - O(1) append if we track the tail pointer
      - Can traverse in both directions
    """
    def __init__(self) -> None:
        self.head: Optional[DoublyNode[T]] = None
        self.tail: Optional[DoublyNode[T]] = None
        self._size: int = 0

    def append(self, value: T) -> None:
        """Insert at back: O(1) because we track the tail"""
        new_node = DoublyNode(value)
        if self.tail is None:
            self.head = self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1

    def prepend(self, value: T) -> None:
        """Insert at front: O(1)"""
        new_node = DoublyNode(value)
        if self.head is None:
            self.head = self.tail = new_node
        else:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        self._size += 1

    def delete_node(self, node: DoublyNode[T]) -> None:
        """Remove a specific node: O(1) — update prev and next pointers"""
        if node.prev:
            node.prev.next = node.next   # skip over node
        else:
            self.head = node.next        # node was the head

        if node.next:
            node.next.prev = node.prev   # link back around node
        else:
            self.tail = node.prev        # node was the tail

        self._size -= 1

    def __len__(self) -> int:
        return self._size

    def forward(self) -> list:
        """Traverse head to tail"""
        result = []
        current = self.head
        while current:
            result.append(current.value)
            current = current.next
        return result

    def backward(self) -> list:
        """Traverse tail to head"""
        result = []
        current = self.tail
        while current:
            result.append(current.value)
            current = current.prev
        return result


# =============================================================================
# DEMOS
# =============================================================================

def demo_singly_linked_list() -> None:
    print("=== Singly Linked List ===")

    ll = SinglyLinkedList[int]()
    for value in [10, 20, 30, 40, 50]:
        ll.append(value)

    print(f"List: {ll}")
    print(f"Length: {len(ll)}")

    ll.prepend(5)
    print(f"After prepend(5): {ll}")

    print(f"Search(30): {ll.search(30)}")
    print(f"Search(99): {ll.search(99)}")

    ll.delete(30)
    print(f"After delete(30): {ll}")

    ll.delete(5)
    print(f"After delete(5) (head): {ll}")

    print(f"To list: {ll.to_list()}")

    # Demonstrate iteration
    print("Iterating:", end=" ")
    for v in ll:
        print(v, end=" ")
    print()
    print()


def demo_doubly_linked_list() -> None:
    print("=== Doubly Linked List ===")

    dll = DoublyLinkedList[str]()
    for word in ["apple", "banana", "cherry", "date"]:
        dll.append(word)

    print(f"Forward:  {dll.forward()}")
    print(f"Backward: {dll.backward()}")
    print(f"Length:   {len(dll)}")

    # O(1) prepend
    dll.prepend("almond")
    print(f"After prepend: {dll.forward()}")
    print()


def demo_comparison() -> None:
    """Compare array vs linked list for different operations."""
    print("=== Array vs Linked List Comparison ===")
    print()
    print("Operation         | Array  | Linked List")
    print("------------------+--------+------------")
    print("Access by index   | O(1)   | O(n)       -- Array wins!")
    print("Search by value   | O(n)   | O(n)       -- Tie")
    print("Insert at front   | O(n)   | O(1)       -- Linked list wins!")
    print("Insert at back    | O(1)*  | O(1)**     -- Tie (*amortized, **with tail ptr)")
    print("Insert in middle  | O(n)   | O(n)       -- Tie (finding position is O(n))")
    print("Delete at front   | O(n)   | O(1)       -- Linked list wins!")
    print("Delete at back    | O(1)   | O(1)**     -- Tie (with tail ptr)")
    print("Memory usage      | Better | Worse      -- Array wins (no pointer overhead)")
    print("Cache performance | Better | Worse      -- Array wins (contiguous memory)")
    print()
    print("Rule of thumb:")
    print("  Use arrays/lists when you need random access or cache-friendly iteration.")
    print("  Use linked lists when you need fast insert/delete at arbitrary positions.")
    print("  In practice, Python lists (dynamic arrays) win most of the time")
    print("  because their cache performance is so much better than linked lists.")


if __name__ == "__main__":
    demo_array_operations()
    demo_singly_linked_list()
    demo_doubly_linked_list()
    demo_comparison()

# =============================================================================
# Exercise:
# 1. Add a reverse() method to SinglyLinkedList that reverses the list in place
#    (no extra memory beyond a few pointers). Test it.
#
# 2. Implement find_middle(list) using the "fast and slow pointer" technique:
#    - slow pointer advances 1 step at a time
#    - fast pointer advances 2 steps at a time
#    - when fast reaches the end, slow is at the middle
#    Why does this work? What is the time and space complexity?
#
# 3. Detect a cycle in a linked list using Floyd's cycle detection algorithm:
#    - Same fast/slow pointer approach
#    - If fast and slow ever point to the same node, there's a cycle
#    Build a linked list with a cycle and verify detection.
#
# 4. Implement a function that merges two sorted singly-linked lists into
#    a single sorted list. What is the time complexity?
# =============================================================================
