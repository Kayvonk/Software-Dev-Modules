/*
 * Lesson 03: RAII (Resource Acquisition Is Initialization)
 * Module 09 — C++ Advanced and Memory
 *
 * RAII is the most important idiom in C++ for safe resource management.
 *
 * PRINCIPLE: Tie the LIFETIME of a resource to the LIFETIME of an object.
 *   - Acquire the resource in the constructor
 *   - Release the resource in the destructor
 *   - The compiler guarantees the destructor runs when the object goes out of scope
 *
 * MENTAL MODEL: RAII is like a gym locker.
 * When you take a locker (constructor), you get the key and the locker is yours.
 * When you leave the gym (scope ends), you automatically return the key and
 * the locker is released — whether you leave normally or because of an emergency.
 * You can't "forget" to return the key; the mechanism guarantees it.
 *
 * RESOURCES RAII manages:
 *   - Heap memory         → std::unique_ptr / std::shared_ptr
 *   - File handles        → std::fstream or custom FileHandle class
 *   - Mutex locks         → std::lock_guard, std::unique_lock
 *   - Database connections, sockets, GPU resources, etc.
 *
 * WHY it works: C++ GUARANTEES that destructors run when objects go out of scope,
 * even if an exception is thrown. This is called "stack unwinding."
 */

#include <iostream>
#include <fstream>   /* ifstream, ofstream — RAII file handles */
#include <mutex>     /* mutex, lock_guard — RAII mutex wrapper */
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

/* =========================================================================
 * EXAMPLE 1: RAII File Handle
 *
 * std::fstream is RAII already — file is closed in the destructor.
 * We'll also build a CUSTOM RAII wrapper to understand the pattern.
 * ========================================================================= */
class FileHandle {
    FILE *m_fp;
    string m_path;

public:
    FileHandle(const string &path, const string &mode)
        : m_fp(fopen(path.c_str(), mode.c_str())), m_path(path)
    {
        if (m_fp == nullptr) {
            throw runtime_error("Failed to open file: " + path);
        }
        cout << "  [FileHandle] Opened: " << path << '\n';
    }

    /* RAII destructor — file is ALWAYS closed when FileHandle goes out of scope */
    ~FileHandle()
    {
        if (m_fp) {
            fclose(m_fp);
            cout << "  [FileHandle] Closed: " << m_path << '\n';
        }
    }

    /* Non-copyable — a file handle has a unique owner */
    FileHandle(const FileHandle &) = delete;
    FileHandle &operator=(const FileHandle &) = delete;

    /* Movable — ownership can be transferred */
    FileHandle(FileHandle &&other) noexcept
        : m_fp(other.m_fp), m_path(std::move(other.m_path))
    {
        other.m_fp = nullptr;   /* leave in safe state */
    }

    void write(const string &text) {
        if (m_fp) fputs(text.c_str(), m_fp);
    }

    FILE *get() const { return m_fp; }
};

/* =========================================================================
 * EXAMPLE 2: RAII Mutex Lock
 *
 * std::lock_guard is the standard RAII mutex wrapper.
 * It locks the mutex in the constructor, unlocks in the destructor.
 * This guarantees the mutex is ALWAYS released — even if an exception occurs.
 * ========================================================================= */
class SafeCounter {
    int    m_count = 0;
    mutex  m_mutex;

public:
    void increment() {
        lock_guard<mutex> lock(m_mutex);   /* RAII: locks here, unlocks when lock is destroyed */
        m_count++;
        /* mutex automatically released when 'lock' goes out of scope */
        /* even if the function throws */
    }

    int get() const {
        lock_guard<mutex> lock(m_mutex);   /* const method but mutex modification is OK */
        return m_count;
    }
};

/* =========================================================================
 * EXAMPLE 3: RAII Timer — measures elapsed time
 * ========================================================================= */
#include <chrono>

class ScopedTimer {
    string m_label;
    chrono::high_resolution_clock::time_point m_start;

public:
    ScopedTimer(const string &label)
        : m_label(label), m_start(chrono::high_resolution_clock::now())
    {
        cout << "  [Timer] Starting: " << m_label << '\n';
    }

    ~ScopedTimer() {
        auto end = chrono::high_resolution_clock::now();
        auto us = chrono::duration_cast<chrono::microseconds>(end - m_start).count();
        cout << "  [Timer] '" << m_label << "' took " << us << " microseconds\n";
    }
};

/* =========================================================================
 * EXAMPLE 4: RAII with exceptions — the key test
 *
 * If a function throws an exception, all objects in scope are destroyed
 * (stack unwinding). RAII objects release their resources in their
 * destructors — preventing leaks even on the exception path.
 * ========================================================================= */
void function_that_throws()
{
    cout << "  Entering function_that_throws\n";

    auto mem = make_unique<int[]>(1000);   /* heap allocation via RAII */
    FileHandle fh("raii_test.txt", "w");   /* file opened via RAII */
    fh.write("This file is closed even on exception.\n");

    cout << "  About to throw...\n";
    throw runtime_error("Simulated error");

    /* Code here never reached — but destructors for fh and mem ARE called! */
    cout << "  This line never runs\n";
}

/* =========================================================================
 * EXAMPLE 5: ScopeGuard — run arbitrary cleanup at scope exit
 * A generalized RAII wrapper using lambdas
 * ========================================================================= */
template <typename Cleanup>
class ScopeGuard {
    Cleanup m_cleanup;
    bool    m_dismissed;

public:
    ScopeGuard(Cleanup cleanup)
        : m_cleanup(std::move(cleanup)), m_dismissed(false)
    {}

    ~ScopeGuard() {
        if (!m_dismissed) {
            m_cleanup();   /* run cleanup unless dismissed */
        }
    }

    /* Allow dismissing the guard (cancel cleanup) if everything succeeded */
    void dismiss() { m_dismissed = true; }

    /* Non-copyable, non-movable */
    ScopeGuard(const ScopeGuard &) = delete;
    ScopeGuard(ScopeGuard &&) = delete;
};

/* Helper function to create ScopeGuard with type deduction */
template <typename F>
ScopeGuard<F> make_scope_guard(F cleanup)
{
    return ScopeGuard<F>(std::move(cleanup));
}

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    /* --- RAII File Handle --- */
    cout << "=== RAII FileHandle ===\n";
    {
        FileHandle fh("test.txt", "w");
        fh.write("Hello from RAII!\n");
        /* fh.close() not needed — destructor does it */
    }   /* fh goes out of scope → destructor → fclose() */
    cout << "File closed automatically\n\n";

    /* --- std::fstream (built-in RAII file I/O) --- */
    cout << "=== std::fstream (built-in RAII) ===\n";
    {
        ofstream ofs("fstream_test.txt");
        ofs << "std::fstream is RAII!\n";
    }   /* ofs destructor → file closed */
    cout << "fstream closed automatically\n\n";

    /* --- RAII and exceptions --- */
    cout << "=== RAII with exceptions (stack unwinding) ===\n";
    try {
        function_that_throws();
    } catch (const exception &e) {
        cout << "Caught exception: " << e.what() << '\n';
        cout << "But file and memory were still freed by destructors!\n";
    }
    cout << '\n';

    /* --- SafeCounter with RAII mutex --- */
    cout << "=== SafeCounter (RAII mutex) ===\n";
    SafeCounter counter;
    for (int i = 0; i < 5; i++) counter.increment();
    cout << "Counter: " << counter.get() << '\n\n';

    /* --- ScopedTimer --- */
    cout << "=== ScopedTimer ===\n";
    {
        ScopedTimer timer("vector fill");
        vector<int> v;
        v.reserve(100000);
        for (int i = 0; i < 100000; i++) v.push_back(i);
    }   /* timer goes out of scope → prints elapsed time */
    cout << '\n';

    /* --- ScopeGuard for arbitrary cleanup --- */
    cout << "=== ScopeGuard ===\n";
    {
        cout << "  Entering scope\n";
        auto guard = make_scope_guard([]() {
            cout << "  ScopeGuard cleanup running!\n";
        });
        cout << "  Doing work...\n";
        /* guard goes out of scope → lambda runs */
    }

    {
        cout << "  Scope with dismissed guard\n";
        auto guard = make_scope_guard([]() {
            cout << "  This cleanup won't run (dismissed)\n";
        });
        guard.dismiss();   /* all went well, cancel cleanup */
    }

    /* Clean up test files */
    remove("test.txt");
    remove("raii_test.txt");
    remove("fstream_test.txt");

    return 0;
}

/*
 * Exercise:
 * 1. Write a RAII class 'TempFile' that:
 *    - Creates a temporary file in the constructor (use tmpnam or a fixed name)
 *    - Writes data to it via a write() method
 *    - Deletes the file in the destructor
 *    Verify the file is deleted even if an exception is thrown after creation.
 *
 * 2. Write a RAII class 'PrintSection' that:
 *    - Prints "=== section_name ===" in the constructor
 *    - Prints "=== end ===" in the destructor
 *    Use it to wrap blocks of output code.
 *
 * 3. What does "stack unwinding" mean? Write an example where three RAII
 *    objects are created in a function, then an exception is thrown.
 *    Verify (by counting destructor calls) that all three destructors run
 *    in reverse order of construction.
 *
 * 4. The "Rule of Zero" says: if a class only contains members that manage
 *    their own resources (smart pointers, std::string, std::vector), you
 *    don't need to write any of the Rule of Five. Write a class that follows
 *    the Rule of Zero and explain why it's automatically safe.
 */
