# RAII — Resource Acquisition Is Initialization

## What You'll Learn
- The RAII principle: tie resource lifetime to object lifetime
- How C++ destructors guarantee cleanup even when exceptions occur
- Building custom RAII wrappers for files, mutexes, and timers
- The `ScopeGuard` pattern for arbitrary scope-exit cleanup
- The Rule of Zero: letting member types handle their own RAII

## Explanation

RAII (Resource Acquisition Is Initialization) is the single most important C++ idiom for writing safe, leak-free code. The principle is elegant: acquire a resource in a constructor, and release it in the destructor. Since C++ guarantees that destructors run when objects go out of scope — whether the scope exits normally, via `return`, via exception, or via `goto` — you can never forget to release the resource. The compiler enforces it.

Think of RAII like a gym locker. When you take a locker (enter the constructor), you get the key and the locker is yours. When you leave the gym (the object goes out of scope), the key is automatically returned and the locker is released — whether you left because you were done, because you felt sick, or because there was a fire alarm. You physically cannot leave without the key being returned. That's the guarantee RAII gives you.

Stack unwinding is the mechanism that makes RAII work with exceptions. When an exception propagates through a scope, C++ destroys all local objects in reverse order of construction before passing the exception to the next handler. This means RAII objects created before a `throw` will always have their destructors run. Without RAII, any `delete`, `fclose`, or `mutex_unlock` call between the resource acquisition and the throw is silently skipped — a leak or deadlock on every exception path.

## Key Concepts

```cpp
/* RAII in a nutshell */
class FileHandle {
    FILE *m_fp;
public:
    FileHandle(const char *path, const char *mode)
        : m_fp(fopen(path, mode))         // ACQUIRE in constructor
    {
        if (!m_fp) throw runtime_error("Cannot open file");
    }
    ~FileHandle() { fclose(m_fp); }       // RELEASE in destructor (always runs)
    void write(const string &s) { fputs(s.c_str(), m_fp); }
};

{
    FileHandle fh("log.txt", "w");
    fh.write("data");
    // No fclose needed — destructor handles it
    // Works even if write() throws!
}  // fh out of scope → destructor → fclose()
```

```cpp
/* std::lock_guard — RAII mutex lock */
mutex m;
void safe_increment(int &x) {
    lock_guard<mutex> lock(m);  // locks here
    x++;
}  // unlocks here — even if exception is thrown inside

/* Without RAII — unsafe */
void unsafe_increment(int &x) {
    m.lock();
    x++;           // if this throws, m is never unlocked — DEADLOCK
    m.unlock();
}
```

```cpp
/* Stack unwinding with RAII — exception safety */
void might_throw() {
    auto mem   = make_unique<int[]>(100);  // RAII heap memory
    FileHandle f("test.txt", "w");         // RAII file
    throw runtime_error("oh no");
    // Even though we threw, both 'mem' and 'f' destructors run!
    // Memory freed, file closed — no leaks.
}
```

```cpp
/* ScopeGuard — arbitrary cleanup at scope exit */
template <typename F>
class ScopeGuard {
    F m_fn;
public:
    ScopeGuard(F fn) : m_fn(move(fn)) {}
    ~ScopeGuard() { m_fn(); }
};

void example() {
    auto guard = ScopeGuard([](){ cout << "cleanup!\n"; });
    // ... work ...
}  // "cleanup!" printed here
```

## Common Mistakes

**Mistake 1: Catching exceptions and re-throwing without RAII**
Without RAII, exception paths must explicitly clean up resources, which is easy to get wrong and hard to maintain.

```cpp
// FRAGILE: every throw path needs explicit cleanup
void fragile() {
    FILE *f = fopen("x.txt", "w");
    try {
        risky_operation();
    } catch (...) {
        fclose(f);   // easy to forget in complex code
        throw;
    }
    fclose(f);
}

// SAFE: RAII handles all paths
void safe() {
    FileHandle f("x.txt", "w");  // RAII
    risky_operation();           // throws? destructor still runs
}
```

**Mistake 2: Allowing RAII objects to be copied**
If an RAII object is copied, the destructor runs twice on the same resource — double-free.

```cpp
class Handle {
    FILE *m_fp;
public:
    Handle(const char *path) : m_fp(fopen(path, "r")) {}
    ~Handle() { fclose(m_fp); }
    // MISSING: delete copy constructor!
};
Handle h1("x.txt");
Handle h2 = h1;   // both h1 and h2 hold m_fp
// When h1 and h2 are destroyed: fclose called TWICE — CRASH

// Fix: delete copy, implement move
Handle(const Handle &) = delete;
Handle &operator=(const Handle &) = delete;
Handle(Handle &&other) noexcept : m_fp(other.m_fp) { other.m_fp = nullptr; }
```

**Mistake 3: Throwing from a destructor**
If a destructor throws during stack unwinding (when an exception is already active), `std::terminate` is called. Mark destructors `noexcept` and never throw from them.

```cpp
~Handle() noexcept {  // noexcept = promise never to throw
    fclose(m_fp);     // if fclose fails, log it but don't throw
}
```

## Try It

1. Write a `Connection` RAII class that prints "connection opened" in the constructor and "connection closed" in the destructor. Create three nested `Connection` objects in main and throw an exception inside the deepest scope. Verify all three are closed in reverse order.

2. Build a `ScopedLogger` that timestamps the start and end of a code block. Use it to wrap a sort operation on a large vector and print the elapsed time.

3. The "Rule of Zero": create a class `Config` with only `std::string`, `int`, `vector<string>`, and `map<string,string>` members. No destructor, no copy/move constructors. Verify it copies and moves correctly by default. Why does it work?

## Summary

RAII ties resource lifetime to object lifetime: acquire in the constructor, release in the destructor. C++ guarantees destructors run at scope exit — including during exception handling — so RAII objects are never leaked. Standard library types like `unique_ptr`, `shared_ptr`, `fstream`, and `lock_guard` all follow RAII. Custom RAII wrappers should delete copying (or implement it correctly) and should never throw from destructors. The Rule of Zero says: if all your members already follow RAII, you don't need to write any special member functions — the compiler-generated ones are correct.
