/*
 * Lesson 10: STL Algorithms
 * Module 08 — C++ Foundations
 *
 * <algorithm> provides over 100 generic algorithms that work on ranges
 * defined by iterators. They separate the OPERATION from the DATA STRUCTURE.
 *
 * MENTAL MODEL: STL algorithms are like professional tools.
 * std::sort is like a power drill — it works on any surface you point it at
 * (any container whose iterators satisfy the requirements).
 * You don't buy a different drill for wood, metal, and plastic;
 * one tool does all.
 *
 * ITERATOR TYPES (determines which algorithms work):
 *   InputIterator   — read once, forward only (e.g., std::istream_iterator)
 *   ForwardIterator — multiple passes, forward only (e.g., singly-linked list)
 *   BidirectionalIterator — forward and backward (e.g., list, set, map)
 *   RandomAccessIterator  — O(1) jump to any position (e.g., vector, array)
 *
 * Most algorithms take a pair: [first, last)  ← last is ONE PAST THE END
 */

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>   /* the main algorithms header */
#include <numeric>     /* accumulate, iota, inner_product, etc. */
#include <functional>  /* greater<>, less<>, etc. */
using namespace std;

/* =========================================================================
 * SEARCHING ALGORITHMS
 * ========================================================================= */
void demo_searching()
{
    cout << "=== Searching ===\n";
    vector<int> v = {5, 2, 8, 1, 9, 3, 7, 4, 6};

    /* find — linear search, O(n), returns iterator */
    auto it = find(v.begin(), v.end(), 9);
    if (it != v.end()) {
        cout << "Found 9 at index: " << distance(v.begin(), it) << '\n';
    }

    /* find_if — find first element satisfying a predicate */
    auto even = find_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; });
    cout << "First even: " << *even << '\n';

    /* count and count_if */
    int num_gt5 = count_if(v.begin(), v.end(), [](int x) { return x > 5; });
    cout << "Elements > 5: " << num_gt5 << '\n';

    /* Binary search — O(log n) but requires SORTED range */
    sort(v.begin(), v.end());
    bool found = binary_search(v.begin(), v.end(), 7);
    cout << "Binary search for 7: " << boolalpha << found << '\n';

    /* lower_bound — first position where we could insert x and keep sorted */
    auto lb = lower_bound(v.begin(), v.end(), 5);
    cout << "lower_bound(5) = index " << distance(v.begin(), lb)
         << " value " << *lb << '\n';

    cout << '\n';
}

/* =========================================================================
 * SORTING ALGORITHMS
 * ========================================================================= */
void demo_sorting()
{
    cout << "=== Sorting ===\n";

    vector<int> v = {5, 2, 8, 1, 9, 3, 7, 4, 6};

    /* sort — O(n log n), requires RandomAccessIterator */
    sort(v.begin(), v.end());   /* ascending (default) */
    cout << "Sorted ascending:  ";
    for (int x : v) cout << x << ' ';
    cout << '\n';

    /* Sort descending using a comparator */
    sort(v.begin(), v.end(), greater<int>());
    cout << "Sorted descending: ";
    for (int x : v) cout << x << ' ';
    cout << '\n';

    /* Sort with custom lambda comparator */
    vector<string> words = {"banana", "apple", "cherry", "date", "elderberry"};
    sort(words.begin(), words.end(),
         [](const string &a, const string &b) {
             return a.size() < b.size();   /* sort by string length */
         });
    cout << "Sorted by length:  ";
    for (const string &s : words) cout << s << ' ';
    cout << '\n';

    /* partial_sort — sort only the first k elements (to get top-k) */
    vector<int> big = {40, 10, 50, 20, 30, 60, 70, 80};
    partial_sort(big.begin(), big.begin() + 3, big.end());   /* sort first 3 */
    cout << "After partial_sort(3): ";
    for (int x : big) cout << x << ' ';
    cout << " (first 3 are sorted)\n";

    /* nth_element — guarantees element at position n is what it would be after full sort */
    vector<int> med = {5, 2, 8, 1, 9, 3, 7, 4, 6};
    nth_element(med.begin(), med.begin() + 4, med.end());   /* 5th element sorted */
    cout << "Median (nth_element at 4): " << med[4] << '\n';

    cout << '\n';
}

/* =========================================================================
 * TRANSFORMING ALGORITHMS
 * ========================================================================= */
void demo_transforming()
{
    cout << "=== Transforming ===\n";

    vector<int> v = {1, 2, 3, 4, 5};

    /* transform — apply function to each element, store result */
    vector<int> doubled(v.size());
    transform(v.begin(), v.end(), doubled.begin(),
              [](int x) { return x * 2; });
    cout << "Doubled:  ";
    for (int x : doubled) cout << x << ' ';
    cout << '\n';

    /* transform with two ranges */
    vector<int> w = {10, 20, 30, 40, 50};
    vector<int> sums(v.size());
    transform(v.begin(), v.end(), w.begin(), sums.begin(),
              [](int a, int b) { return a + b; });
    cout << "v + w:    ";
    for (int x : sums) cout << x << ' ';
    cout << '\n';

    /* fill — set all elements to a value */
    vector<int> filled(5);
    fill(filled.begin(), filled.end(), 42);
    cout << "Filled with 42: ";
    for (int x : filled) cout << x << ' ';
    cout << '\n';

    /* iota (from <numeric>) — fill with increasing values */
    vector<int> increasing(10);
    iota(increasing.begin(), increasing.end(), 1);   /* 1 2 3 4 5 6 7 8 9 10 */
    cout << "iota from 1:    ";
    for (int x : increasing) cout << x << ' ';
    cout << '\n';

    /* reverse */
    reverse(v.begin(), v.end());
    cout << "Reversed: ";
    for (int x : v) cout << x << ' ';
    cout << '\n';

    /* rotate — bring element at middle to front */
    vector<int> r = {1, 2, 3, 4, 5};
    rotate(r.begin(), r.begin() + 2, r.end());   /* {3, 4, 5, 1, 2} */
    cout << "Rotated by 2: ";
    for (int x : r) cout << x << ' ';
    cout << '\n';

    cout << '\n';
}

/* =========================================================================
 * REDUCING ALGORITHMS (<numeric>)
 * ========================================================================= */
void demo_reducing()
{
    cout << "=== Reducing ===\n";

    vector<int> v = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};

    /* accumulate — fold/reduce over a range */
    int sum = accumulate(v.begin(), v.end(), 0);   /* 0 is the initial value */
    int product = accumulate(v.begin(), v.end(), 1, multiplies<int>());
    cout << "Sum:     " << sum     << '\n';
    cout << "Product: " << product << '\n';

    /* min_element and max_element — return iterators */
    auto min_it = min_element(v.begin(), v.end());
    auto max_it = max_element(v.begin(), v.end());
    cout << "Min: " << *min_it << ", Max: " << *max_it << '\n';

    /* all_of, any_of, none_of */
    bool all_positive = all_of(v.begin(), v.end(), [](int x) { return x > 0; });
    bool any_gt7      = any_of(v.begin(), v.end(), [](int x) { return x > 7; });
    bool none_negative = none_of(v.begin(), v.end(), [](int x) { return x < 0; });
    cout << "All positive: " << boolalpha << all_positive << '\n';
    cout << "Any > 7:      " << any_gt7      << '\n';
    cout << "None negative:" << none_negative << '\n';
    cout << '\n';
}

/* =========================================================================
 * COPY, REMOVE, UNIQUE
 * ========================================================================= */
void demo_copy_remove()
{
    cout << "=== Copy, Remove, Unique ===\n";

    vector<int> v = {1, 2, 2, 3, 3, 3, 4, 5, 5};

    /* unique — moves duplicates to end (requires sorted range!), returns new end */
    auto new_end = unique(v.begin(), v.end());
    v.erase(new_end, v.end());   /* erase the "dead" elements at the end */
    cout << "After unique: ";
    for (int x : v) cout << x << ' ';
    cout << '\n';

    /* remove_if — moves non-matching elements to front, returns new end */
    /* (does NOT physically erase — must call erase after) */
    vector<int> w = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    auto rem = remove_if(w.begin(), w.end(), [](int x) { return x % 2 == 0; });
    w.erase(rem, w.end());   /* erase the evens */
    cout << "After remove even: ";
    for (int x : w) cout << x << ' ';
    cout << '\n';

    /* copy_if — selective copy to another container */
    vector<int> src = {1, 2, 3, 4, 5, 6, 7, 8};
    vector<int> evens;
    copy_if(src.begin(), src.end(), back_inserter(evens),
            [](int x) { return x % 2 == 0; });
    cout << "Evens via copy_if: ";
    for (int x : evens) cout << x << ' ';
    cout << '\n';
}

int main()
{
    demo_searching();
    demo_sorting();
    demo_transforming();
    demo_reducing();
    demo_copy_remove();
    return 0;
}

/*
 * Exercise:
 * 1. Given a vector of strings, use transform to convert all strings to
 *    uppercase. Then use sort to sort them alphabetically.
 *    Then use remove_if + erase to remove all strings shorter than 4 characters.
 *
 * 2. Implement a statistics function: given a vector<double>, use
 *    accumulate for sum, min_element/max_element for range,
 *    and compute the standard deviation using transform + accumulate.
 *
 * 3. Use partial_sort to find the top-5 highest scores in a vector of
 *    student scores (integers). Then use nth_element to find the median.
 *
 * 4. Explain the "erase-remove idiom": why does remove_if not erase elements
 *    by itself? What does it actually do to the vector? Why is the two-step
 *    (remove + erase) necessary?
 */
