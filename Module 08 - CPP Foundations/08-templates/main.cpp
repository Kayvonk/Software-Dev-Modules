/*
 * Lesson 08: Templates
 * Module 08 — C++ Foundations
 *
 * Templates allow you to write code ONCE that works with MANY types.
 *
 * MENTAL MODEL: A template is a COOKIE CUTTER.
 * The cookie cutter doesn't make cookies — it's the mold.
 * When you press it into dough (a specific type), you get a specific cookie.
 * The SAME cutter makes star-shaped cookies from any dough:
 *   gingerbread stars, sugar stars, chocolate stars — all from one mold.
 *
 * Without templates, you'd write:
 *   int    max_int(int a, int b)       { return a > b ? a : b; }
 *   double max_double(double a, double b) { return a > b ? a : b; }
 *   string max_string(string a, string b) { return a > b ? a : b; }
 *
 * With templates, you write it ONCE:
 *   template <typename T>
 *   T max_val(T a, T b) { return a > b ? a : b; }
 *
 * The compiler generates the specific versions as needed.
 * This is ZERO-COST ABSTRACTION — templates produce the same code as
 * hand-written type-specific functions, but without code duplication.
 */

#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>
using namespace std;

/* =========================================================================
 * FUNCTION TEMPLATES
 * ========================================================================= */

/* Template parameter list: <typename T>
 * T is a placeholder for any type that the caller provides.
 * When called as max_val(3, 5), T is deduced as int.
 * When called as max_val(3.0, 5.0), T is deduced as double.
 */
template <typename T>
T max_val(T a, T b)
{
    return (a > b) ? a : b;
}

/* Template with a requirement: T must support operator< */
template <typename T>
T min_val(const T &a, const T &b)
{
    return (a < b) ? a : b;
}

/* Multi-parameter template */
template <typename T, typename U>
void print_pair(const T &first, const U &second)
{
    cout << "(" << first << ", " << second << ")\n";
}

/* Function template with explicit type parameter */
template <typename OutputType, typename InputType>
OutputType cast_value(InputType val)
{
    return static_cast<OutputType>(val);
}

/* Template specialization — custom behavior for a specific type */
template <typename T>
bool is_zero(T val)
{
    return val == T(0);  /* T(0) constructs a zero of type T */
}

/* Explicit specialization for double — use epsilon comparison */
template <>
bool is_zero<double>(double val)
{
    return val > -1e-10 && val < 1e-10;
}

/* =========================================================================
 * CLASS TEMPLATES
 * ========================================================================= */

/*
 * A generic Stack<T> — works with any type T.
 * The compiler generates a separate Stack<int>, Stack<string>, etc.
 * as you use them. Each is fully optimized for its specific type.
 */
template <typename T>
class Stack {
    vector<T> m_data;  /* std::vector handles the storage */

public:
    /* No constructor needed — vector's default constructor is fine */

    void push(const T &value)
    {
        m_data.push_back(value);
    }

    void pop()
    {
        if (empty()) throw underflow_error("Stack::pop() on empty stack");
        m_data.pop_back();
    }

    /* const version for reading from const Stack objects */
    const T &top() const
    {
        if (empty()) throw underflow_error("Stack::top() on empty stack");
        return m_data.back();
    }

    bool empty() const { return m_data.empty(); }
    size_t size() const { return m_data.size(); }

    /* Print all elements */
    void print() const
    {
        cout << "Stack [top→bottom]: ";
        for (int i = (int)m_data.size() - 1; i >= 0; i--) {
            cout << m_data[i];
            if (i > 0) cout << ", ";
        }
        cout << '\n';
    }
};

/*
 * A generic Pair<T, U> — holds two values of possibly different types.
 * Similar to std::pair<T, U> in the STL.
 */
template <typename T, typename U>
class Pair {
    T m_first;
    U m_second;

public:
    Pair(const T &first, const U &second)
        : m_first(first), m_second(second)
    {}

    const T &first()  const { return m_first;  }
    const U &second() const { return m_second; }

    void swap_values() {
        /* Can only swap if T == U — otherwise would need two separate vars */
        /* This is a deliberate simplification for demonstration */
    }

    friend ostream &operator<<(ostream &os, const Pair<T, U> &p) {
        return os << "(" << p.m_first << ", " << p.m_second << ")";
    }
};

/* Helper function template for creating Pairs without specifying types */
template <typename T, typename U>
Pair<T, U> make_pair_of(const T &a, const U &b)
{
    return Pair<T, U>(a, b);
}

/*
 * Non-type template parameter — value (not type) as a template parameter.
 * This is used in things like std::array<int, 5>.
 */
template <typename T, size_t N>
class FixedArray {
    T m_data[N];   /* N must be a compile-time constant */

public:
    FixedArray() { for (size_t i = 0; i < N; i++) m_data[i] = T(); }

    T &operator[](size_t i) { return m_data[i]; }
    const T &operator[](size_t i) const { return m_data[i]; }
    size_t size() const { return N; }

    void print() const {
        cout << "FixedArray<" << N << ">: [";
        for (size_t i = 0; i < N; i++) {
            cout << m_data[i];
            if (i < N - 1) cout << ", ";
        }
        cout << "]\n";
    }
};

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    /* --- Function templates --- */
    cout << "=== Function templates ===\n";

    cout << "max_val(3, 5)           = " << max_val(3, 5)           << '\n';
    cout << "max_val(3.14, 2.72)     = " << max_val(3.14, 2.72)     << '\n';
    cout << "max_val(\"apple\",\"mango\") = "
         << max_val(string("apple"), string("mango")) << '\n';

    /* Explicit type specification when deduction isn't possible */
    cout << "\nExplicit type: " << cast_value<int>(3.7) << '\n';   /* 3 */
    cout << "Explicit type: " << cast_value<double>(5)  << '\n';   /* 5.0 */

    cout << "\nPairs:\n";
    print_pair(42, "hello");
    print_pair(3.14, true);
    print_pair(string("key"), 100);

    cout << "\nis_zero tests:\n";
    cout << "is_zero(0):    " << boolalpha << is_zero(0)    << '\n';
    cout << "is_zero(1):    " << is_zero(1)    << '\n';
    cout << "is_zero(0.0):  " << is_zero(0.0)  << '\n';  /* uses specialization */
    cout << "is_zero(1e-11):" << is_zero(1e-11) << '\n'; /* near-zero — true */

    /* --- Class templates --- */
    cout << "\n=== Stack<T> class template ===\n";

    Stack<int> int_stack;
    int_stack.push(10);
    int_stack.push(20);
    int_stack.push(30);
    int_stack.print();
    cout << "Top: " << int_stack.top() << '\n';
    int_stack.pop();
    int_stack.print();

    Stack<string> str_stack;
    str_stack.push("first");
    str_stack.push("second");
    str_stack.push("third");
    str_stack.print();

    /* Same template class — different type instances */
    cout << "\n=== Pair<T,U> class template ===\n";
    auto p1 = make_pair_of(42, string("hello"));
    auto p2 = make_pair_of(string("pi"), 3.14159);
    auto p3 = make_pair_of(true, 100L);

    cout << "p1 = " << p1 << '\n';
    cout << "p2 = " << p2 << '\n';
    cout << "p3 = " << p3 << '\n';

    /* --- Non-type template parameter --- */
    cout << "\n=== FixedArray<T, N> (non-type template param) ===\n";

    FixedArray<int, 5> arr5;
    for (size_t i = 0; i < arr5.size(); i++) arr5[i] = (int)(i * i);
    arr5.print();

    FixedArray<double, 3> arr3;
    arr3[0] = 1.1; arr3[1] = 2.2; arr3[2] = 3.3;
    arr3.print();

    /* Size is compile-time — no runtime overhead */
    cout << "arr5 size: " << arr5.size() << " (compile-time constant)\n";

    return 0;
}

/*
 * Exercise:
 * 1. Write a template function bubble_sort(T* arr, int n) that sorts an
 *    array of any type in ascending order. Test it with int[], double[],
 *    and string[].
 *
 * 2. Write a template class Queue<T> (FIFO) using std::vector or std::deque.
 *    Methods: enqueue(const T&), T dequeue(), const T& front() const, bool empty().
 *
 * 3. Write a template function count_if<T>(const T* arr, int n, bool (*pred)(T))
 *    that counts how many elements satisfy a predicate.
 *    Test it counting even numbers, negative numbers, and strings with length > 3.
 *
 * 4. What is the difference between a template and a macro (#define)?
 *    Write a max() macro and a max<T>() template. How do they differ in
 *    safety, error messages, and behavior with side effects like i++?
 */
