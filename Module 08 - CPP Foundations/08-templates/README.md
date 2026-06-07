# Templates

## What You'll Learn
- How function templates eliminate type-specific code duplication
- How class templates create generic, reusable data structures
- Template type deduction and explicit type specification
- Template specialization for custom behavior on specific types
- Non-type template parameters

## Explanation

Templates are C++'s mechanism for *generic programming*: writing code once that works with any type that satisfies the required interface. Think of a template as a cookie cutter. The cutter doesn't make cookies — it's the pattern. You press it into gingerbread dough and get a gingerbread star; press it into sugar cookie dough and get a sugar star. The same cutter works with any dough. Similarly, a `Stack<T>` template works with `int`, `double`, `string`, or any other type — without rewriting a single line of the Stack's logic.

Templates are resolved entirely at *compile time*. When the compiler sees `max_val(3, 5)`, it instantiates `max_val<int>` — generating machine code specifically for integers, exactly as efficient as a hand-written `int max_int(int, int)` function. This is what C++ calls *zero-cost abstraction*: you pay nothing at runtime for the generality. If you call `max_val` with three different types, the compiler generates three separate, fully optimized functions.

The key constraint is that `T` must support all the operations used in the template body. If `max_val` uses `>`, then `T` must have an `operator>`. If it doesn't, you get a compile error at instantiation time. In modern C++ (C++20), *concepts* let you express these constraints explicitly and get better error messages — but even without concepts, template error messages usually tell you which operation is missing.

## Key Concepts

```cpp
/* Function template */
template <typename T>
T max_val(T a, T b) {
    return (a > b) ? a : b;   // T must have operator>
}

max_val(3, 5);         // T deduced as int
max_val(3.0, 5.0);     // T deduced as double
max_val<int>(3.7, 5);  // explicit: T is int (5 is int, 3.7 truncated to 3)
```

```cpp
/* Class template */
template <typename T>
class Stack {
    vector<T> m_data;
public:
    void push(const T &v) { m_data.push_back(v); }
    void pop()            { m_data.pop_back(); }
    const T &top() const  { return m_data.back(); }
    bool empty() const    { return m_data.empty(); }
};

Stack<int>    si;   // int stack
Stack<string> ss;   // string stack — separate compiled code
```

```cpp
/* Template specialization — custom implementation for a specific type */
template <typename T>
bool equal(T a, T b) { return a == b; }

template <>                      // explicit specialization for double
bool equal<double>(double a, double b) {
    return abs(a - b) < 1e-9;   // epsilon comparison for floats
}
```

```cpp
/* Non-type template parameter */
template <typename T, size_t N>
class Array {
    T m_data[N];        // N is a compile-time constant
public:
    size_t size() const { return N; }  // no runtime overhead
};

Array<int, 5> a5;    // array of 5 ints — size baked into the type
Array<int, 10> a10;  // DIFFERENT type from a5 — incompatible
```

## Common Mistakes

**Mistake 1: Putting template definitions in `.cpp` files**
Template definitions must be visible at the point of instantiation — which means they generally must live in header files (or be explicitly instantiated). Putting them in `.cpp` files causes linker errors.

```cpp
// mytemplate.h
template <typename T>
T add(T a, T b);        // declaration only — BAD if definition is in .cpp

// mytemplate.h (correct)
template <typename T>
T add(T a, T b) { return a + b; }  // definition in header — correct
```

**Mistake 2: Expecting templates to work with types that don't support required operations**
The error messages can be cryptic. If your template uses `<` but `T` doesn't have `operator<`, you'll get a long error at instantiation. C++20 Concepts help, but in C++17 the error points deep into the template internals.

```cpp
struct NoCompare { int val; };  // no operator<

template <typename T>
T min_of(T a, T b) { return a < b ? a : b; }

NoCompare nc1{1}, nc2{2};
min_of(nc1, nc2);  // COMPILE ERROR: 'no match for operator<' (deep error)
```

**Mistake 3: Template specialization vs. overloading confusion**
Partial specialization is only available for class templates, not function templates. For functions, overloading is usually the better approach.

```cpp
// Function template specialization — works for full specialization only
template <> void print<double>(double v) { /* ... */ }

// Better: overload for the specific type
void print(double v) { /* ... */ }  // overload takes precedence over template
```

## Try It

1. Write `template <typename T> T clamp(T value, T lo, T hi)` that constrains `value` to `[lo, hi]`. Verify it works for `int`, `double`, and `char`.

2. Write a template class `Optional<T>` that either holds a value or is empty (like `std::optional` in C++17). Add `has_value()`, `value()` (throws if empty), and `value_or(T default_val)`.

3. Write `template <typename T> void bubble_sort(T *arr, int n)`. Sort an `int[]`, a `double[]`, and a `string[]` using the same template function.

## Summary

Templates enable type-safe generic programming with zero runtime overhead. Function templates are instantiated by the compiler for each unique combination of template arguments. Class templates create type-specific classes on demand. Template specialization allows custom behavior for specific types. Non-type template parameters allow compile-time constants (like array sizes) to be part of the type. Template definitions must live in header files. Templates are the foundation of the entire C++ Standard Template Library.
