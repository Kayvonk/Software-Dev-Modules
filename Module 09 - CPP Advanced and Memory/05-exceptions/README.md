# Exceptions

## What You'll Learn
- How C++ exceptions work: `throw`, `try`, `catch`
- The standard exception hierarchy from `<stdexcept>`
- Writing custom exception classes
- Exception safety guarantees: no-throw, strong, and basic
- Stack unwinding and how RAII keeps exceptions safe
- `noexcept` and when to use it

## Explanation

Exceptions provide a structured mechanism for propagating error information from the point of detection to the point of handling, which may be many function calls away. Without exceptions, every function in a call chain must check return values and forward errors manually — leading to verbose, error-prone code where the error-handling logic drowns out the business logic. With exceptions, the error-handling code is separate from the normal path and happens at the appropriate level.

When you `throw` an exception, C++ begins *stack unwinding*: it destroys all local objects in the current scope and each enclosing scope, calling their destructors in reverse order of construction, until it finds a matching `catch` block. This is why RAII is so powerful — RAII objects are guaranteed to release their resources even on the exception path. Without RAII, exception paths require explicit cleanup that is easy to miss, leading to leaks and corruption.

Exception safety guarantees describe what a function promises about program state if it throws. The **no-throw guarantee** means the function never throws (mark it `noexcept`). The **strong guarantee** means if the function throws, program state is unchanged — it's as if the function was never called. The **basic guarantee** (minimum acceptable) means if it throws, the program is in a valid but unspecified state — no resources leaked, no invariants broken. Aim for the strong guarantee when possible; always provide at least the basic guarantee.

## Key Concepts

```cpp
/* throw, try, catch */
double divide(double a, double b) {
    if (b == 0) throw invalid_argument("Division by zero");
    return a / b;
}

try {
    cout << divide(10, 0);
} catch (const invalid_argument &e) {   // catch by const reference — no slicing
    cerr << "Error: " << e.what() << '\n';
}
```

```cpp
/* Standard exception hierarchy */
#include <stdexcept>
throw invalid_argument("bad arg");     // logic_error subclass
throw out_of_range("index too large"); // logic_error subclass
throw runtime_error("disk full");      // runtime_error subclass
throw overflow_error("value too big"); // runtime_error subclass
```

```cpp
/* Custom exception — inherit from standard class */
class AppError : public runtime_error {
    int m_code;
public:
    AppError(const string &msg, int code)
        : runtime_error(msg), m_code(code) {}
    int code() const { return m_code; }
};

try {
    throw AppError("Connection failed", 503);
} catch (const AppError &e) {
    cout << e.what() << " (code " << e.code() << ")\n";
} catch (const runtime_error &e) { /* fallback */ }
```

```cpp
/* Re-throwing — preserve original exception type */
try {
    risky_operation();
} catch (const exception &e) {
    log(e.what());
    throw;         // re-throw: preserves type and message
    // NOT: throw e;  — that creates a copy (slices derived types)
}
```

```cpp
/* noexcept — compile-time promise never to throw */
void safe_op() noexcept { /* ... */ }
// If it does throw, std::terminate is called (program aborts)
// Use noexcept on: destructors, move constructors, swap functions
```

## Common Mistakes

**Mistake 1: Catching by value instead of by reference — causes slicing**
Catching `catch (exception e)` copies the exception, slicing off the derived class information.

```cpp
class MyError : public runtime_error {
public:
    MyError(const string &s) : runtime_error(s) {}
    const char *what() const noexcept override { return "MyError!"; }
};

try {
    throw MyError("problem");
} catch (exception e) {       // by value — SLICED to exception
    cout << e.what();  // prints runtime_error's what(), not MyError's!
}

// Correct: catch by const reference
} catch (const exception &e) {  // by const ref — no slicing
    cout << e.what();  // prints "MyError!"
```

**Mistake 2: Using exceptions for normal control flow**
Exceptions are for *exceptional* conditions. Using them for expected, common situations (like "user not found") is slow and confusing.

```cpp
// WRONG: using exception for a normal "not found" case
User find_user(int id) {
    if (!exists(id)) throw runtime_error("not found");  // normal case!
    return get_user(id);
}

// BETTER: use optional or return code for expected failures
optional<User> find_user(int id) {
    if (!exists(id)) return nullopt;
    return get_user(id);
}
```

**Mistake 3: Throwing in a destructor**
If a destructor throws during stack unwinding (when another exception is active), `std::terminate` is called and the program aborts.

```cpp
~Resource() {
    save_to_disk();   // if this throws during stack unwinding — TERMINATE!
}

// Fix: never throw from destructors — catch and log instead
~Resource() noexcept {
    try { save_to_disk(); }
    catch (const exception &e) { cerr << "Save failed: " << e.what(); }
}
```

## Try It

1. Write a `parse_config(const string &filename)` function that throws `runtime_error` if the file can't be opened, `invalid_argument` if a required key is missing. Test it with valid and invalid files.

2. Implement the strong exception guarantee in a `BankAccount::transfer(BankAccount &to, double amount)` method. The transfer should either complete fully or leave both accounts unchanged.

3. Create a chain of three functions: `level1` calls `level2` calls `level3`. Create a RAII `Tracker` object in each level. Throw from `level3` and verify all three Trackers are destroyed in reverse order.

## Summary

Exceptions separate error-handling from normal logic, allowing errors to propagate up the call stack to the appropriate handler. Always throw by value and catch by `const` reference to avoid slicing. Custom exceptions should inherit from `std::exception` or its standard subclasses. Stack unwinding guarantees RAII destructors run on all exception paths — this is why RAII and exceptions work together so well. Provide at least the basic exception safety guarantee; aim for the strong guarantee. Mark destructors, move constructors, and swap functions `noexcept`. Never use exceptions for normal control flow.
