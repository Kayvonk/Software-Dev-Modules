# Multithreading

## What You'll Learn
- Creating and joining threads with `std::thread`
- Race conditions and why unsynchronized shared state is undefined behavior
- Protecting shared state with `std::mutex` and `lock_guard`
- Lock-free thread safety with `std::atomic`
- Running work asynchronously with `std::async` and `std::future`
- Producer-consumer patterns with `condition_variable`

## Explanation

Multithreading allows multiple parts of your program to execute simultaneously, using multiple CPU cores. This can dramatically improve performance for CPU-bound work (heavy computation) and keep applications responsive for I/O-bound work (waiting for disk or network). The C++11 standard introduced a portable thread library — before this, you needed platform-specific APIs (pthreads on Linux, Win32 on Windows).

The fundamental danger of multithreading is *data races*: two or more threads accessing the same memory location at the same time, with at least one doing a write. Data races are undefined behavior in C++ — the CPU might reorder instructions, caches might not be synchronized, and the results are unpredictable. Even a simple `counter++` is not atomic: it compiles to a read, an increment, and a write — another thread can sneak in between any two of those steps and corrupt the result.

A `mutex` (mutual exclusion lock) prevents simultaneous access. Only one thread can hold the lock at a time — others block until it's released. `std::lock_guard<mutex>` is the RAII wrapper: it locks in the constructor and unlocks in the destructor, ensuring the lock is always released even if an exception is thrown. For simple counters and flags, `std::atomic<T>` is faster than a mutex — it uses CPU-level atomic instructions (like compare-and-swap) to guarantee thread-safe access without locking.

## Key Concepts

```cpp
#include <thread>
#include <mutex>
#include <atomic>
#include <future>

/* Creating threads */
void task(int id) { cout << "Thread " << id << "\n"; }
thread t(task, 42);   // starts immediately
t.join();              // wait for t to finish — REQUIRED before t is destroyed

thread t2([]{ cout << "Lambda thread\n"; });
t2.join();
```

```cpp
/* Protecting shared state with mutex */
int counter = 0;
mutex mtx;

void increment() {
    lock_guard<mutex> lock(mtx);  // RAII: locks here
    counter++;                     // safe: only one thread at a time
}                                  // RAII: unlocks here

// WRONG: no mutex
void bad_increment() {
    counter++;  // DATA RACE — undefined behavior with multiple threads
}
```

```cpp
/* atomic — lock-free for simple types */
atomic<int> count{0};
count++;           // atomic — thread-safe without mutex
count.fetch_add(5); // atomic add, returns old value
```

```cpp
/* async and future — fire and forget, collect result later */
auto f = async(launch::async, []{ return 42; });
// ... do other work ...
int result = f.get();  // blocks until done, returns 42
```

```cpp
/* condition_variable — blocking wait for a condition */
mutex m;
condition_variable cv;
bool ready = false;

// Consumer thread:
unique_lock<mutex> lk(m);
cv.wait(lk, []{ return ready; });  // blocks until ready == true

// Producer thread:
{ lock_guard<mutex> lk2(m); ready = true; }
cv.notify_one();
```

## Common Mistakes

**Mistake 1: Forgetting to `join` or `detach` a thread**
A `std::thread` object's destructor calls `std::terminate` if the thread is still joinable. Always `join()` (wait for completion) or `detach()` (let it run independently) before the thread object is destroyed.

```cpp
{
    thread t(task);
    // Missing t.join() — std::terminate called at end of scope!
}

// Fix
{
    thread t(task);
    t.join();  // or t.detach()
}
```

**Mistake 2: Deadlock — two threads waiting for each other's lock**
Thread A holds mutex1 and waits for mutex2. Thread B holds mutex2 and waits for mutex1. Both wait forever.

```cpp
mutex m1, m2;

void thread_a() {
    lock_guard<mutex> l1(m1);  // holds m1
    lock_guard<mutex> l2(m2);  // waits for m2 — if B holds m2: DEADLOCK
}
void thread_b() {
    lock_guard<mutex> l2(m2);  // holds m2
    lock_guard<mutex> l1(m1);  // waits for m1 — if A holds m1: DEADLOCK
}

// Fix: always acquire multiple locks in the same order, or use std::lock
void thread_a_safe() {
    scoped_lock lock(m1, m2);  // C++17: acquires both without deadlock
}
```

**Mistake 3: Accessing a shared variable without synchronization**
Any unsynchronized access to a shared mutable variable from multiple threads is a data race — undefined behavior, even for reads.

```cpp
int shared = 0;
thread t1([&]{ shared = 1; });  // write
thread t2([&]{ cout << shared; }); // read — DATA RACE
t1.join(); t2.join();

// Fix: use atomic or mutex
atomic<int> shared_safe{0};
thread t3([&]{ shared_safe = 1; });
thread t4([&]{ cout << shared_safe; });
t3.join(); t4.join();
```

## Try It

1. Write a function `parallel_sum(const vector<int> &v)` that splits the vector into 4 parts, sums each in a separate thread using `std::async`, and returns the total. Compare to `accumulate` on a single thread.

2. Implement a thread-safe bounded queue with `push(T)` and `T pop()`. `push` blocks when full, `pop` blocks when empty. Use `mutex` and `condition_variable`.

3. Demonstrate a deadlock: two threads that acquire two mutexes in opposite order. Then fix it using `std::scoped_lock` (C++17) or `std::lock`.

## Summary

`std::thread` creates a new thread that starts immediately. Every thread must be `join()`'d or `detach()`'d before its thread object is destroyed. Data races (unsynchronized shared mutable state) are undefined behavior. Use `std::mutex` with `std::lock_guard` for mutual exclusion — the RAII wrapper guarantees the lock is always released. Use `std::atomic<T>` for lock-free operations on simple types. Use `std::async` and `std::future` for fire-and-collect-result parallelism. Use `std::condition_variable` with `std::unique_lock` for producer-consumer and blocking-wait patterns.
