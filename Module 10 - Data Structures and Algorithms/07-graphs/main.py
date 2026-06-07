"""
Lesson 07: Graphs
Module 10 — Data Structures and Algorithms

GRAPH — a set of VERTICES (nodes) connected by EDGES.

Key vocabulary:
  Directed   — edges have a direction (A → B does NOT imply B → A)
  Undirected — edges are bidirectional (A — B implies B — A)
  Weighted   — edges have a numeric cost/distance
  Cyclic     — contains at least one cycle (path that returns to start)
  Acyclic    — no cycles (DAG = Directed Acyclic Graph)
  Connected  — there is a path between every pair of vertices
  Sparse     — few edges (E << V²)
  Dense      — many edges (E ≈ V²)

REPRESENTATION CHOICES:
  Adjacency List  — dict/list of neighbour lists  → O(V + E) space
  Adjacency Matrix — 2D boolean grid              → O(V²) space
  Use adjacency list for sparse graphs (most real-world cases).
  Use adjacency matrix for dense graphs or O(1) edge queries.

TRAVERSALS:
  BFS (Breadth-First Search) — explore level by level using a queue.
                               Finds SHORTEST PATH in unweighted graphs.
  DFS (Depth-First Search)   — go as deep as possible using recursion
                               or a stack. Finds paths, detects cycles,
                               topological sort.

SHORTEST PATHS:
  Unweighted graphs: BFS finds shortest path in O(V + E).
  Weighted graphs (non-negative): Dijkstra's — O((V + E) log V) with heap.
  Weighted graphs (negative edges): Bellman-Ford — O(V × E).

MENTAL MODEL: Think of a city map. Vertices are intersections, edges are
  roads. BFS is flooding — water spreads outward in concentric waves from
  a source (finds shortest road-count path). Dijkstra's is smarter: it
  always extends the cheapest partial route first (finds shortest distance).
"""

from __future__ import annotations
from collections import defaultdict, deque
from typing import Optional
import heapq
import math


# =============================================================================
# GRAPH — adjacency list representation
# =============================================================================

class Graph:
    """
    Undirected or directed weighted graph using an adjacency list.

    self._adj maps each vertex to a list of (neighbour, weight) pairs.
    For unweighted graphs, use weight=1.
    """

    def __init__(self, directed: bool = False) -> None:
        self._adj: dict[str, list[tuple[str, float]]] = defaultdict(list)
        self._directed = directed
        self._vertices: set[str] = set()

    def add_vertex(self, v: str) -> None:
        self._vertices.add(v)
        if v not in self._adj:
            self._adj[v] = []

    def add_edge(self, u: str, v: str, weight: float = 1.0) -> None:
        self._vertices.update([u, v])
        self._adj[u].append((v, weight))
        if not self._directed:
            self._adj[v].append((u, weight))   # undirected: both directions

    def neighbours(self, v: str) -> list[tuple[str, float]]:
        return self._adj[v]

    @property
    def vertices(self) -> list[str]:
        return sorted(self._vertices)

    # -------------------------------------------------------------------------
    # BFS — finds shortest PATH (fewest edges) in unweighted graphs
    # -------------------------------------------------------------------------
    def bfs(self, start: str) -> list[str]:
        """
        Breadth-first traversal. Returns vertices in visit order.

        Queue stores what to visit NEXT.
        Visited set prevents revisiting (and infinite loops in cyclic graphs).
        """
        if start not in self._vertices:
            return []
        visited: set[str] = {start}
        queue: deque[str] = deque([start])
        order: list[str] = []

        while queue:
            v = queue.popleft()
            order.append(v)
            for neighbour, _ in sorted(self._adj[v]):   # sorted for determinism
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)

        return order

    def bfs_shortest_path(self, start: str, end: str) -> Optional[list[str]]:
        """
        BFS finds the shortest path (by hop count) in an unweighted graph.

        Track parent pointers to reconstruct the path at the end.
        """
        if start not in self._vertices or end not in self._vertices:
            return None
        if start == end:
            return [start]

        visited: set[str] = {start}
        parent: dict[str, Optional[str]] = {start: None}
        queue: deque[str] = deque([start])

        while queue:
            v = queue.popleft()
            if v == end:
                # Reconstruct path by following parent pointers
                path = []
                node: Optional[str] = end
                while node is not None:
                    path.append(node)
                    node = parent[node]
                return path[::-1]   # reverse to get start → end

            for neighbour, _ in self._adj[v]:
                if neighbour not in visited:
                    visited.add(neighbour)
                    parent[neighbour] = v
                    queue.append(neighbour)

        return None   # no path exists

    # -------------------------------------------------------------------------
    # DFS — explores deeply, finds all reachable nodes, detects cycles
    # -------------------------------------------------------------------------
    def dfs(self, start: str) -> list[str]:
        """Depth-first traversal using recursion."""
        visited: set[str] = set()
        order: list[str] = []

        def _dfs(v: str) -> None:
            visited.add(v)
            order.append(v)
            for neighbour, _ in sorted(self._adj[v]):
                if neighbour not in visited:
                    _dfs(neighbour)

        _dfs(start)
        return order

    def dfs_iterative(self, start: str) -> list[str]:
        """DFS using an explicit stack (avoids Python recursion limit)."""
        visited: set[str] = set()
        stack: list[str] = [start]
        order: list[str] = []

        while stack:
            v = stack.pop()
            if v in visited:
                continue
            visited.add(v)
            order.append(v)
            # Push neighbours in reverse so smallest is processed first
            for neighbour, _ in sorted(self._adj[v], reverse=True):
                if neighbour not in visited:
                    stack.append(neighbour)

        return order

    def has_path(self, start: str, end: str) -> bool:
        """Check if a path exists using DFS."""
        visited: set[str] = set()

        def _dfs(v: str) -> bool:
            if v == end:
                return True
            visited.add(v)
            for neighbour, _ in self._adj[v]:
                if neighbour not in visited:
                    if _dfs(neighbour):
                        return True
            return False

        return _dfs(start)

    # -------------------------------------------------------------------------
    # DIJKSTRA'S — shortest weighted path (non-negative weights only)
    # -------------------------------------------------------------------------
    def dijkstra(self, start: str) -> dict[str, float]:
        """
        Dijkstra's algorithm: finds the shortest distance from start to every
        other vertex. O((V + E) log V) with a min-heap.

        WHY NOT BFS? BFS counts hops. Dijkstra accounts for edge weights —
        a longer path with smaller weights can beat a shorter path with
        large weights.

        GREEDY STRATEGY: Always extend the cheapest known partial route.
        Once a vertex is "settled" (popped from the heap), its shortest
        distance is final — no future path can be cheaper (because all
        weights are non-negative).
        """
        INF = float('inf')
        dist: dict[str, float] = {v: INF for v in self._vertices}
        dist[start] = 0.0

        # Min-heap: (distance, vertex)
        heap: list[tuple[float, str]] = [(0.0, start)]

        while heap:
            d, v = heapq.heappop(heap)
            if d > dist[v]:
                continue   # stale entry — we already found a shorter path

            for neighbour, weight in self._adj[v]:
                new_dist = dist[v] + weight
                if new_dist < dist[neighbour]:
                    dist[neighbour] = new_dist
                    heapq.heappush(heap, (new_dist, neighbour))

        return dist

    def dijkstra_path(self, start: str, end: str) -> tuple[float, list[str]]:
        """
        Dijkstra's with path reconstruction.
        Returns (total_cost, path_list) or (inf, []) if unreachable.
        """
        INF = float('inf')
        dist: dict[str, float] = {v: INF for v in self._vertices}
        dist[start] = 0.0
        parent: dict[str, Optional[str]] = {start: None}
        heap: list[tuple[float, str]] = [(0.0, start)]

        while heap:
            d, v = heapq.heappop(heap)
            if d > dist[v]:
                continue
            if v == end:
                break

            for neighbour, weight in self._adj[v]:
                new_dist = dist[v] + weight
                if new_dist < dist[neighbour]:
                    dist[neighbour] = new_dist
                    parent[neighbour] = v
                    heapq.heappush(heap, (new_dist, neighbour))

        if dist[end] == INF:
            return INF, []

        path: list[str] = []
        node: Optional[str] = end
        while node is not None:
            path.append(node)
            node = parent.get(node)
        return dist[end], path[::-1]

    # -------------------------------------------------------------------------
    # CYCLE DETECTION
    # -------------------------------------------------------------------------
    def has_cycle_undirected(self) -> bool:
        """
        Detect cycle in an undirected graph using DFS.
        A cycle exists if we visit a neighbour that's already visited
        AND it isn't the parent we came from.
        """
        visited: set[str] = set()

        def _dfs(v: str, parent: Optional[str]) -> bool:
            visited.add(v)
            for neighbour, _ in self._adj[v]:
                if neighbour not in visited:
                    if _dfs(neighbour, v):
                        return True
                elif neighbour != parent:   # visited and not our parent = cycle
                    return True
            return False

        for v in self._vertices:
            if v not in visited:
                if _dfs(v, None):
                    return True
        return False

    def topological_sort(self) -> list[str]:
        """
        Topological sort for DIRECTED ACYCLIC GRAPHS (DAGs).
        Returns vertices in an order where every edge goes from earlier to later.

        Kahn's algorithm using in-degree counting:
        1. Find all vertices with in-degree 0 (no prerequisites)
        2. Output them, then reduce neighbours' in-degrees
        3. If new vertices reach in-degree 0, add them to the queue
        If not all vertices are output → graph has a cycle.
        """
        if not self._directed:
            raise ValueError("Topological sort requires a directed graph")

        in_degree: dict[str, int] = {v: 0 for v in self._vertices}
        for v in self._vertices:
            for neighbour, _ in self._adj[v]:
                in_degree[neighbour] += 1

        queue: deque[str] = deque(v for v in sorted(self._vertices) if in_degree[v] == 0)
        order: list[str] = []

        while queue:
            v = queue.popleft()
            order.append(v)
            for neighbour, _ in sorted(self._adj[v]):
                in_degree[neighbour] -= 1
                if in_degree[neighbour] == 0:
                    queue.append(neighbour)

        if len(order) != len(self._vertices):
            raise ValueError("Graph has a cycle — topological sort impossible")
        return order

    def connected_components(self) -> list[list[str]]:
        """Find all connected components using BFS."""
        visited: set[str] = set()
        components: list[list[str]] = []

        for v in sorted(self._vertices):
            if v not in visited:
                component = self.bfs(v)
                visited.update(component)
                components.append(component)

        return components


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=== Undirected Graph ===\n")

    g = Graph(directed=False)
    edges = [("A","B"), ("A","C"), ("B","D"), ("B","E"), ("C","F"), ("D","E")]
    for u, v in edges:
        g.add_edge(u, v)

    print("BFS from A:", g.bfs("A"))
    print("DFS from A:", g.dfs("A"))
    print("DFS iterative:", g.dfs_iterative("A"))
    print("Path A→E:", g.bfs_shortest_path("A", "E"))
    print("Has path A→F:", g.has_path("A", "F"))
    print("Has cycle:", g.has_cycle_undirected())

    print()
    print("=== Weighted Directed Graph — Dijkstra's ===\n")

    wg = Graph(directed=True)
    weighted_edges = [
        ("A","B",4), ("A","C",2), ("B","D",3), ("B","C",1),
        ("C","B",1), ("C","D",5), ("D","E",1), ("B","E",6)
    ]
    for u, v, w in weighted_edges:
        wg.add_edge(u, v, w)

    dist = wg.dijkstra("A")
    print("Shortest distances from A:")
    for v, d in sorted(dist.items()):
        print(f"  A → {v}: {d}")

    cost, path = wg.dijkstra_path("A", "E")
    print(f"\nShortest path A → E: {' → '.join(path)} (cost {cost})")

    print()
    print("=== DAG — Topological Sort ===\n")

    dag = Graph(directed=True)
    dag_edges = [
        ("compile","link"), ("compile","test"),
        ("lint","compile"), ("test","deploy"),
        ("link","deploy"), ("install","lint"),
        ("install","compile")
    ]
    for u, v in dag_edges:
        dag.add_edge(u, v)

    topo = dag.topological_sort()
    print("Build order:", " → ".join(topo))

    print()
    print("=== Connected Components ===\n")

    cg = Graph(directed=False)
    cg.add_edge("1", "2")
    cg.add_edge("1", "3")
    cg.add_edge("4", "5")
    cg.add_vertex("6")

    components = cg.connected_components()
    print("Components:")
    for i, comp in enumerate(components, 1):
        print(f"  Component {i}: {comp}")


# =============================================================================
# Exercise:
# 1. Implement Bellman-Ford algorithm that handles negative edge weights.
#    It should detect negative cycles (report them rather than looping forever).
#    Compare its O(V × E) complexity to Dijkstra's O((V+E) log V).
#
# 2. Implement has_cycle_directed(graph) using DFS with a "recursion stack"
#    set. A cycle exists if you reach a vertex that's already in the current
#    DFS path (not just visited in a previous DFS call).
#
# 3. Given a graph of courses and prerequisites, write can_finish(n, prereqs)
#    that returns True if all n courses can be completed (no circular prereqs).
#    This is topological sort on a directed graph — cycle detection on a DAG.
# =============================================================================
