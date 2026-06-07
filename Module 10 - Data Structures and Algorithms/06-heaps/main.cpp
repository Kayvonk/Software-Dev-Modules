/*
 * Lesson 06: Heaps and Priority Queues (C++)
 * Module 10 — Data Structures and Algorithms
 *
 * WHY HEAPS?
 *   A heap gives you O(log n) insert and O(log n) extract of the
 *   minimum (or maximum) element. Compare to:
 *     - Sorted array: O(n) insert, O(1) extract → insert is expensive
 *     - Unsorted array: O(1) insert, O(n) extract → extract is expensive
 *     - Heap: O(log n) for BOTH — the sweet spot for priority queues.
 *
 * ARRAY REPRESENTATION (complete binary tree):
 *   Parent of i  = (i - 1) / 2
 *   Left child   = 2 * i + 1
 *   Right child  = 2 * i + 2
 *
 * C++ STL: std::priority_queue is a MAX-heap by default.
 *   For a min-heap: priority_queue<int, vector<int>, greater<int>>
 */

#include <iostream>
#include <vector>
#include <queue>
#include <functional>   /* greater<T> */
#include <algorithm>    /* swap */
#include <stdexcept>
#include <string>
#include <cassert>
using namespace std;


/* =========================================================================
 * MAX-HEAP — built from scratch using a vector
 * ========================================================================= */

class MaxHeap {
    vector<int> m_data;

    static int parent(int i) { return (i - 1) / 2; }
    static int left  (int i) { return 2 * i + 1;   }
    static int right (int i) { return 2 * i + 2;   }

    /* Sift UP: newly inserted element moves up until heap property holds */
    void sift_up(int i) {
        while (i > 0) {
            int p = parent(i);
            if (m_data[i] > m_data[p]) {
                swap(m_data[i], m_data[p]);
                i = p;
            } else {
                break;
            }
        }
    }

    /* Sift DOWN: element placed at root moves down to its correct position */
    void sift_down(int i) {
        int n = (int)m_data.size();
        while (true) {
            int largest = i;
            int l = left(i), r = right(i);
            if (l < n && m_data[l] > m_data[largest]) largest = l;
            if (r < n && m_data[r] > m_data[largest]) largest = r;
            if (largest == i) break;
            swap(m_data[i], m_data[largest]);
            i = largest;
        }
    }

public:
    MaxHeap() = default;

    /* Build from an existing vector. O(n) — not O(n log n)! */
    explicit MaxHeap(vector<int> arr) : m_data(move(arr)) {
        /* Start from the last non-leaf and sift down.
         * Leaves don't need sifting — that's half the nodes saved. */
        int n = (int)m_data.size();
        for (int i = (n - 2) / 2; i >= 0; i--) {
            sift_down(i);
        }
    }

    /* Insert: append, then sift up. O(log n) */
    void insert(int val) {
        m_data.push_back(val);
        sift_up((int)m_data.size() - 1);
    }

    /* Extract max: swap root with last, pop last, sift down. O(log n) */
    int extract_max() {
        if (m_data.empty()) throw underflow_error("extract from empty heap");
        swap(m_data[0], m_data.back());
        int max_val = m_data.back();
        m_data.pop_back();
        if (!m_data.empty()) sift_down(0);
        return max_val;
    }

    int  peek()  const {
        if (m_data.empty()) throw underflow_error("peek at empty heap");
        return m_data[0];
    }

    bool empty() const { return m_data.empty(); }
    int  size()  const { return (int)m_data.size(); }

    /* Heap sort: extract all elements (descending from max-heap) */
    vector<int> sorted_descending() {
        MaxHeap copy = *this;
        vector<int> result;
        result.reserve(copy.size());
        while (!copy.empty()) result.push_back(copy.extract_max());
        return result;   /* largest first */
    }

    void print() const {
        cout << "[";
        for (int i = 0; i < (int)m_data.size(); i++) {
            if (i) cout << ", ";
            cout << m_data[i];
        }
        cout << "]";
    }
};


/* =========================================================================
 * PRIORITY QUEUE using STL
 * ========================================================================= */

struct Task {
    int         priority;   /* lower number = higher urgency */
    string      name;

    /* For the priority_queue we want MIN priority number = highest urgency.
     * STL priority_queue is a MAX-heap, so we invert the comparison. */
    bool operator<(const Task &o) const {
        return priority > o.priority;   /* flip: higher priority number = "less" */
    }
};

void demo_task_queue() {
    cout << "=== Task Priority Queue ===\n";

    priority_queue<Task> pq;
    pq.push({3, "Write tests"});
    pq.push({1, "Fix critical bug"});
    pq.push({5, "Update docs"});
    pq.push({1, "Security patch"});
    pq.push({2, "Code review"});

    cout << "Processing tasks by urgency:\n";
    while (!pq.empty()) {
        Task t = pq.top(); pq.pop();
        cout << "  [" << t.priority << "] " << t.name << '\n';
    }
    cout << '\n';
}


/* =========================================================================
 * STL priority_queue PATTERNS
 * ========================================================================= */

void demo_stl_heaps() {
    cout << "=== STL priority_queue ===\n";

    /* MAX-heap (default) */
    priority_queue<int> max_pq;
    for (int v : {5, 2, 8, 1, 9, 3}) max_pq.push(v);
    cout << "Max-heap top: " << max_pq.top() << "\n";

    /* MIN-heap — use greater<int> comparator */
    priority_queue<int, vector<int>, greater<int>> min_pq;
    for (int v : {5, 2, 8, 1, 9, 3}) min_pq.push(v);
    cout << "Min-heap top: " << min_pq.top() << "\n";

    /* Pop all from min-heap (sorted ascending) */
    cout << "Min-heap sorted: ";
    while (!min_pq.empty()) {
        cout << min_pq.top() << ' ';
        min_pq.pop();
    }
    cout << "\n\n";
}


/* =========================================================================
 * CLASSIC PROBLEMS
 * ========================================================================= */

/* Kth largest element — O(n log k) with a size-k min-heap */
int kth_largest(const vector<int> &nums, int k) {
    priority_queue<int, vector<int>, greater<int>> min_heap;
    for (int n : nums) {
        min_heap.push(n);
        if ((int)min_heap.size() > k) min_heap.pop();   /* evict smallest */
    }
    return min_heap.top();   /* kth largest */
}

/* Merge k sorted arrays — O(n log k) */
vector<int> merge_sorted(const vector<vector<int>> &lists) {
    using T = tuple<int, int, int>;   /* value, list_idx, elem_idx */
    priority_queue<T, vector<T>, greater<T>> min_heap;

    for (int i = 0; i < (int)lists.size(); i++) {
        if (!lists[i].empty())
            min_heap.push({lists[i][0], i, 0});
    }

    vector<int> result;
    while (!min_heap.empty()) {
        auto [val, li, ei] = min_heap.top(); min_heap.pop();
        result.push_back(val);
        if (ei + 1 < (int)lists[li].size())
            min_heap.push({lists[li][ei + 1], li, ei + 1});
    }
    return result;
}

/* Heap sort — in-place O(n log n), O(1) extra space */
void heap_sort(vector<int> &arr) {
    int n = (int)arr.size();

    /* Build max-heap */
    auto sift = [&](int i, int size) {
        while (true) {
            int largest = i, l = 2*i+1, r = 2*i+2;
            if (l < size && arr[l] > arr[largest]) largest = l;
            if (r < size && arr[r] > arr[largest]) largest = r;
            if (largest == i) break;
            swap(arr[i], arr[largest]);
            i = largest;
        }
    };

    for (int i = (n - 2) / 2; i >= 0; i--) sift(i, n);

    /* Extract max to the back, shrink heap region */
    for (int end = n - 1; end > 0; end--) {
        swap(arr[0], arr[end]);
        sift(0, end);
    }
}


/* =========================================================================
 * MAIN
 * ========================================================================= */

int main()
{
    cout << "=== MaxHeap Demo ===\n";

    MaxHeap h;
    for (int v : {3, 1, 4, 1, 5, 9, 2, 6}) {
        h.insert(v);
        cout << "  insert " << v << " → ";
        h.print();
        cout << '\n';
    }

    cout << "\nPeek (max): " << h.peek() << '\n';
    cout << "Extract max: " << h.extract_max() << '\n';
    cout << "After extract: ";
    h.print();
    cout << "\n\n";

    cout << "--- heapify (O(n) build) ---\n";
    MaxHeap built({3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5});
    cout << "Heap: "; built.print(); cout << "\n\n";

    cout << "--- Heap Sort (descending from max-heap) ---\n";
    MaxHeap hs({64, 34, 25, 12, 22, 11, 90});
    auto desc = hs.sorted_descending();
    cout << "Sorted (desc): ";
    for (int v : desc) cout << v << ' ';
    cout << '\n';

    vector<int> asc = {64, 34, 25, 12, 22, 11, 90};
    heap_sort(asc);
    cout << "Sorted (asc):  ";
    for (int v : asc) cout << v << ' ';
    cout << "\n\n";

    demo_stl_heaps();
    demo_task_queue();

    cout << "=== kth Largest ===\n";
    vector<int> nums = {3, 2, 1, 5, 6, 4};
    cout << "  2nd largest of {3,2,1,5,6,4}: " << kth_largest(nums, 2) << "\n\n";

    cout << "=== Merge Sorted Lists ===\n";
    vector<vector<int>> lists = {{1,4,7}, {2,5,8}, {3,6,9}};
    auto merged = merge_sorted(lists);
    cout << "  Merged: ";
    for (int v : merged) cout << v << ' ';
    cout << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Implement a MedianFinder class:
 *      void add_num(int n)
 *      double find_median() — O(1)
 *    Use two heaps: a max-heap for the lower half, min-heap for upper half.
 *    Keep them balanced (size difference <= 1).
 *
 * 2. Given a list of (start, end) meeting intervals, find the minimum number
 *    of conference rooms needed. Use a min-heap of end times.
 *
 * 3. Implement a "sliding window maximum" function: given an array and window
 *    size k, return the maximum in each window of size k. Can you do O(n)?
 *    (Hint: deque approach, but a heap also works in O(n log n).)
 */
