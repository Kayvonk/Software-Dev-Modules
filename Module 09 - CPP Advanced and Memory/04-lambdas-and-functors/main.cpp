/*
 * Lesson 04: Lambdas and Functors
 * Module 09 — C++ Advanced and Memory
 *
 * FUNCTORS (function objects) — classes with operator() defined.
 * LAMBDAS — anonymous inline functions (C++11). The compiler turns
 *            each lambda into an anonymous functor class automatically.
 *
 * MENTAL MODEL: A lambda is a one-time-use recipe written on a sticky note.
 * It's a compact way to describe "do this thing" without naming it.
 * A functor is a stamped envelope: it looks like a function call but
 * it's actually an object that CAN CARRY STATE.
 *
 * WHY this matters:
 * - STL algorithms like sort/find_if/transform need callables
 * - Lambdas let you write these inline, keeping logic near its use
 * - Functors and lambdas can CAPTURE state — unlike plain functions
 * - They enable functional programming patterns in C++
 */

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <functional>   /* std::function — type-erased callable */
#include <numeric>
using namespace std;

/* =========================================================================
 * FUNCTORS — classes with operator()
 * ========================================================================= */

/* A simple functor — multiply by a configurable factor */
class Multiplier {
    int m_factor;
public:
    Multiplier(int factor) : m_factor(factor) {}

    /* operator() makes instances callable like functions */
    int operator()(int x) const { return x * m_factor; }
};

/* Functor with STATE — accumulates a running total */
class Accumulator {
    int m_total = 0;
public:
    void operator()(int x) { m_total += x; }
    int total() const { return m_total; }
};

/* Predicate functor — tests whether a number is in a range */
class InRange {
    int m_lo, m_hi;
public:
    InRange(int lo, int hi) : m_lo(lo), m_hi(hi) {}
    bool operator()(int x) const { return x >= m_lo && x <= m_hi; }
};

/* =========================================================================
 * LAMBDA SYNTAX:
 *
 * [capture](parameters) -> return_type { body }
 *
 * CAPTURE CLAUSE — what variables from the surrounding scope can the lambda see?
 *   []       — capture nothing
 *   [x]      — capture x by value (a copy is made at lambda creation)
 *   [&x]     — capture x by reference (accesses the original x)
 *   [=]      — capture everything by value (COPY of everything used)
 *   [&]      — capture everything by reference (REFERENCE to everything used)
 *   [=, &x]  — everything by value, EXCEPT x by reference
 *   [this]   — capture this pointer (access to member variables)
 *
 * The return type can usually be omitted (auto-deduced).
 * ========================================================================= */
int main()
{
    /* -------------------------------------------------------------------
     * FUNCTOR USAGE
     * ------------------------------------------------------------------- */
    cout << "=== Functors ===\n";

    Multiplier times3(3);
    Multiplier times10(10);

    cout << "times3(5)  = " << times3(5)  << '\n';   /* 15 */
    cout << "times10(7) = " << times10(7) << '\n';   /* 70 */

    /* Use functor with STL algorithm */
    vector<int> v = {1, 2, 3, 4, 5};
    vector<int> result(v.size());
    transform(v.begin(), v.end(), result.begin(), times3);
    cout << "transform with times3: ";
    for (int x : result) cout << x << ' ';
    cout << '\n';

    /* Stateful functor — accumulates values */
    Accumulator acc;
    for_each(v.begin(), v.end(), ref(acc));   /* ref() needed to pass by reference */
    cout << "Accumulator total: " << acc.total() << '\n';

    /* Predicate functor */
    InRange in2to4(2, 4);
    int count = count_if(v.begin(), v.end(), in2to4);
    cout << "Elements in [2,4]: " << count << '\n';

    /* -------------------------------------------------------------------
     * LAMBDAS — basic
     * ------------------------------------------------------------------- */
    cout << "\n=== Basic Lambdas ===\n";

    /* Simplest lambda: no capture, no parameters */
    auto say_hello = []() { cout << "Hello from lambda!\n"; };
    say_hello();

    /* Lambda with parameters */
    auto add = [](int a, int b) { return a + b; };
    cout << "add(3, 4) = " << add(3, 4) << '\n';

    /* Lambda with explicit return type */
    auto divide = [](double a, double b) -> double {
        if (b == 0) return 0;
        return a / b;
    };
    cout << "divide(10, 3) = " << divide(10, 3) << '\n';

    /* Immediately invoked lambda */
    int squared = [](int n) { return n * n; }(7);
    cout << "7 squared = " << squared << '\n';

    /* -------------------------------------------------------------------
     * CAPTURE MODES
     * ------------------------------------------------------------------- */
    cout << "\n=== Capture Modes ===\n";

    int base = 100;
    int offset = 5;

    /* Capture by value — copies base at lambda creation */
    auto add_base_val = [base](int x) { return x + base; };
    base = 999;   /* changing base doesn't affect the lambda */
    cout << "Capture by value: add_base_val(10) = " << add_base_val(10)
         << " (base was " << 100 << " when captured)\n";

    /* Capture by reference — uses the current value of base */
    auto add_base_ref = [&base](int x) { return x + base; };
    cout << "Capture by reference: add_base_ref(10) = " << add_base_ref(10)
         << " (base is now " << base << ")\n";

    /* Capture all by value */
    auto sum_all = [=](int x) { return x + base + offset; };
    cout << "Capture [=]: sum_all(1) = " << sum_all(1) << '\n';

    /* Capture all by reference */
    int counter = 0;
    auto increment = [&]() { counter++; };   /* captures counter by ref */
    increment();
    increment();
    increment();
    cout << "Counter after 3 increments: " << counter << '\n';

    /* -------------------------------------------------------------------
     * LAMBDAS WITH STL ALGORITHMS
     * ------------------------------------------------------------------- */
    cout << "\n=== Lambdas with Algorithms ===\n";

    vector<int> nums = {5, 2, 8, 1, 9, 3, 7, 4, 6};

    /* Sort with lambda comparator */
    sort(nums.begin(), nums.end(), [](int a, int b) { return a < b; });
    cout << "Sorted: ";
    for (int x : nums) cout << x << ' ';
    cout << '\n';

    /* find_if with lambda predicate */
    auto first_gt5 = find_if(nums.begin(), nums.end(),
                              [](int x) { return x > 5; });
    cout << "First > 5: " << *first_gt5 << '\n';

    /* transform with stateful lambda (captures mutable local) */
    int n = 0;
    vector<int> indexed(5);
    generate(indexed.begin(), indexed.end(), [&n]() { return n++ * n; });
    cout << "Generate sequence: ";
    for (int x : indexed) cout << x << ' ';
    cout << '\n';

    /* Erase-remove with lambda */
    vector<int> odds = {1, 2, 3, 4, 5, 6, 7, 8, 9};
    odds.erase(remove_if(odds.begin(), odds.end(),
                         [](int x) { return x % 2 == 0; }),
               odds.end());
    cout << "Odd numbers: ";
    for (int x : odds) cout << x << ' ';
    cout << '\n';

    /* -------------------------------------------------------------------
     * STORING LAMBDAS: std::function
     *
     * 'auto' captures the exact lambda type, but you can't put different
     * lambdas in the same container. std::function<R(Args...)> is a
     * type-erased callable — it can hold ANY callable with that signature.
     * Small overhead compared to direct lambda invocation.
     * ------------------------------------------------------------------- */
    cout << "\n=== std::function ===\n";

    /* Store different callables in the same vector */
    vector<function<int(int)>> operations = {
        [](int x) { return x + 1; },        /* lambda */
        [](int x) { return x * 2; },        /* another lambda */
        Multiplier(5),                        /* functor */
        [](int x) -> int { return x * x; }, /* yet another */
    };

    int val = 3;
    cout << "Applying operations to " << val << ":\n";
    for (const auto &op : operations) {
        cout << "  result: " << op(val) << '\n';
    }

    /* -------------------------------------------------------------------
     * HIGHER-ORDER FUNCTIONS — lambdas returning lambdas
     * ------------------------------------------------------------------- */
    cout << "\n=== Higher-order functions ===\n";

    /* A function that RETURNS a lambda (a "factory" for functions) */
    auto make_adder = [](int n) {
        return [n](int x) { return x + n; };   /* captures n by value */
    };

    auto add5  = make_adder(5);
    auto add10 = make_adder(10);
    cout << "add5(3)  = " << add5(3)  << '\n';   /* 8  */
    cout << "add10(3) = " << add10(3) << '\n';   /* 13 */

    /* Function composition — apply f then g */
    auto compose = [](function<int(int)> f, function<int(int)> g) {
        return [f, g](int x) { return g(f(x)); };
    };

    auto times2_plus1 = compose([](int x){ return x * 2; },
                                 [](int x){ return x + 1; });
    cout << "times2_plus1(4) = " << times2_plus1(4) << '\n';   /* 9 */

    return 0;
}

/*
 * Exercise:
 * 1. Write a higher-order function 'repeat(f, n)' that returns a lambda
 *    applying f n times. repeat([](int x){ return x+1; }, 5)(0) should return 5.
 *
 * 2. Write a 'memoize<int(int)>' function that takes a function and returns
 *    a new function that caches results in an unordered_map.
 *    Test it with a slow Fibonacci function.
 *
 * 3. Implement 'partition_by(pred)' that takes a predicate and returns a
 *    function that splits a vector into two vectors: those satisfying pred
 *    and those not satisfying it.
 *
 * 4. What is a "generic lambda" (C++14)?
 *    auto f = [](auto x, auto y) { return x + y; };
 *    How does this differ from a regular lambda?
 *    What types can it handle?
 */
