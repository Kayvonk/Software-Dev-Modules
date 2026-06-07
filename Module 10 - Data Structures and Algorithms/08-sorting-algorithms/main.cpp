/*
 * Lesson 08: Sorting Algorithms (C++)
 * Module 10 — Data Structures and Algorithms
 *
 * C++ std::sort uses IntroSort — a hybrid of:
 *   - Quicksort (fast average case)
 *   - Heapsort  (O(n log n) worst case guarantee)
 *   - Insertion sort (for small subarrays)
 *
 * std::stable_sort uses merge sort (stable, O(n log n) guaranteed).
 *
 * Understanding these from scratch reveals:
 *   - Why O(n log n) is optimal for comparison-based sorting
 *   - Trade-offs: in-place vs stable vs worst-case guarantee
 *   - Cache behaviour differences (quicksort > heapsort in practice)
 */

#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>    /* iota */
#include <random>
#include <chrono>
#include <string>
#include <functional>
using namespace std;

/* Timing helper */
using Clock = chrono::high_resolution_clock;
static double elapsed_ms(Clock::time_point t) {
    return chrono::duration<double, milli>(Clock::now() - t).count();
}

static void print_vec(const string &label, const vector<int> &v) {
    cout << label << ": [";
    for (size_t i = 0; i < v.size() && i < 15; i++) {
        if (i) cout << ", ";
        cout << v[i];
    }
    if (v.size() > 15) cout << "...";
    cout << "]\n";
}


/* =========================================================================
 * BUBBLE SORT — O(n²)
 * ========================================================================= */
void bubble_sort(vector<int> &arr) {
    int n = (int)arr.size();
    for (int i = 0; i < n; i++) {
        bool swapped = false;
        for (int j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j+1]) {
                swap(arr[j], arr[j+1]);
                swapped = true;
            }
        }
        if (!swapped) break;   /* early exit: already sorted */
    }
}


/* =========================================================================
 * SELECTION SORT — O(n²), O(n) swaps
 * ========================================================================= */
void selection_sort(vector<int> &arr) {
    int n = (int)arr.size();
    for (int i = 0; i < n - 1; i++) {
        int min_idx = i;
        for (int j = i + 1; j < n; j++) {
            if (arr[j] < arr[min_idx]) min_idx = j;
        }
        if (min_idx != i) swap(arr[i], arr[min_idx]);
    }
}


/* =========================================================================
 * INSERTION SORT — O(n²) worst, O(n) best
 * ========================================================================= */
void insertion_sort(vector<int> &arr, int lo = 0, int hi = -1) {
    if (hi == -1) hi = (int)arr.size() - 1;
    for (int i = lo + 1; i <= hi; i++) {
        int key = arr[i];
        int j = i - 1;
        while (j >= lo && arr[j] > key) {
            arr[j+1] = arr[j];
            j--;
        }
        arr[j+1] = key;
    }
}


/* =========================================================================
 * MERGE SORT — O(n log n), stable
 * ========================================================================= */
void merge(vector<int> &arr, int lo, int mid, int hi) {
    vector<int> tmp(hi - lo + 1);
    int i = lo, j = mid + 1, k = 0;
    while (i <= mid && j <= hi)
        tmp[k++] = (arr[i] <= arr[j]) ? arr[i++] : arr[j++];
    while (i <= mid) tmp[k++] = arr[i++];
    while (j <= hi)  tmp[k++] = arr[j++];
    for (int x = 0; x < k; x++) arr[lo + x] = tmp[x];
}

void merge_sort(vector<int> &arr, int lo, int hi) {
    if (lo >= hi) return;
    int mid = lo + (hi - lo) / 2;   /* avoids integer overflow vs (lo+hi)/2 */
    merge_sort(arr, lo, mid);
    merge_sort(arr, mid + 1, hi);
    merge(arr, lo, mid, hi);
}

void merge_sort(vector<int> &arr) {
    if (arr.size() > 1)
        merge_sort(arr, 0, (int)arr.size() - 1);
}


/* =========================================================================
 * QUICK SORT — O(n log n) average, O(n²) worst
 * ========================================================================= */

/* Lomuto partition with randomized pivot */
static mt19937 rng(42);

int partition(vector<int> &arr, int lo, int hi) {
    /* Randomize pivot to avoid worst case on sorted input */
    int rand_idx = uniform_int_distribution<int>(lo, hi)(rng);
    swap(arr[rand_idx], arr[hi]);

    int pivot = arr[hi];
    int i = lo - 1;
    for (int j = lo; j < hi; j++) {
        if (arr[j] <= pivot) {
            i++;
            swap(arr[i], arr[j]);
        }
    }
    swap(arr[i+1], arr[hi]);
    return i + 1;
}

void quick_sort(vector<int> &arr, int lo, int hi) {
    if (lo < hi) {
        int p = partition(arr, lo, hi);
        quick_sort(arr, lo, p - 1);
        quick_sort(arr, p + 1, hi);
    }
}

void quick_sort(vector<int> &arr) {
    if (arr.size() > 1)
        quick_sort(arr, 0, (int)arr.size() - 1);
}


/* =========================================================================
 * HEAP SORT — O(n log n), in-place, not stable
 * ========================================================================= */
void sift_down(vector<int> &arr, int i, int size) {
    while (true) {
        int largest = i, l = 2*i+1, r = 2*i+2;
        if (l < size && arr[l] > arr[largest]) largest = l;
        if (r < size && arr[r] > arr[largest]) largest = r;
        if (largest == i) break;
        swap(arr[i], arr[largest]);
        i = largest;
    }
}

void heap_sort(vector<int> &arr) {
    int n = (int)arr.size();
    for (int i = (n-2)/2; i >= 0; i--) sift_down(arr, i, n);   /* heapify O(n) */
    for (int end = n-1; end > 0; end--) {
        swap(arr[0], arr[end]);
        sift_down(arr, 0, end);
    }
}


/* =========================================================================
 * COUNTING SORT — O(n + k), non-comparison, integers only
 * ========================================================================= */
void counting_sort(vector<int> &arr, int max_val = -1) {
    if (arr.empty()) return;
    int k = (max_val >= 0) ? max_val : *max_element(arr.begin(), arr.end());
    vector<int> count(k + 1, 0);
    for (int x : arr) count[x]++;
    int idx = 0;
    for (int val = 0; val <= k; val++)
        while (count[val]-- > 0) arr[idx++] = val;
}


/* =========================================================================
 * INTROSORT — hybrid (what std::sort uses under the hood)
 * Quicksort normally, switch to heapsort when recursion depth exceeds 2 log n
 * ========================================================================= */
void introsort(vector<int> &arr, int lo, int hi, int depth_limit) {
    if (hi - lo < 16) {         /* insertion sort for small subarrays */
        insertion_sort(arr, lo, hi);
        return;
    }
    if (depth_limit == 0) {     /* depth exceeded — fall back to heapsort */
        /* mini heapsort on arr[lo..hi] */
        int size = hi - lo + 1;
        vector<int> sub(arr.begin()+lo, arr.begin()+hi+1);
        heap_sort(sub);
        for (int i = 0; i < size; i++) arr[lo+i] = sub[i];
        return;
    }
    int p = partition(arr, lo, hi);
    introsort(arr, lo, p-1, depth_limit - 1);
    introsort(arr, p+1, hi, depth_limit - 1);
}

void introsort(vector<int> &arr) {
    if (arr.size() < 2) return;
    int depth = 2 * (int)__lg(arr.size());   /* 2 * floor(log2(n)) */
    introsort(arr, 0, (int)arr.size()-1, depth);
}


/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    vector<int> sample = {64, 34, 25, 12, 22, 11, 90, 3, 50, 7};

    cout << "=== Sorting Algorithm Demos ===\n\n";
    print_vec("Input", sample);
    cout << '\n';

    auto run = [&](const string &name, auto fn) {
        auto v = sample;
        fn(v);
        print_vec(name, v);
    };

    run("Bubble Sort",    [](auto &v){ bubble_sort(v);    });
    run("Selection Sort", [](auto &v){ selection_sort(v); });
    run("Insertion Sort", [](auto &v){ insertion_sort(v); });
    run("Merge Sort",     [](auto &v){ merge_sort(v);     });
    run("Quick Sort",     [](auto &v){ quick_sort(v);     });
    run("Heap Sort",      [](auto &v){ heap_sort(v);      });
    run("Counting Sort",  [](auto &v){ counting_sort(v);  });
    run("IntroSort",      [](auto &v){ introsort(v);      });
    run("std::sort",      [](auto &v){ sort(v.begin(), v.end()); });

    /* --- Benchmark --- */
    cout << "\n=== Benchmark (n=50000 random integers) ===\n\n";

    vector<int> big(50000);
    iota(big.begin(), big.end(), 0);
    shuffle(big.begin(), big.end(), rng);

    auto bench = [&](const string &name, auto fn) {
        auto v = big;
        auto t = Clock::now();
        fn(v);
        printf("  %-20s %.2f ms\n", name.c_str(), elapsed_ms(t));
    };

    bench("Merge Sort",  [](auto &v){ merge_sort(v); });
    bench("Quick Sort",  [](auto &v){ quick_sort(v); });
    bench("Heap Sort",   [](auto &v){ heap_sort(v);  });
    bench("IntroSort",   [](auto &v){ introsort(v);  });
    bench("std::sort",   [](auto &v){ sort(v.begin(), v.end()); });

    /* --- STL sort features --- */
    cout << "\n=== STL Sort Features ===\n\n";

    vector<string> words = {"banana","apple","cherry","date","elderberry","fig"};
    sort(words.begin(), words.end());   /* lexicographic */
    cout << "Lexicographic: ";
    for (auto &w : words) cout << w << ' ';
    cout << '\n';

    sort(words.begin(), words.end(),
         [](const string &a, const string &b){ return a.size() < b.size(); });
    cout << "By length:     ";
    for (auto &w : words) cout << w << ' ';
    cout << '\n';

    /* stable_sort preserves relative order of equal elements */
    vector<pair<string,int>> people = {
        {"Alice",30}, {"Bob",25}, {"Carol",30}, {"Dave",25}
    };
    stable_sort(people.begin(), people.end(),
                [](const auto &a, const auto &b){ return a.second < b.second; });
    cout << "\nStable sort by age:\n";
    for (auto &[name, age] : people)
        cout << "  " << name << " (" << age << ")\n";

    /* partial_sort — only sort the first k elements O(n log k) */
    vector<int> nums = {5,3,8,1,9,2,7,4,6};
    partial_sort(nums.begin(), nums.begin()+3, nums.end());
    cout << "\npartial_sort (top 3): ";
    for (int v : nums) cout << v << ' ';
    cout << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Implement three-way quicksort (Dutch National Flag partition):
 *    Partition into three groups: < pivot, == pivot, > pivot.
 *    This achieves O(n) on arrays of all equal elements instead of O(n²).
 *
 * 2. Implement an iterative (non-recursive) merge sort using a bottom-up
 *    approach: merge subarrays of size 1, then 2, then 4, then 8...
 *    This avoids stack overflow on very large inputs.
 *
 * 3. Implement radix sort for 32-bit integers using base 256 (4 passes
 *    of 8 bits each). Measure its performance against std::sort on
 *    1 million random integers.
 */
