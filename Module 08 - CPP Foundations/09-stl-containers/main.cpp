/*
 * Lesson 09: STL Containers
 * Module 08 — C++ Foundations
 *
 * The Standard Template Library (STL) provides a collection of generic
 * container classes, each optimized for different access patterns.
 *
 * CHOOSING THE RIGHT CONTAINER:
 *   vector<T>       — dynamic array; fast random access; O(1) push_back
 *   list<T>         — doubly-linked list; fast insert/delete anywhere; O(n) access
 *   deque<T>        — double-ended queue; fast push/pop front and back
 *   set<T>          — sorted unique elements; O(log n) find/insert
 *   map<K,V>        — sorted key→value pairs; O(log n) lookup
 *   unordered_set<T>— hash set; O(1) average find/insert
 *   unordered_map<K,V>— hash map; O(1) average lookup
 *   stack<T>        — LIFO adapter (uses deque by default)
 *   queue<T>        — FIFO adapter (uses deque by default)
 *   priority_queue<T>— max-heap; O(log n) push; O(1) top
 */

#include <iostream>
#include <string>
#include <vector>
#include <list>
#include <deque>
#include <set>
#include <map>
#include <unordered_map>
#include <stack>
#include <queue>
using namespace std;

/* =========================================================================
 * VECTOR<T> — the workhorse container
 * Use when: you need a resizable array with fast random access
 * ========================================================================= */
void demo_vector()
{
    cout << "=== vector<T> ===\n";

    vector<int> v = {3, 1, 4, 1, 5, 9, 2, 6};

    /* Access */
    cout << "v[0]   = " << v[0]     << " (unchecked — no bounds check)\n";
    cout << "v.at(2)= " << v.at(2)  << " (checked — throws if out of range)\n";
    cout << "front  = " << v.front()<< ", back = " << v.back() << '\n';
    cout << "size   = " << v.size() << ", capacity = " << v.capacity() << '\n';

    /* Modification */
    v.push_back(5);       /* add to end: O(1) amortized */
    v.pop_back();         /* remove from end: O(1) */
    v.insert(v.begin() + 2, 99);   /* insert at position: O(n) */
    v.erase(v.begin());             /* remove first: O(n) */

    /* Reserve capacity to avoid repeated reallocations */
    vector<int> big;
    big.reserve(1000);    /* allocate space for 1000 elements now */
    for (int i = 0; i < 1000; i++) big.push_back(i);
    cout << "big: size=" << big.size() << " capacity=" << big.capacity() << '\n';

    /* Iteration */
    cout << "v: ";
    for (const int &x : v) cout << x << ' ';
    cout << '\n';

    /* 2D vector (vector of vectors) */
    vector<vector<int>> matrix = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
    cout << "matrix[1][2] = " << matrix[1][2] << '\n';
    cout << '\n';
}

/* =========================================================================
 * MAP<K,V> — sorted key-value store
 * Use when: you need to look up values by key; O(log n) operations
 * ========================================================================= */
void demo_map()
{
    cout << "=== map<K,V> ===\n";

    map<string, int> word_count;

    /* Insert with [] — creates entry with default value (0 for int) if missing */
    word_count["hello"]++;
    word_count["world"]++;
    word_count["hello"]++;
    word_count["cpp"]++;

    /* Iterate — in sorted key order (alphabetical for strings) */
    cout << "Word counts (sorted by key):\n";
    for (const auto &[word, count] : word_count) {  /* structured binding (C++17) */
        cout << "  " << word << ": " << count << '\n';
    }

    /* Lookup */
    if (word_count.count("hello") > 0) {
        cout << "hello appears " << word_count.at("hello") << " times\n";
    }

    /* find() returns an iterator — check against end() */
    auto it = word_count.find("world");
    if (it != word_count.end()) {
        cout << "Found: " << it->first << " = " << it->second << '\n';
    }

    /* [] with non-existent key CREATES the entry (often a bug!) */
    /* Use .at() for read-only access with bounds checking, or .find() */
    cout << '\n';
}

/* =========================================================================
 * SET<T> — sorted unique elements
 * Use when: you need uniqueness guarantees and sorted order
 * ========================================================================= */
void demo_set()
{
    cout << "=== set<T> ===\n";

    set<int> s = {5, 2, 8, 1, 5, 3, 2};   /* duplicates ignored! */
    cout << "Set (sorted, unique): ";
    for (int x : s) cout << x << ' ';
    cout << '\n';
    cout << "Size: " << s.size() << " (6 inputs, duplicates removed)\n";

    s.insert(99);
    s.erase(2);

    cout << "Contains 5?  " << boolalpha << (s.count(5) > 0)  << '\n';
    cout << "Contains 2?  " << (s.count(2) > 0) << '\n';

    /* Lower bound / upper bound for range searches */
    auto lb = s.lower_bound(3);   /* first element >= 3 */
    cout << "First element >= 3: " << *lb << '\n';
    cout << '\n';
}

/* =========================================================================
 * UNORDERED_MAP<K,V> — hash map
 * Use when: O(1) average lookup is needed and order doesn't matter
 * ========================================================================= */
void demo_unordered_map()
{
    cout << "=== unordered_map<K,V> ===\n";

    unordered_map<string, string> capitals = {
        {"France",  "Paris"},
        {"Japan",   "Tokyo"},
        {"Brazil",  "Brasília"},
        {"USA",     "Washington D.C."}
    };

    /* O(1) average lookup */
    string country = "Japan";
    if (capitals.count(country)) {
        cout << "Capital of " << country << ": " << capitals[country] << '\n';
    }

    /* Iteration order is NOT guaranteed (it's hash-based) */
    cout << "All capitals (unordered):\n";
    for (const auto &[country, capital] : capitals) {
        cout << "  " << country << " → " << capital << '\n';
    }
    cout << '\n';
}

/* =========================================================================
 * STACK, QUEUE, PRIORITY_QUEUE — adapter containers
 * ========================================================================= */
void demo_adapters()
{
    cout << "=== stack, queue, priority_queue ===\n";

    /* Stack — LIFO (Last In, First Out) */
    stack<int> stk;
    for (int i = 1; i <= 5; i++) stk.push(i * 10);
    cout << "Stack (LIFO, top→bottom): ";
    while (!stk.empty()) {
        cout << stk.top() << ' ';
        stk.pop();
    }
    cout << '\n';

    /* Queue — FIFO (First In, First Out) */
    queue<string> q;
    q.push("first");
    q.push("second");
    q.push("third");
    cout << "Queue (FIFO, front→back): ";
    while (!q.empty()) {
        cout << q.front() << ' ';
        q.pop();
    }
    cout << '\n';

    /* Priority Queue — max-heap by default */
    priority_queue<int> pq;
    pq.push(30);
    pq.push(10);
    pq.push(50);
    pq.push(20);
    cout << "Priority queue (max first): ";
    while (!pq.empty()) {
        cout << pq.top() << ' ';   /* always the maximum */
        pq.pop();
    }
    cout << '\n';

    /* Min-heap using greater<int> */
    priority_queue<int, vector<int>, greater<int>> min_pq;
    min_pq.push(30); min_pq.push(10); min_pq.push(50); min_pq.push(20);
    cout << "Min priority queue: ";
    while (!min_pq.empty()) {
        cout << min_pq.top() << ' ';
        min_pq.pop();
    }
    cout << '\n';
}

/* =========================================================================
 * LIST<T> — doubly-linked list
 * Use when: frequent insert/delete in the middle; no random access
 * ========================================================================= */
void demo_list()
{
    cout << "\n=== list<T> ===\n";

    list<int> lst = {1, 2, 3, 4, 5};

    /* O(1) insert anywhere once you have the iterator */
    auto it = lst.begin();
    advance(it, 2);       /* O(n) to find position — but the insert is O(1) */
    lst.insert(it, 99);

    cout << "List after insert(99) at position 2: ";
    for (int x : lst) cout << x << ' ';
    cout << '\n';

    lst.remove(3);   /* remove ALL elements with value 3 */
    lst.sort();      /* list has its own sort — std::sort doesn't work */
    lst.unique();    /* remove consecutive duplicates */

    cout << "After remove(3), sort, unique: ";
    for (int x : lst) cout << x << ' ';
    cout << '\n';
}

int main()
{
    demo_vector();
    demo_map();
    demo_set();
    demo_unordered_map();
    demo_adapters();
    demo_list();
    return 0;
}

/*
 * Exercise:
 * 1. Write a function that reads words from a string and uses a map<string,int>
 *    to count the frequency of each word. Print the top 3 most frequent words.
 *
 * 2. Implement a simple "to-do list" using a vector<string>.
 *    Add tasks, remove a task by value, list all tasks, mark one as done
 *    (move it from a "pending" vector to a "done" vector).
 *
 * 3. Use a set<int> to find all duplicate values in a vector<int>.
 *    For each element: if it's already in the set, it's a duplicate.
 *    Collect duplicates in a separate set.
 *
 * 4. Implement a simple cache using unordered_map<string, string> with a
 *    maximum size of 3 entries (when full, remove the oldest entry).
 *    Hint: use a separate queue<string> to track insertion order.
 */
