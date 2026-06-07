# Stacks and Queues

## What You'll Learn
- Stack (LIFO): push, pop, peek — all O(1)
- Queue (FIFO): enqueue, dequeue, front — all O(1)
- Real-world applications: bracket matching, postfix evaluation, BFS
- The MinStack: O(1) minimum tracking
- Queue from two stacks — a classic interview problem

## Explanation

A stack is a Last-In-First-Out (LIFO) structure. Think of a pile of plates: you add plates to the top and take them from the top. The first plate you put down is the last one you'll reach. In programs, stacks model call frames (each function call adds a frame; each return removes one), undo/redo history (each action pushes; undo pops), and depth-first traversal. All core operations — push, pop, peek — are O(1).

A queue is First-In-First-Out (FIFO). Think of a line at a coffee shop: the first person to arrive is the first to be served. In programs, queues model task scheduling, BFS graph traversal, print queues, and message passing. Enqueue adds to the back; dequeue removes from the front — both O(1). The critical implementation detail: never use a Python list's `pop(0)` or a C++ vector's `erase(begin())` for a queue — both are O(n). Use `collections.deque` in Python or `std::queue` in C++.

The relationship between stacks and queues reveals something deep about algorithms: DFS (depth-first search) uses a stack; BFS (breadth-first search) uses a queue. Swapping one for the other changes the entire order of traversal. Stacks dive deep first; queues spread wide first. This single structural difference determines whether you find the deepest path or the shortest path in a graph.

## Key Concepts

```python
from collections import deque

# Stack using Python list (O(1) push/pop at end)
stack = []
stack.append(item)   # push: O(1)
item = stack.pop()   # pop:  O(1)
item = stack[-1]     # peek: O(1)

# Queue using deque (O(1) both ends)
queue = deque()
queue.append(item)   # enqueue (right end): O(1)
item = queue.popleft() # dequeue (left end): O(1)
item = queue[0]      # front: O(1)

# WRONG: list.pop(0) is O(n) — avoid for queues
queue_list = []
queue_list.pop(0)    # shifts all elements — O(n)!
```

```cpp
/* C++ STL */
#include <stack>
#include <queue>

stack<int> s;
s.push(5);    // O(1)
s.pop();      // O(1) — no return value!
s.top();      // O(1) peek

queue<int> q;
q.push(5);    // enqueue O(1)
q.pop();      // dequeue O(1) — no return value!
q.front();    // peek front O(1)
```

```python
# Bracket matching — O(n) with a stack
def is_balanced(s):
    stack, pairs = [], {')':'(', ']':'[', '}':'{'}
    for c in s:
        if c in '([{': stack.append(c)
        elif c in ')]}':
            if not stack or stack[-1] != pairs[c]: return False
            stack.pop()
    return len(stack) == 0
```

```python
# BFS — shortest path uses a queue
def bfs(graph, start, goal):
    queue = deque([[start]])
    visited = {start}
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node == goal: return path
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])
    return None
```

## Common Mistakes

**Mistake 1: Using `list.pop(0)` for a queue in Python**
`list.pop(0)` removes the first element and shifts all subsequent elements — it's O(n). For any queue with significant throughput, use `collections.deque`.

```python
# SLOW: O(n) per dequeue
queue = [1, 2, 3, 4, 5]
first = queue.pop(0)   # shifts 4 elements — O(n)

# FAST: O(1) per dequeue
from collections import deque
queue = deque([1, 2, 3, 4, 5])
first = queue.popleft()   # O(1)
```

**Mistake 2: Checking `len(stack) == 0` instead of `not stack`**
Both are correct, but `not stack` is more Pythonic and slightly faster.

**Mistake 3: Forgetting to handle the empty case**
Every `pop()`, `dequeue()`, `top()`, and `front()` operation should either check for empty or expect the caller to check. Calling these on an empty container raises exceptions (or undefined behavior in C++).

## Try It

1. Implement a `MinStack` that supports `push`, `pop`, `top`, and `min()` in O(1). Use a second stack to track minimums. Verify that `min()` is correct after pushes and pops.

2. Implement a queue using two stacks. Enqueue adds to `in_stack`; dequeue moves everything to `out_stack` (only when `out_stack` is empty), then pops. Prove the amortized O(1) per operation.

3. Write `eval_postfix("3 4 + 2 *")` that evaluates postfix (RPN) expressions using a stack. Extend it to support `^` (power).

## Summary

Stacks (LIFO) and queues (FIFO) are the two fundamental collection types where order of access is defined by insertion order (reversed for stacks, same for queues). All core operations are O(1). In Python, use a list for stacks and `collections.deque` for queues. In C++, use `std::stack` and `std::queue`. Stacks model function calls, undo history, and DFS. Queues model task scheduling, BFS, and producer-consumer systems. The MinStack and Queue-from-two-Stacks show that clever combinations of basic structures can achieve surprising efficiency.
