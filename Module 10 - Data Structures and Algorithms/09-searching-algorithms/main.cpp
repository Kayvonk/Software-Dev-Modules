/*
 * Lesson 09: Searching Algorithms (C++)
 * Module 10 — Data Structures and Algorithms
 *
 * Searching is about efficiently locating a value in a collection.
 * The right algorithm depends on whether the data is sorted:
 *
 *   Unsorted data: linear search O(n) — no choice
 *   Sorted data:   binary search O(log n) — use this
 *   Sorted + near start: exponential search O(log n)
 *
 * C++ STL search functions:
 *   std::find            — linear, O(n), any iterator range
 *   std::binary_search   — O(log n), returns bool (exists?)
 *   std::lower_bound     — O(log n), returns iterator to first >= target
 *   std::upper_bound     — O(log n), returns iterator to first > target
 *   std::equal_range     — O(log n), returns [lower_bound, upper_bound)
 *   std::search          — pattern search in sequence
 */

#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>     /* iota */
#include <cmath>       /* sqrt */
#include <cassert>
#include <string>
#include <optional>
using namespace std;


/* =========================================================================
 * LINEAR SEARCH — O(n)
 * ========================================================================= */
int linear_search(const vector<int> &arr, int target) {
    for (int i = 0; i < (int)arr.size(); i++) {
        if (arr[i] == target) return i;
    }
    return -1;
}


/* =========================================================================
 * BINARY SEARCH — O(log n), requires sorted array
 * ========================================================================= */
int binary_search_impl(const vector<int> &arr, int target) {
    int lo = 0, hi = (int)arr.size() - 1;

    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;   /* avoids overflow vs (lo+hi)/2 */
        if      (arr[mid] == target) return mid;
        else if (arr[mid] <  target) lo = mid + 1;
        else                         hi = mid - 1;
    }
    return -1;
}

/* Leftmost occurrence — returns first index where arr[i] == target */
int binary_search_left(const vector<int> &arr, int target) {
    int lo = 0, hi = (int)arr.size() - 1, result = -1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (arr[mid] == target) { result = mid; hi = mid - 1; } /* go left */
        else if (arr[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return result;
}

/* Rightmost occurrence */
int binary_search_right(const vector<int> &arr, int target) {
    int lo = 0, hi = (int)arr.size() - 1, result = -1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (arr[mid] == target) { result = mid; lo = mid + 1; } /* go right */
        else if (arr[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return result;
}

int count_occurrences(const vector<int> &arr, int target) {
    int left  = binary_search_left(arr, target);
    if (left == -1) return 0;
    int right = binary_search_right(arr, target);
    return right - left + 1;
}


/* =========================================================================
 * BINARY SEARCH ON THE ANSWER — a powerful generalization
 * ========================================================================= */

/* Integer square root: largest k s.t. k*k <= n */
int isqrt(long long n) {
    if (n <= 0) return 0;
    long long lo = 1, hi = n, result = 0;
    while (lo <= hi) {
        long long mid = lo + (hi - lo) / 2;
        if (mid <= n / mid) {   /* mid*mid <= n without overflow */
            result = mid;
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return (int)result;
}

/* Minimum ship capacity to ship all weights within 'days' days */
int min_ship_capacity(const vector<int> &weights, int days) {
    auto can_ship = [&](int cap) {
        int days_used = 1, load = 0;
        for (int w : weights) {
            if (w > cap) return false;
            if (load + w > cap) { days_used++; load = 0; }
            load += w;
        }
        return days_used <= days;
    };

    int lo = *max_element(weights.begin(), weights.end());
    int hi = 0; for (int w : weights) hi += w;
    int result = hi;

    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (can_ship(mid)) { result = mid; hi = mid - 1; }
        else lo = mid + 1;
    }
    return result;
}

/* Search in rotated sorted array: e.g. [4,5,6,7,0,1,2] */
int search_rotated(const vector<int> &arr, int target) {
    /*
     * Even after rotation, ONE of the two halves is always sorted.
     * Determine which half is sorted, check if target is in it, recurse.
     */
    int lo = 0, hi = (int)arr.size() - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (arr[mid] == target) return mid;

        if (arr[lo] <= arr[mid]) {           /* left half is sorted */
            if (arr[lo] <= target && target < arr[mid])
                hi = mid - 1;               /* target in left half */
            else
                lo = mid + 1;
        } else {                             /* right half is sorted */
            if (arr[mid] < target && target <= arr[hi])
                lo = mid + 1;               /* target in right half */
            else
                hi = mid - 1;
        }
    }
    return -1;
}


/* =========================================================================
 * JUMP SEARCH — O(√n)
 * ========================================================================= */
int jump_search(const vector<int> &arr, int target) {
    int n    = (int)arr.size();
    int step = (int)sqrt((double)n);
    int prev = 0;

    while (prev < n && arr[min(step, n) - 1] < target) {
        prev = step;
        step += (int)sqrt((double)n);
        if (prev >= n) return -1;
    }

    for (int i = prev; i < min(step, n); i++) {
        if (arr[i] == target) return i;
        if (arr[i] > target)  return -1;
    }
    return -1;
}


/* =========================================================================
 * EXPONENTIAL SEARCH — O(log n), good for unbounded sequences
 * ========================================================================= */
int exponential_search(const vector<int> &arr, int target) {
    int n = (int)arr.size();
    if (n == 0) return -1;
    if (arr[0] == target) return 0;

    int i = 1;
    while (i < n && arr[i] < target) i *= 2;

    int lo = i / 2, hi = min(i, n - 1);
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if      (arr[mid] == target) return mid;
        else if (arr[mid] < target)  lo = mid + 1;
        else                         hi = mid - 1;
    }
    return -1;
}


/* =========================================================================
 * STL SEARCH FUNCTIONS
 * ========================================================================= */
void demo_stl_search() {
    cout << "=== STL Search Functions ===\n\n";

    vector<int> v = {1, 3, 3, 5, 7, 7, 7, 9, 11};

    /* std::binary_search — O(log n), returns bool */
    cout << "binary_search(7): " << boolalpha << binary_search(v.begin(), v.end(), 7) << '\n';
    cout << "binary_search(6): " << binary_search(v.begin(), v.end(), 6) << '\n';

    /* std::lower_bound — iterator to first element >= target */
    auto lb = lower_bound(v.begin(), v.end(), 7);
    cout << "\nlower_bound(7): index " << (lb - v.begin())
         << " (value " << *lb << ")\n";

    /* std::upper_bound — iterator to first element > target */
    auto ub = upper_bound(v.begin(), v.end(), 7);
    cout << "upper_bound(7): index " << (ub - v.begin()) << '\n';

    /* Count occurrences using lower/upper bound */
    cout << "Count of 7: " << (ub - lb) << '\n';

    /* std::equal_range — both bounds at once */
    auto [lo, hi] = equal_range(v.begin(), v.end(), 3);
    cout << "\nequal_range(3): [" << (lo-v.begin())
         << ", " << (hi-v.begin()) << ") → count " << (hi-lo) << '\n';

    /* std::find — linear search for unsorted data */
    vector<string> words = {"banana", "apple", "cherry"};
    auto it = find(words.begin(), words.end(), "apple");
    if (it != words.end())
        cout << "\nfound 'apple' at index " << (it - words.begin()) << '\n';

    /* std::find_if — linear search with predicate */
    auto it2 = find_if(v.begin(), v.end(), [](int x){ return x > 6; });
    cout << "first element > 6: " << *it2 << '\n';
}


/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    cout << "=== Searching Algorithms Demo ===\n\n";

    vector<int> arr = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20};
    cout << "Array: [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]\n\n";

    for (int target : {10, 7, 20, 1, 14}) {
        printf("target=%2d: linear=%2d  binary=%2d  exp=%2d  jump=%2d\n",
               target,
               linear_search(arr, target),
               binary_search_impl(arr, target),
               exponential_search(arr, target),
               jump_search(arr, target));
    }

    cout << "\n=== Leftmost / Rightmost ===\n\n";
    vector<int> dups = {1, 2, 2, 2, 3, 4, 4, 5};
    cout << "Array: [1,2,2,2,3,4,4,5]\n";
    cout << "Leftmost 2:  " << binary_search_left(dups, 2) << '\n';
    cout << "Rightmost 2: " << binary_search_right(dups, 2) << '\n';
    cout << "Count of 2:  " << count_occurrences(dups, 2) << '\n';

    cout << "\n=== Binary Search on the Answer ===\n\n";
    for (auto [n, exp] : vector<pair<int,int>>{{0,0},{1,1},{4,2},{8,2},{9,3},{25,5}}) {
        printf("  isqrt(%2d) = %d  (expected %d)\n", n, isqrt(n), exp);
    }

    vector<int> weights = {1,2,3,4,5,6,7,8,9,10};
    cout << "\nMin ship capacity (5 days): " << min_ship_capacity(weights, 5) << '\n';

    cout << "\n=== Rotated Array Search ===\n\n";
    vector<int> rotated = {4,5,6,7,0,1,2};
    cout << "Array: [4,5,6,7,0,1,2]\n";
    for (int t : {0, 4, 7, 3}) {
        cout << "  search(" << t << "): index " << search_rotated(rotated, t) << '\n';
    }

    cout << '\n';
    demo_stl_search();

    return 0;
}

/*
 * Exercise:
 * 1. Implement search_matrix(matrix, target): given an m×n matrix where
 *    each row is sorted and the first element of each row > last of previous,
 *    search in O(log(m*n)) by treating it as a flattened sorted array.
 *
 * 2. Implement find_peak_element(arr): find any i where arr[i] >= arr[i-1]
 *    and arr[i] >= arr[i+1]. Use binary search O(log n).
 *
 * 3. Implement kth_smallest_in_sorted_matrix(matrix, k): given an n×n
 *    matrix where rows and columns are sorted, find the kth smallest element.
 *    Use binary search on the value range with a counting predicate.
 */
