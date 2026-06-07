# Searching Algorithms

## What You'll Learn

- How linear search works and when to use it
- How binary search achieves O(log n) by halving the search space each step
- How Breadth-First Search (BFS) explores graphs level by level
- How Depth-First Search (DFS) explores graphs by going deep before backtracking
- When to choose each algorithm based on your data's structure

---

## Explanation

Searching is one of computing's most fundamental operations: given a collection of items, find the one you want. The right algorithm depends entirely on how your data is organised.

### Linear Search — O(n)

The simplest approach: look at every element in order until you find the target or exhaust the list.

```python
def linear_search(arr, target):
    for i, val in enumerate(arr):
        if val == target:
            return i
    return -1
```

**When to use it:**
- The array is unsorted (you have no choice)
- The array is very small (overhead of sorting isn't worth it)
- You're searching a linked list (no random access for binary search)
- You expect the target to be near the beginning on average

**Cost:** Every element may be examined. For 1,000,000 items, that's up to 1,000,000 comparisons.

---

### Binary Search — O(log n)

Binary search requires a **sorted** array. The key insight: compare the target to the middle element. If it's smaller, the target must be in the left half — discard the right half entirely. If it's larger, discard the left half. Repeat.

```python
def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2   # avoids integer overflow
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1             # target is in the right half
        else:
            hi = mid - 1             # target is in the left half
    return -1
```

**Why O(log n)?**  
Each comparison eliminates half the candidates. After k comparisons, at most n / 2^k elements remain. To get down to 1 element: k = log₂(n). For 1,000,000,000 items, that's only 30 comparisons.

**When to use it:**
- Your data is sorted (or you can afford to sort it once)
- You'll search many times (the sort cost amortises quickly)
- You need fast lookups in a static dataset

**Variations:**
- `bisect.bisect_left` / `bisect_right` — Python's built-in (implemented in C)
- Binary search on the answer — when you can check a condition monotonically

---

### Breadth-First Search (BFS) — O(V + E)

BFS explores a graph (or tree) **level by level** — all neighbours of the start node before their neighbours. It uses a **queue** (FIFO).

```python
from collections import deque

def bfs(graph, start):
    visited = {start}
    queue = deque([start])
    order = []

    while queue:
        node = queue.popleft()   # process oldest-discovered node first
        order.append(node)

        for neighbour in graph[node]:
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(neighbour)

    return order
```

**Key properties:**
- Finds the **shortest path** (fewest edges) in an unweighted graph
- Explores nodes in order of increasing distance from the start
- Memory: must hold an entire "frontier" level in the queue — can be large

**When to use it:**
- Shortest path in an unweighted graph (navigation, network hops)
- Level-order traversal of a tree
- Finding all nodes within k hops of a source
- Web crawlers that prioritise nearby pages

---

### Depth-First Search (DFS) — O(V + E)

DFS goes **as deep as possible** along one path before backtracking. It uses a **stack** (explicit or the call stack via recursion).

```python
def dfs_recursive(graph, node, visited=None):
    if visited is None:
        visited = set()
    visited.add(node)
    for neighbour in graph[node]:
        if neighbour not in visited:
            dfs_recursive(graph, neighbour, visited)
    return visited

def dfs_iterative(graph, start):
    visited = set()
    stack = [start]
    order = []

    while stack:
        node = stack.pop()          # process most-recently-discovered node
        if node not in visited:
            visited.add(node)
            order.append(node)
            stack.extend(graph[node])

    return order
```

**Key properties:**
- Memory-efficient for deep graphs — only needs the current path on the stack
- Does **not** guarantee the shortest path
- Naturally suited to problems involving backtracking

**When to use it:**
- Cycle detection in a directed graph
- Topological sort (dependency ordering)
- Maze solving and puzzle solving (backtracking)
- Detecting connected components
- Generating permutations and combinations

---

## Key Concepts

### Complexity at a Glance

| Algorithm       | Time      | Space  | Requires sorted? | Finds shortest path? |
|-----------------|-----------|--------|------------------|----------------------|
| Linear search   | O(n)      | O(1)   | No               | N/A (array)          |
| Binary search   | O(log n)  | O(1)   | Yes              | N/A (array)          |
| BFS             | O(V + E)  | O(V)   | No               | Yes (unweighted)     |
| DFS             | O(V + E)  | O(V)   | No               | No                   |

### Choosing the Right Algorithm

```
Is your data a flat array or list?
├── Unsorted → Linear search
└── Sorted   → Binary search (always)

Is your data a graph or tree?
├── Need shortest path (fewest hops)?  → BFS
├── Need to explore all possibilities? → DFS
├── Memory is tight, graph is deep?   → DFS (iterative with explicit stack)
└── Graph is wide but shallow?        → BFS (watch memory usage)
```

### The "Binary Search on the Answer" Pattern

Binary search is not just for arrays. Any time you have:
1. A monotonic predicate: `is_feasible(x)` — once True, always True
2. A range of candidate values

...you can binary search for the boundary. Common examples:
- "Find the minimum capacity that lets me ship all packages in D days"
- "Find the smallest time T at which K workers finish the job"
- Integer square root

---

## Try It

Run the code file:

```bash
python main.py
```

Then try these exercises:

1. **Rotated binary search** — Given a sorted array that has been rotated at an unknown pivot (e.g., `[4, 5, 6, 7, 0, 1, 2]`), find a target in O(log n). *Hint: one half is always sorted; use that to decide which half to recurse on.*

2. **BFS shortest path** — Modify the BFS to return not just the visit order but the actual path from `start` to a `goal` node. *Hint: keep a `parent` dictionary.*

3. **DFS cycle detection** — Given a directed graph represented as an adjacency list, write a function that returns `True` if the graph contains a cycle. *Hint: track nodes currently on the recursion stack, separate from fully-visited nodes.*

4. **Island counting** — Given a 2D grid of `'1'` (land) and `'0'` (water), count the number of islands using DFS. An island is surrounded by water and is formed by connecting adjacent land cells horizontally or vertically.

---

## Summary

- **Linear search** is universal but slow — O(n). Use it when data is unsorted or tiny.
- **Binary search** is fast — O(log n) — but demands sorted data. Prefer Python's `bisect` module in production.
- **BFS** explores level by level using a queue. It guarantees the shortest path in unweighted graphs.
- **DFS** goes deep first using a stack (or recursion). It excels at exhaustive exploration, cycle detection, and topological ordering.
- The right search algorithm is determined by your data's structure, not by habit.
