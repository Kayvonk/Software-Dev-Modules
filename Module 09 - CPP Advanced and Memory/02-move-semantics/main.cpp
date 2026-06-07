/*
 * Lesson 02: Move Semantics
 * Module 09 — C++ Advanced and Memory
 *
 * Move semantics (C++11) allow transferring resources from one object to
 * another WITHOUT COPYING, making C++ dramatically faster for large objects.
 *
 * MENTAL MODEL: Think of "copying" vs "moving" like:
 *   COPY: Photocopying a book — the original stays, you get a duplicate.
 *         Expensive: time, ink, paper.
 *   MOVE: Handing someone a book — the original is gone, they have it now.
 *         Free: you just passed the physical object.
 *
 * KEY CONCEPTS:
 *   lvalue  — something with a name; has a persistent address; can be copied
 *   rvalue  — a temporary; no persistent address; CAN be moved (not copied)
 *   T&&     — rvalue reference — "this is a temporary, steal from it"
 *   std::move() — casts an lvalue to rvalue — "I'm done with this, take it"
 *   Move constructor  — T(T&& other) — transfers resources from other
 *   Move assignment   — T& operator=(T&& other) — transfers, releasing old resource
 *
 * The RULE OF FIVE (modern C++):
 * If a class manages a resource (raw ptr, file handle, etc.), define all 5:
 *   1. Destructor
 *   2. Copy constructor
 *   3. Copy assignment
 *   4. Move constructor
 *   5. Move assignment
 */

#include <iostream>
#include <string>
#include <vector>
#include <utility>   /* std::move, std::swap */
using namespace std;

/* =========================================================================
 * DEMONSTRATION CLASS: DynamicArray
 * Manages heap memory — perfect to show why move semantics matter
 * ========================================================================= */
class DynamicArray {
    int    *m_data;
    size_t  m_size;
    string  m_name;   /* for tracking in demos */

public:
    /* 1. Constructor */
    DynamicArray(size_t size, string name = "unnamed")
        : m_data(new int[size]), m_size(size), m_name(std::move(name))
    {
        for (size_t i = 0; i < m_size; i++) m_data[i] = (int)i;
        cout << "  [+] DynamicArray '" << m_name << "' constructed (size=" << m_size << ")\n";
    }

    /* 2. Destructor */
    ~DynamicArray()
    {
        cout << "  [-] DynamicArray '" << m_name << "' destroyed\n";
        delete[] m_data;  /* always free in destructor */
    }

    /* 3. COPY CONSTRUCTOR — deep copy: allocate new memory, copy data */
    DynamicArray(const DynamicArray &other)
        : m_data(new int[other.m_size]),   /* allocate NEW array */
          m_size(other.m_size),
          m_name(other.m_name + "_copy")
    {
        for (size_t i = 0; i < m_size; i++) m_data[i] = other.m_data[i];  /* copy data */
        cout << "  [C] DynamicArray COPIED from '" << other.m_name << "' — EXPENSIVE!\n";
    }

    /* 4. COPY ASSIGNMENT — release old, deep copy new */
    DynamicArray &operator=(const DynamicArray &other)
    {
        if (this == &other) return *this;   /* self-assignment check */
        cout << "  [=] DynamicArray copy-assigned from '" << other.m_name << "' — EXPENSIVE!\n";

        delete[] m_data;                      /* release old resource */
        m_size = other.m_size;
        m_data = new int[m_size];             /* allocate new */
        m_name = other.m_name + "_assigned";
        for (size_t i = 0; i < m_size; i++) m_data[i] = other.m_data[i];
        return *this;
    }

    /* 5a. MOVE CONSTRUCTOR — steal resources, leave other in valid empty state */
    DynamicArray(DynamicArray &&other) noexcept
        : m_data(other.m_data),    /* STEAL the pointer — no allocation! */
          m_size(other.m_size),
          m_name(std::move(other.m_name))   /* move the string too */
    {
        other.m_data = nullptr;   /* leave other in safe, empty state */
        other.m_size = 0;
        cout << "  [M] DynamicArray MOVED — FREE!\n";
    }

    /* 5b. MOVE ASSIGNMENT — release old, steal from other */
    DynamicArray &operator=(DynamicArray &&other) noexcept
    {
        if (this == &other) return *this;
        cout << "  [=M] DynamicArray move-assigned — FREE!\n";

        delete[] m_data;              /* release our old resource */
        m_data = other.m_data;        /* steal */
        m_size = other.m_size;
        m_name = std::move(other.m_name);

        other.m_data = nullptr;       /* leave in valid state */
        other.m_size = 0;
        return *this;
    }

    /* Utility */
    size_t size() const { return m_size; }
    int &operator[](size_t i) { return m_data[i]; }
    const string &name() const { return m_name; }

    void print() const {
        cout << "  Array '" << m_name << "': [";
        for (size_t i = 0; i < min(m_size, (size_t)5); i++) {
            cout << m_data[i];
            if (i < m_size - 1 && i < 4) cout << ", ";
        }
        if (m_size > 5) cout << "...";
        cout << "]\n";
    }
};

/* =========================================================================
 * LVALUE vs RVALUE demonstration
 * ========================================================================= */
void lvalue_rvalue_demo()
{
    cout << "\n=== lvalue vs rvalue ===\n";

    int x = 5;         /* x is an lvalue — has a name, has an address */
    int y = x + 3;     /* (x + 3) is an rvalue — temporary, no persistent address */
    int z = 10;        /* z is an lvalue */

    /* Lvalue reference — binds to lvalues */
    int &ref = x;      /* OK */
    /* int &bad = 5;  // ERROR: can't bind non-const lvalue ref to rvalue */

    /* Const lvalue reference — binds to both lvalues and rvalues */
    const int &cref = 5;   /* OK — const ref extends rvalue lifetime */

    /* Rvalue reference — binds ONLY to rvalues */
    int &&rref = 5;         /* OK: rvalue reference to literal */
    int &&rref2 = x + z;    /* OK: rvalue reference to temporary expression */
    /* int &&bad = x;  // ERROR: x is an lvalue */

    cout << "x (lvalue)  = " << x << '\n';
    cout << "rref (rref) = " << rref << '\n';

    (void)y; (void)ref; (void)cref; (void)rref2;
}

/* =========================================================================
 * MOVE SEMANTICS WITH FUNCTION RETURNS
 * ========================================================================= */
DynamicArray create_large_array(size_t n)
{
    DynamicArray arr(n, "local_in_function");
    /* In C++17, NRVO (Named Return Value Optimization) often eliminates
     * even the move here — but the move constructor is there as a fallback */
    return arr;   /* moved or NRVO-optimized */
}

int main()
{
    cout << "=== Copy vs Move ===\n";

    DynamicArray original(5, "original");
    original.print();

    cout << "\n-- Copy construction --\n";
    DynamicArray copied = original;   /* copy constructor: expensive */
    copied.print();

    cout << "\n-- Move construction (from rvalue) --\n";
    DynamicArray moved = std::move(original);   /* move constructor: free */
    /* original is now in a "moved-from" state: do NOT use it! */
    moved.print();
    cout << "  original.size() after move = " << original.size() << " (empty)\n";

    cout << "\n-- Assignment operations --\n";
    DynamicArray a(3, "A"), b(3, "B");
    a = b;              /* copy assignment: expensive */
    a = DynamicArray(4, "temp");   /* move assignment: free (temp is rvalue) */

    cout << "\n-- Return value from function --\n";
    DynamicArray returned = create_large_array(6);
    returned.print();

    cout << "\n-- std::move into vector --\n";
    vector<DynamicArray> vec;
    DynamicArray v1(3, "v1"), v2(3, "v2");
    vec.push_back(std::move(v1));   /* move: free */
    vec.push_back(std::move(v2));   /* move: free */
    /* v1 and v2 are in moved-from state — don't use them */

    cout << "\n-- Perfect forwarding (brief intro) --\n";
    /* emplace_back constructs IN PLACE — no copy or move of the object */
    vector<DynamicArray> vec2;
    vec2.emplace_back(3, "emplace1");  /* constructs directly in vector storage */
    vec2.emplace_back(4, "emplace2");

    cout << "\n=== Cleanup (destructors called in reverse order) ===\n";
    return 0;
}

/*
 * Exercise:
 * 1. Add a move-aware swap function:
 *    void swap(DynamicArray& a, DynamicArray& b) using std::move.
 *    Verify it performs 3 moves and 0 copies (by counting constructor calls).
 *
 * 2. Implement a simplified version of std::unique_ptr for int:
 *    class UniqueIntPtr {
 *      int *m_ptr;
 *    public:
 *      // Delete copy constructor and copy assignment
 *      // Implement move constructor and move assignment
 *      // Implement dereference operator*
 *      // Implement destructor
 *    };
 *
 * 3. Add a global copy_count and move_count to DynamicArray.
 *    Increment copy_count in the copy ctor/assignment, move_count in move.
 *    Create a vector<DynamicArray> of 10 elements using push_back vs
 *    emplace_back. Compare the counts.
 *
 * 4. What does "noexcept" do on the move constructor?
 *    Why does std::vector use move operations only if they're noexcept?
 *    (Hint: think about what happens if a move throws during vector reallocation.)
 */
