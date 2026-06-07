# Lambdas and Functors

## What You'll Learn
- What functors (function objects) are and how `operator()` makes them callable
- Lambda syntax: capture, parameters, return type, and body
- Capture modes: by value `[=]`, by reference `[&]`, and mixed
- Using lambdas with STL algorithms
- `std::function` for storing any callable
- Higher-order functions: functions that take or return other functions

## Explanation

A functor is a class with `operator()` defined — it looks like a function call but it's an object. The advantage over a plain function is that a functor can *carry state*: an `InRange(2, 4)` functor remembers its bounds; a `Multiplier(5)` functor remembers its factor. When you pass a functor to `std::sort` or `std::find_if`, the algorithm calls `operator()` on it, and the functor uses its stored state to make decisions. This was the original way C++ enabled customizable algorithms before lambdas existed.

Lambdas (C++11) are syntactic sugar over functors. When you write `[x](int n){ return n + x; }`, the compiler generates an anonymous class with a captured copy of `x` as a member, and `operator()` containing your function body. Lambdas are more concise and keep the logic next to the call site — instead of defining a named functor class somewhere else, you write the operation right where you use it. This dramatically improves readability for small, one-off operations.

The capture clause is the most important part to get right. Capturing by value (`[=]`) takes snapshots of variables at the moment the lambda is created — subsequent changes to the originals don't affect the lambda. Capturing by reference (`[&]`) accesses the original variables — changes are visible, but the lambda becomes a dangling reference if you use it after those variables are destroyed. The golden rule: prefer capturing by value for lambdas that outlive their scope, and capture by reference only when you know the lambda won't escape.

## Key Concepts

```cpp
/* Functor — class with operator() */
class Multiplier {
    int m_factor;
public:
    Multiplier(int f) : m_factor(f) {}
    int operator()(int x) const { return x * m_factor; }
};
Multiplier times5(5);
cout << times5(6);   // 30 — called like a function
```

```cpp
/* Lambda syntax */
// [capture](params) -> return_type { body }
auto add = [](int a, int b) { return a + b; };   // basic
auto sq  = [](int n) -> int { return n * n; };   // explicit return type
```

```cpp
/* Capture modes */
int x = 10, y = 20;
auto f1 = [x]()    { return x; };      // capture x by value (copy)
auto f2 = [&x]()   { return x; };      // capture x by reference
auto f3 = [=]()    { return x + y; };  // all by value
auto f4 = [&]()    { x++; y++; };      // all by reference
auto f5 = [x, &y](){ return x + y; };  // x by value, y by reference
```

```cpp
/* Lambdas with STL algorithms */
vector<int> v = {5, 2, 8, 1, 9};
sort(v.begin(), v.end(), [](int a, int b){ return a > b; }); // descending
auto it = find_if(v.begin(), v.end(), [](int x){ return x > 5; });
int n = count_if(v.begin(), v.end(), [](int x){ return x % 2 == 0; });
```

```cpp
/* std::function — type-erased callable wrapper */
function<int(int)> f = [](int x){ return x * 2; };
f = Multiplier(3);         // can hold a functor
f = [](int x){ return x + 1; }; // or another lambda

vector<function<int(int)>> ops = {
    [](int x){ return x + 1; },
    Multiplier(5),
    [](int x){ return x * x; }
};
```

## Common Mistakes

**Mistake 1: Dangling reference capture — lambda outlives the captured variable**
Capturing a local variable by reference when the lambda may be called after the variable is destroyed.

```cpp
function<int()> dangerous() {
    int x = 42;
    return [&x]() { return x; };  // captures x by reference
}  // x is destroyed here!

auto f = dangerous();
f();  // UNDEFINED BEHAVIOR: dangling reference to destroyed x

// Fix: capture by value
function<int()> safe() {
    int x = 42;
    return [x]() { return x; };  // x is copied into the lambda
}
```

**Mistake 2: Capturing `this` in long-lived lambdas**
Capturing `this` in a lambda that outlives the object causes a dangling pointer.

```cpp
class Widget {
    int m_value = 42;
public:
    function<int()> get_value_fn() {
        return [this](){ return m_value; };  // captures 'this' pointer
    }
};
auto fn = Widget().get_value_fn();  // Widget is temporary, destroyed immediately!
fn();  // UNDEFINED BEHAVIOR — 'this' is dangling
```

**Mistake 3: `std::function` overhead for hot paths**
`std::function` uses type erasure, which involves heap allocation and virtual dispatch. For performance-critical code called millions of times, prefer `auto` (which preserves the concrete lambda type) or templates.

```cpp
// Hot path: avoid std::function
auto fast_fn = [](int x){ return x * 2; };  // auto: zero overhead
function<int(int)> slow_fn = [](int x){ return x * 2; };  // overhead per call
```

## Try It

1. Write a lambda `is_palindrome` that takes a `const string &` and returns `bool`. Use it with `count_if` on a vector of strings to count palindromes.

2. Create a `make_multiplier(int factor)` function that returns a lambda. Create multipliers for 2, 3, and 5. Apply each to a vector using `transform` and print the results.

3. Write a stateful lambda `running_average` that, each time it's called with a `double`, returns the running average of all values seen so far. Use a mutable captured variable.

## Summary

Functors are classes with `operator()` that behave like functions but carry state — useful for predicates and transformers with configurable parameters. Lambdas are compiler-generated anonymous functors: concise, powerful, and expressive. Capture modes control what surrounding variables the lambda sees — prefer by value for lambdas that might outlive their scope. `std::function<R(Args...)>` is a type-erased wrapper that can hold any callable but has overhead — use `auto` for local lambdas in hot paths. Together, lambdas and STL algorithms form a powerful functional programming style in C++.
