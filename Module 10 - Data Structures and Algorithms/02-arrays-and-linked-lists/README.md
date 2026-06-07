# Arrays and Linked Lists

## What You'll Learn
- How arrays store data contiguously and why that enables O(1) access
- How linked lists store data in scattered nodes connected by pointers
- The performance trade-offs between the two structures
- Implementing singly and doubly-linked lists from scratch
- When to use arrays vs linked lists in practice

## Explanation

An array is a contiguous block of memory. Every element sits directly next to the previous one, with no gaps. Because the layout is predictable, accessing element `arr[i]` is O(1): the CPU computes `base_address + i * element_size` and reads that memory directly. But inserting or deleting in the middle is O(n) because all subsequent elements must be shifted to fill the gap or make room.

A linked list is the opposite. Each element (called a node) lives somewhere in memory, and each node stores a pointer to the next node. There's no formula to jump to node #7 — you must follow the chain from the beginning. This makes access O(n). But insertion and deletion at a known position are O(1): you just update a couple of pointers. No shifting required.

In practice, arrays (and Python lists, which are dynamic arrays) outperform linked lists for most real workloads even when the theoretical complexity is the same. The reason is *cache locality*: a modern CPU loads memory in 64-byte "cache lines." When you iterate a contiguous array, each cache miss loads the next several elements simultaneously — almost free. A linked list's nodes are scattered, so almost every node access causes a separate cache miss, each taking hundreds of CPU cycles.

## Key Concepts

```python
# Python list (dynamic array)
arr = [10, 20, 30, 40, 50]
arr[2]         # O(1) access
arr.append(60) # O(1) amortized
arr.insert(2, 99) # O(n) — shifts elements
arr.pop(2)        # O(n) — shifts elements
```

```python
# Singly-linked list node
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None   # pointer to next node

# Prepend: O(1)
new_node = Node(5)
new_node.next = head
head = new_node

# Traverse: O(n)
current = head
while current is not None:
    print(current.value)
    current = current.next
```

```python
# Reverse a linked list: O(n) time, O(1) space
prev, current = None, head
while current:
    next_node = current.next  # save next
    current.next = prev       # reverse pointer
    prev = current            # advance prev
    current = next_node       # advance current
head = prev
```

```
Complexity comparison:

Operation         | Array  | Linked List
------------------+--------+------------------
Access by index   | O(1)   | O(n)
Search by value   | O(n)   | O(n)
Prepend           | O(n)   | O(1)
Append            | O(1)*  | O(1)**
Insert (middle)   | O(n)   | O(1) if you have the node
Delete (middle)   | O(n)   | O(1) if you have the node
Memory overhead   | Low    | High (extra pointers)
Cache friendly    | Yes    | No

* O(1) amortized for dynamic arrays
** O(1) with tail pointer
```

## Common Mistakes

**Mistake 1: Forgetting to null-terminate when removing nodes**
When removing a node from a linked list, you must update the previous node's `next` pointer. Forgetting this creates a dangling reference.

```python
# WRONG: current.next is updated but prev still points to current
current = head
while current.next:
    if current.next.value == target:
        current.next.next = None  # WRONG: doesn't remove the node!

# CORRECT: skip over the target node
if current.next.value == target:
    current.next = current.next.next  # skip the node
```

**Mistake 2: Losing the reference to the next node before updating**
When reversing or rearranging, always save `next` before overwriting the pointer.

```python
# WRONG: loses the rest of the list
current.next = prev   # next is now lost!
prev = current
current = current.next  # current.next was just overwritten — gets prev!

# CORRECT: save next first
next_node = current.next  # save
current.next = prev       # overwrite
prev = current
current = next_node       # use saved value
```

## Try It

1. Implement a `reverse()` method for a singly-linked list using only O(1) extra memory (in-place, using three pointers: `prev`, `current`, `next_node`).

2. Implement the "fast and slow pointer" technique to find the middle node in one pass without counting the length first. (Slow moves 1 step; fast moves 2 steps.)

3. Benchmark: create a Python list and a linked list each with 10,000 elements. Measure time to: (a) access element at index 5000; (b) insert at the front 1000 times; (c) iterate all elements. What do the results tell you?

## Summary

Arrays give O(1) random access with contiguous memory and excellent cache performance. Linked lists give O(1) insert/delete at known positions but O(n) access and poor cache performance. Python lists (dynamic arrays) are backed by C arrays and outperform linked lists for most tasks due to cache locality. Linked lists shine when you frequently insert or delete at the front, or when you need O(1) insertion at an iterator position and can afford O(n) lookup. Always consider cache effects alongside theoretical complexity.
