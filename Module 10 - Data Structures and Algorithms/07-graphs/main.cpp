/*
 * Lesson 07: Graphs (C++)
 * Module 10 — Data Structures and Algorithms
 *
 * WHY GRAPHS?
 *   Almost every real-world system is a graph: social networks, road maps,
 *   dependency systems (Make/CMake), the web (pages + links), circuit boards.
 *   Understanding graph algorithms means understanding the backbone of modern
 *   software infrastructure.
 *
 * REPRESENTATION:
 *   Adjacency list  — vector<vector<pair<int,double>>> or unordered_map
 *                     O(V + E) space — use for SPARSE graphs
 *   Adjacency matrix — vector<vector<double>>
 *                      O(V²) space — use for DENSE graphs or O(1) edge queries
 *
 * We use string-keyed adjacency lists here (via unordered_map) for readability.
 */

#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <queue>
#include <stack>
#include <algorithm>
#include <limits>
#include <optional>
#include <functional>
using namespace std;

static const double INF = numeric_limits<double>::infinity();

/* =========================================================================
 * GRAPH — adjacency list, supports directed or undirected, weighted edges
 * ========================================================================= */

class Graph {
    using AdjList = unordered_map<string, vector<pair<string, double>>>;

    AdjList          m_adj;
    unordered_set<string> m_vertices;
    bool             m_directed;

public:
    explicit Graph(bool directed = false) : m_directed(directed) {}

    void add_vertex(const string &v) {
        m_vertices.insert(v);
        if (!m_adj.count(v)) m_adj[v] = {};
    }

    void add_edge(const string &u, const string &v, double w = 1.0) {
        m_vertices.insert(u);
        m_vertices.insert(v);
        m_adj[u].push_back({v, w});
        if (!m_directed) m_adj[v].push_back({u, w});
        if (!m_adj.count(v)) m_adj[v] = {};   /* ensure v has an entry */
    }

    vector<string> vertices() const {
        vector<string> vs(m_vertices.begin(), m_vertices.end());
        sort(vs.begin(), vs.end());
        return vs;
    }

    const vector<pair<string,double>>& neighbours(const string &v) const {
        static const vector<pair<string,double>> empty;
        auto it = m_adj.find(v);
        return it != m_adj.end() ? it->second : empty;
    }

    /* -----------------------------------------------------------------------
     * BFS — shortest path (hop count) in unweighted graph
     * --------------------------------------------------------------------- */
    vector<string> bfs(const string &start) const {
        if (!m_vertices.count(start)) return {};

        unordered_set<string> visited;
        queue<string> q;
        vector<string> order;

        visited.insert(start);
        q.push(start);

        while (!q.empty()) {
            string v = q.front(); q.pop();
            order.push_back(v);

            /* Sort neighbours for deterministic output */
            auto nbrs = m_adj.at(v);
            sort(nbrs.begin(), nbrs.end());

            for (auto &[nb, _] : nbrs) {
                if (!visited.count(nb)) {
                    visited.insert(nb);
                    q.push(nb);
                }
            }
        }
        return order;
    }

    optional<vector<string>> bfs_shortest_path(const string &start,
                                                const string &end) const {
        if (!m_vertices.count(start) || !m_vertices.count(end))
            return nullopt;
        if (start == end) return vector<string>{start};

        unordered_set<string> visited{start};
        unordered_map<string, string> parent{{start, ""}};
        queue<string> q;
        q.push(start);

        while (!q.empty()) {
            string v = q.front(); q.pop();
            if (v == end) {
                vector<string> path;
                for (string cur = end; !cur.empty(); cur = parent[cur])
                    path.push_back(cur);
                reverse(path.begin(), path.end());
                return path;
            }
            for (auto &[nb, _] : m_adj.at(v)) {
                if (!visited.count(nb)) {
                    visited.insert(nb);
                    parent[nb] = v;
                    q.push(nb);
                }
            }
        }
        return nullopt;
    }

    /* -----------------------------------------------------------------------
     * DFS — recursive
     * --------------------------------------------------------------------- */
    vector<string> dfs(const string &start) const {
        unordered_set<string> visited;
        vector<string> order;

        function<void(const string&)> _dfs = [&](const string &v) {
            visited.insert(v);
            order.push_back(v);
            auto nbrs = m_adj.at(v);
            sort(nbrs.begin(), nbrs.end());
            for (auto &[nb, _] : nbrs) {
                if (!visited.count(nb)) _dfs(nb);
            }
        };

        _dfs(start);
        return order;
    }

    /* -----------------------------------------------------------------------
     * DIJKSTRA'S — shortest weighted path (non-negative weights)
     * O((V + E) log V)
     * --------------------------------------------------------------------- */
    unordered_map<string, double> dijkstra(const string &start) const {
        unordered_map<string, double> dist;
        for (auto &v : m_vertices) dist[v] = INF;
        dist[start] = 0.0;

        /* Min-heap: (distance, vertex) */
        using PD = pair<double, string>;
        priority_queue<PD, vector<PD>, greater<PD>> heap;
        heap.push({0.0, start});

        while (!heap.empty()) {
            auto [d, v] = heap.top(); heap.pop();
            if (d > dist[v]) continue;   /* stale — already processed */

            for (auto &[nb, w] : m_adj.at(v)) {
                double nd = dist[v] + w;
                if (nd < dist[nb]) {
                    dist[nb] = nd;
                    heap.push({nd, nb});
                }
            }
        }
        return dist;
    }

    pair<double, vector<string>> dijkstra_path(const string &start,
                                               const string &end) const {
        unordered_map<string, double> dist;
        unordered_map<string, string> parent;
        for (auto &v : m_vertices) dist[v] = INF;
        dist[start] = 0.0;
        parent[start] = "";

        using PD = pair<double, string>;
        priority_queue<PD, vector<PD>, greater<PD>> heap;
        heap.push({0.0, start});

        while (!heap.empty()) {
            auto [d, v] = heap.top(); heap.pop();
            if (d > dist[v]) continue;
            if (v == end) break;

            for (auto &[nb, w] : m_adj.at(v)) {
                double nd = dist[v] + w;
                if (nd < dist[nb]) {
                    dist[nb] = nd;
                    parent[nb] = v;
                    heap.push({nd, nb});
                }
            }
        }

        if (dist[end] == INF) return {INF, {}};

        vector<string> path;
        for (string cur = end; !cur.empty(); cur = parent[cur])
            path.push_back(cur);
        reverse(path.begin(), path.end());
        return {dist[end], path};
    }

    /* -----------------------------------------------------------------------
     * TOPOLOGICAL SORT (Kahn's algorithm) — directed acyclic graphs only
     * --------------------------------------------------------------------- */
    vector<string> topological_sort() const {
        if (!m_directed) throw runtime_error("requires directed graph");

        unordered_map<string, int> in_degree;
        for (auto &v : m_vertices) in_degree[v] = 0;
        for (auto &v : m_vertices)
            for (auto &[nb, _] : m_adj.at(v))
                in_degree[nb]++;

        /* Use a sorted queue for deterministic output */
        queue<string> q;
        {
            vector<string> zero_in;
            for (auto &[v, d] : in_degree)
                if (d == 0) zero_in.push_back(v);
            sort(zero_in.begin(), zero_in.end());
            for (auto &v : zero_in) q.push(v);
        }

        vector<string> order;
        while (!q.empty()) {
            string v = q.front(); q.pop();
            order.push_back(v);

            auto nbrs = m_adj.at(v);
            sort(nbrs.begin(), nbrs.end());
            for (auto &[nb, _] : nbrs) {
                if (--in_degree[nb] == 0) q.push(nb);
            }
        }

        if ((int)order.size() != (int)m_vertices.size())
            throw runtime_error("cycle detected — topological sort impossible");

        return order;
    }

    /* -----------------------------------------------------------------------
     * CONNECTED COMPONENTS — for undirected graphs
     * --------------------------------------------------------------------- */
    vector<vector<string>> connected_components() const {
        unordered_set<string> visited;
        vector<vector<string>> result;

        for (auto &v : vertices()) {
            if (!visited.count(v)) {
                auto comp = bfs(v);
                for (auto &u : comp) visited.insert(u);
                result.push_back(comp);
            }
        }
        return result;
    }
};


/* =========================================================================
 * MAIN
 * ========================================================================= */

int main()
{
    /* --- Undirected Graph --- */
    cout << "=== Undirected Graph ===\n";
    Graph g(false);
    for (auto &[u, v] : vector<pair<string,string>>{
            {"A","B"},{"A","C"},{"B","D"},{"B","E"},{"C","F"},{"D","E"}}) {
        g.add_edge(u, v);
    }

    auto bfs_order = g.bfs("A");
    cout << "BFS from A: ";
    for (auto &v : bfs_order) cout << v << ' ';
    cout << '\n';

    auto dfs_order = g.dfs("A");
    cout << "DFS from A: ";
    for (auto &v : dfs_order) cout << v << ' ';
    cout << '\n';

    if (auto path = g.bfs_shortest_path("A", "E")) {
        cout << "Shortest path A→E: ";
        for (auto &v : *path) cout << v << ' ';
        cout << '\n';
    }

    /* --- Weighted Directed Graph: Dijkstra's --- */
    cout << "\n=== Dijkstra's Shortest Path ===\n";
    Graph wg(true);
    for (auto &[u,v,w] : vector<tuple<string,string,double>>{
            {"A","B",4},{"A","C",2},{"B","D",3},{"B","C",1},
            {"C","B",1},{"C","D",5},{"D","E",1},{"B","E",6}}) {
        wg.add_edge(u, v, w);
    }

    auto dist = wg.dijkstra("A");
    cout << "Distances from A:\n";
    for (auto &v : wg.vertices()) {
        cout << "  A → " << v << ": " << dist[v] << '\n';
    }

    auto [cost, path] = wg.dijkstra_path("A", "E");
    cout << "Shortest path A→E: ";
    for (size_t i = 0; i < path.size(); i++) {
        if (i) cout << " → ";
        cout << path[i];
    }
    cout << "  (cost " << cost << ")\n";

    /* --- Topological Sort --- */
    cout << "\n=== Topological Sort (DAG) ===\n";
    Graph dag(true);
    for (auto &[u,v] : vector<pair<string,string>>{
            {"install","lint"},{"install","compile"},{"lint","compile"},
            {"compile","link"},{"compile","test"},{"link","deploy"},
            {"test","deploy"}}) {
        dag.add_edge(u, v);
    }

    auto topo = dag.topological_sort();
    cout << "Build order: ";
    for (size_t i = 0; i < topo.size(); i++) {
        if (i) cout << " → ";
        cout << topo[i];
    }
    cout << '\n';

    /* --- Connected Components --- */
    cout << "\n=== Connected Components ===\n";
    Graph cg(false);
    cg.add_edge("1","2"); cg.add_edge("1","3");
    cg.add_edge("4","5"); cg.add_vertex("6");

    auto comps = cg.connected_components();
    for (size_t i = 0; i < comps.size(); i++) {
        cout << "  Component " << i+1 << ": ";
        for (auto &v : comps[i]) cout << v << ' ';
        cout << '\n';
    }

    return 0;
}

/*
 * Exercise:
 * 1. Implement Bellman-Ford in the Graph class.
 *    It should handle negative edge weights and detect negative cycles.
 *    Compare complexity O(V×E) vs Dijkstra's O((V+E) log V).
 *
 * 2. Implement has_cycle_directed() using DFS with a "colour" approach:
 *    WHITE (unvisited), GRAY (in current path), BLACK (fully explored).
 *    A back edge to a GRAY node indicates a cycle.
 *
 * 3. Implement Prim's or Kruskal's algorithm to find the Minimum Spanning
 *    Tree of an undirected weighted graph. Which runs faster on dense
 *    graphs? Which on sparse graphs?
 */
