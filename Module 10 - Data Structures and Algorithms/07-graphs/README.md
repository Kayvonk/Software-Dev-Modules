# Graphs

## What You'll Learn
- Graph terminology: vertices, edges, directed vs undirected, weighted vs unweighted
- Adjacency list vs adjacency matrix representation and when to use each
- BFS: shortest path (by hop count) in unweighted graphs
- DFS: connectivity, cycle detection, topological sort
- Dijkstra's algorithm: shortest weighted path with non-negative weights
- Topological sort for dependency resolution (DAGs)

## Explanation

A graph is a collection of vertices (nodes) connected by edges. Unlike trees (which are acyclic and hierarchical), graphs can have cycles and any vertex can connect to any other. Graphs model an enormous range of systems: road networks (vertices = cities, edges = roads with distances), social networks (vertices = people, edges = friendships), the web (vertices = pages, edges = links), build systems (vertices = compilation targets, edges = dependencies), circuit boards, recommendation engines, and more. Understanding graph algorithms means understanding the infrastructure of modern software.

Graphs are represented in two main ways. An adjacency list stores, for each vertex, the list of its neighbours — it uses O(V + E) space and is efficient for sparse graphs (few edges). An adjacency matrix is a 2D boolean grid where `matrix[i][j]` is true if edge (i,j) exists — it uses O(V²) space but allows O(1) edge queries. Most real-world graphs are sparse (a social network with a billion users doesn't have a trillion friendship edges), so adjacency lists are the standard choice. Both BFS and DFS work in O(V + E) with an adjacency list.

BFS explores outward in concentric waves from a start vertex, like flooding. It visits all vertices at distance 1 before any at distance 2, which guarantees it finds the shortest path (by hop count) in unweighted graphs. DFS dives as deep as possible along each branch before backtracking. DFS is the foundation for cycle detection, topological sort, and connected component finding. Dijkstra's algorithm extends BFS with a priority queue: always extend the cheapest partial route first, which finds the shortest total distance in weighted graphs with non-negative edges. Negative edges require the slower Bellman-Ford algorithm.

## Key Concepts

```python
from collections import deque
import heapq

# Adjacency list: dict mapping vertex → list of (neighbour, weight)
graph = {
    "A": [("B", 4), ("C", 2)],
    "B": [("D", 3), ("E", 6)],
    "C": [("B", 1), ("D", 5)],
    "D": [("E", 1)],
    "E": []
}

# BFS — shortest path by hop count
def bfs(graph, start):
    visited = {start}
    queue = deque([start])
    order = []
    while queue:
        v = queue.popleft()
        order.append(v)
        for neighbour, _ in graph[v]:
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(neighbour)
    return order

# Dijkstra's — shortest weighted path
def dijkstra(graph, start):
    dist = {v: float('inf') for v in graph}
    dist[start] = 0
    heap = [(0, start)]
    while heap:
        d, v = heapq.heappop(heap)
        if d > dist[v]: continue        # stale entry
        for nb, w in graph[v]:
            if dist[v] + w < dist[nb]:
                dist[nb] = dist[v] + w
                heapq.heappush(heap, (dist[nb], nb))
    return dist
```

```
Graph complexity (V = vertices, E = edges):
                   Adjacency List    Adjacency Matrix
Space:              O(V + E)          O(V²)
Add edge:           O(1)              O(1)
Check edge (u,v):   O(degree(u))      O(1)
Get all neighbours: O(degree(u))      O(V)

Algorithm complexities:
  BFS / DFS:           O(V + E)
  Dijkstra's:          O((V + E) log V)   with a heap
  Bellman-Ford:        O(V × E)           handles negative weights
  Topological sort:    O(V + E)           Kahn's or DFS-based
```

## Common Mistakes

**Mistake 1: Not tracking visited nodes in BFS/DFS**
Without a `visited` set, BFS and DFS will loop infinitely in graphs with cycles. Every traversal must mark vertices as visited before (or immediately when) they are added to the queue or call stack.

```python
# WRONG — infinite loop in a graph with cycles
def bfs_wrong(graph, start):
    queue = deque([start])
    while queue:
        v = queue.popleft()
        for nb, _ in graph[v]:
            queue.append(nb)   # visits the same nodes forever!

# CORRECT
def bfs(graph, start):
    visited = {start}   # mark start immediately
    queue = deque([start])
    while queue:
        v = queue.popleft()
        for nb, _ in graph[v]:
            if nb not in visited:
                visited.add(nb)   # mark before enqueuing
                queue.append(nb)
```

**Mistake 2: Using BFS to find shortest distance in a weighted graph**
BFS counts hops, not total weight. A path with 2 cheap edges can cost less than a path with 1 expensive edge. Use Dijkstra's when edges have different weights.

**Mistake 3: Using Dijkstra's with negative edge weights**
Dijkstra's greedy strategy assumes that once a vertex is settled (popped from the heap), its shortest distance is final. A negative edge can invalidate that assumption. Use Bellman-Ford for graphs with negative edges.

## Try It

1. Implement `count_islands(grid)`: given a 2D grid of '1' (land) and '0' (water), count the number of islands. An island is a group of adjacent '1' cells connected horizontally or vertically. Use BFS or DFS, treating each cell as a graph vertex connected to its 4 neighbours.

2. Implement `has_cycle_directed(graph)` using DFS with three states: unvisited, in-progress (currently on the DFS call stack), and done. A cycle exists if DFS encounters an in-progress vertex.

3. Given a list of courses and prerequisite pairs `(a, b)` meaning "you must take b before a", determine if all courses can be finished (no circular dependencies). This is cycle detection on a directed graph.

## Summary

Graphs model relationships between entities and appear everywhere in software: networks, dependencies, maps, and social systems. Represent sparse graphs with adjacency lists (O(V+E) space) and dense graphs with adjacency matrices (O(V²)). BFS explores level-by-level using a queue and finds shortest paths (by hop count) in O(V+E). DFS explores deeply using recursion or a stack and is the basis for cycle detection, topological sort, and connected components in O(V+E). Dijkstra's algorithm uses a min-heap to always extend the cheapest partial route, finding shortest weighted distances in O((V+E) log V) — but only for non-negative edge weights. Topological sort orders vertices of a DAG so all edges go forward, enabling dependency resolution for build systems, course scheduling, and task planning.
