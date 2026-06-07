/*
 * Lesson 06: Multithreading
 * Module 09 — C++ Advanced and Memory
 *
 * C++11 introduced a standard thread library so you can write portable
 * multithreaded code without OS-specific APIs.
 *
 * WHY multithreading?
 *   - Parallelism: use multiple CPU cores simultaneously
 *   - Concurrency: keep UI responsive while doing background work
 *   - Performance: overlap I/O-bound and CPU-bound work
 *
 * THE CHALLENGES:
 *   - Race conditions: two threads write the same variable simultaneously
 *   - Deadlocks: two threads wait for each other forever
 *   - Data races: undefined behavior when threads access shared data unsafely
 *
 * MENTAL MODEL: Threads are like workers in a kitchen.
 * Multiple chefs (threads) can work simultaneously, which is great —
 * but if two chefs grab the same pan (shared variable) at the same time
 * without coordination (a mutex), the result is chaos.
 * A mutex is like a sign on the pan: "I'm using this — hands off."
 */

#include <iostream>
#include <thread>      /* std::thread */
#include <mutex>       /* std::mutex, std::lock_guard, std::unique_lock */
#include <atomic>      /* std::atomic — lock-free thread-safe integers */
#include <future>      /* std::future, std::async, std::promise */
#include <vector>
#include <string>
#include <chrono>
#include <numeric>     /* accumulate */
using namespace std;

/* Convenience alias */
using namespace chrono_literals;   /* allows: 100ms, 1s, etc. */

/* =========================================================================
 * BASIC THREAD CREATION
 * ========================================================================= */
void worker_function(int id, const string &message)
{
    this_thread::sleep_for(10ms * id);   /* stagger output */
    cout << "[Thread " << id << "] " << message << '\n';
}

void demo_basic_threads()
{
    cout << "=== Basic Threads ===\n";

    /* Create threads — they start immediately */
    thread t1(worker_function, 1, "Hello from thread 1");
    thread t2(worker_function, 2, "Hello from thread 2");
    thread t3([](){ cout << "[Thread 3] Lambda thread\n"; });  /* lambda */

    /* join() waits for the thread to finish.
     * CRITICAL: every thread must be either join()'d or detach()'d
     * before the thread object is destroyed, or std::terminate is called. */
    t1.join();
    t2.join();
    t3.join();

    cout << "All threads finished\n\n";
}

/* =========================================================================
 * RACE CONDITION — the danger of unsynchronized shared state
 * ========================================================================= */
int g_unsafe_counter = 0;    /* shared but unprotected — DANGEROUS */
mutex g_mutex;               /* protects g_safe_counter */
int g_safe_counter = 0;

void demo_race_condition()
{
    cout << "=== Race Condition vs Mutex ===\n";
    g_unsafe_counter = 0;
    g_safe_counter   = 0;

    /* Each thread increments the counter 10,000 times */
    const int ITERATIONS = 10000;

    auto unsafe_inc = [&]() {
        for (int i = 0; i < ITERATIONS; i++) {
            g_unsafe_counter++;   /* RACE CONDITION: read-modify-write is not atomic */
        }
    };

    auto safe_inc = [&]() {
        for (int i = 0; i < ITERATIONS; i++) {
            lock_guard<mutex> lock(g_mutex);  /* RAII lock: locked on construction */
            g_safe_counter++;                  /* protected — only one thread at a time */
        }   /* lock released here (destructor) */
    };

    /* Run 4 threads on each counter */
    {
        vector<thread> threads;
        for (int i = 0; i < 4; i++) threads.emplace_back(unsafe_inc);
        for (auto &t : threads) t.join();
    }

    {
        vector<thread> threads;
        for (int i = 0; i < 4; i++) threads.emplace_back(safe_inc);
        for (auto &t : threads) t.join();
    }

    cout << "Expected:         " << 4 * ITERATIONS << '\n';
    cout << "Unsafe counter:   " << g_unsafe_counter
         << " (WRONG due to race condition)\n";
    cout << "Safe counter:     " << g_safe_counter
         << " (CORRECT — mutex protected)\n\n";
}

/* =========================================================================
 * ATOMIC — lock-free thread-safe operations for simple values
 * Much faster than mutex for simple increment/decrement.
 * ========================================================================= */
void demo_atomic()
{
    cout << "=== Atomic Variables ===\n";

    atomic<int> counter{0};
    const int ITERATIONS = 100000;

    auto inc = [&]() {
        for (int i = 0; i < ITERATIONS; i++) {
            counter++;   /* atomic increment — no mutex needed */
        }
    };

    vector<thread> threads;
    for (int i = 0; i < 4; i++) threads.emplace_back(inc);
    for (auto &t : threads) t.join();

    cout << "Atomic counter: " << counter << " (expected " << 4 * ITERATIONS << ")\n\n";
}

/* =========================================================================
 * FUTURES AND ASYNC — running work asynchronously and getting results
 *
 * std::async() launches a function asynchronously and returns a std::future<T>.
 * future.get() blocks until the result is ready (like await in other languages).
 * ========================================================================= */
long long sum_range(int start, int end)
{
    long long total = 0;
    for (int i = start; i <= end; i++) total += i;
    return total;
}

void demo_async()
{
    cout << "=== Async and Futures ===\n";

    /* Serial computation */
    auto t_start = chrono::high_resolution_clock::now();
    long long serial_result = sum_range(1, 100000000);
    auto t_serial = chrono::high_resolution_clock::now() - t_start;

    /* Parallel computation using async */
    t_start = chrono::high_resolution_clock::now();

    /* Each future runs sum_range concurrently */
    auto f1 = async(launch::async, sum_range, 1,          25000000);
    auto f2 = async(launch::async, sum_range, 25000001,   50000000);
    auto f3 = async(launch::async, sum_range, 50000001,   75000000);
    auto f4 = async(launch::async, sum_range, 75000001,  100000000);

    /* .get() blocks until each future is ready and returns the result */
    long long parallel_result = f1.get() + f2.get() + f3.get() + f4.get();
    auto t_parallel = chrono::high_resolution_clock::now() - t_start;

    cout << "Serial   result: " << serial_result   << " time: "
         << chrono::duration_cast<chrono::milliseconds>(t_serial).count() << "ms\n";
    cout << "Parallel result: " << parallel_result << " time: "
         << chrono::duration_cast<chrono::milliseconds>(t_parallel).count() << "ms\n";
    cout << "Results match: " << boolalpha << (serial_result == parallel_result) << "\n\n";
}

/* =========================================================================
 * UNIQUE_LOCK — more flexible than lock_guard
 * lock_guard: always locked until destroyed
 * unique_lock: can unlock/relock; required for condition_variable
 * ========================================================================= */
#include <condition_variable>

mutex g_cv_mutex;
condition_variable g_cv;
bool g_data_ready = false;
int  g_shared_data = 0;

void producer()
{
    this_thread::sleep_for(50ms);  /* simulate work */
    {
        unique_lock<mutex> lock(g_cv_mutex);
        g_shared_data = 42;
        g_data_ready = true;
        cout << "[Producer] Data produced: " << g_shared_data << '\n';
    }
    g_cv.notify_one();   /* wake up one waiting consumer */
}

void consumer()
{
    unique_lock<mutex> lock(g_cv_mutex);
    /* wait() releases the lock and suspends until notified,
     * then re-acquires the lock and checks the condition */
    g_cv.wait(lock, []{ return g_data_ready; });   /* spurious wake-up safe */
    cout << "[Consumer] Data consumed: " << g_shared_data << '\n';
}

void demo_condition_variable()
{
    cout << "=== Producer-Consumer with condition_variable ===\n";
    thread prod(producer);
    thread cons(consumer);
    prod.join();
    cons.join();
    cout << '\n';
}

int main()
{
    demo_basic_threads();
    demo_race_condition();
    demo_atomic();
    demo_async();
    demo_condition_variable();
    return 0;
}

/*
 * Exercise:
 * 1. Write a thread-safe queue using mutex and condition_variable.
 *    Implement push(T) and T pop() where pop() blocks if the queue is empty.
 *    Test with multiple producer threads pushing numbers and a consumer printing them.
 *
 * 2. Implement a parallel map: split a vector into N chunks, use N threads
 *    to apply a function to each chunk, then merge the results.
 *    Compare performance to a single-threaded version for large vectors.
 *
 * 3. What is a deadlock? Write a minimal example of two threads that deadlock
 *    (thread A holds mutex1 and waits for mutex2; thread B holds mutex2 and
 *    waits for mutex1). Then fix it using std::lock() which acquires multiple
 *    mutexes without deadlocking.
 *
 * 4. When should you use std::atomic vs mutex vs lock-free data structures?
 *    Write a benchmark comparing atomic<int>++ vs mutex-protected int++
 *    for 1 million increments across 4 threads.
 */
