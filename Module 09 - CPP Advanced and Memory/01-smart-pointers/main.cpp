/*
 * Lesson 01: Smart Pointers
 * Module 09 — C++ Advanced and Memory
 *
 * Raw pointers (int*, MyClass*) require manual memory management.
 * Forget free()/delete → memory leak.
 * Use after free → undefined behavior.
 * Double free → heap corruption.
 *
 * SMART POINTERS are objects that WRAP a raw pointer and automatically
 * call delete when they go out of scope. This is RAII applied to memory.
 *
 * THREE KINDS:
 *   unique_ptr<T>  — ONE owner; non-copyable, movable; overhead = zero
 *   shared_ptr<T>  — MULTIPLE owners; reference counted; small overhead
 *   weak_ptr<T>    — Non-owning observer of a shared_ptr; breaks cycles
 *
 * MENTAL MODEL:
 *   unique_ptr → a safety deposit box with ONE key. When you lose the key
 *                (pointer goes out of scope), the box is destroyed.
 *   shared_ptr → a shared apartment with a key for each tenant. The lease
 *                ends (memory freed) when the LAST tenant leaves.
 *   weak_ptr   → a window you can look through, but not a key. You don't
 *                own the apartment — you just observe it. You must check
 *                if the apartment still exists before you enter.
 */

#include <iostream>
#include <memory>    /* unique_ptr, shared_ptr, weak_ptr, make_unique, make_shared */
#include <string>
#include <vector>
using namespace std;

/* =========================================================================
 * TEST CLASS — prints when constructed and destroyed so we can observe lifetime
 * ========================================================================= */
class Resource {
    string m_name;
    int    m_value;

public:
    Resource(const string &name, int value)
        : m_name(name), m_value(value)
    {
        cout << "  [+] Resource '" << m_name << "' created (value=" << m_value << ")\n";
    }

    ~Resource() {
        cout << "  [-] Resource '" << m_name << "' destroyed\n";
    }

    void use() const {
        cout << "  Using resource '" << m_name << "' (value=" << m_value << ")\n";
    }

    int get_value() const { return m_value; }
    const string &get_name() const { return m_name; }
};

/* =========================================================================
 * UNIQUE_PTR DEMO
 * ========================================================================= */
void demo_unique_ptr()
{
    cout << "\n=== unique_ptr ===\n";

    /* ALWAYS use make_unique — never use raw new with smart pointers */
    {
        auto p = make_unique<Resource>("UniqueRes", 42);
        p->use();   /* access members with -> like a raw pointer */
        cout << "Value: " << p->get_value() << '\n';

        /* unique_ptr is NOT copyable — only movable */
        /* auto p2 = p;  // COMPILE ERROR: copy is deleted */

        /* Transfer ownership with std::move */
        auto p2 = move(p);   /* p is now null; p2 owns the resource */
        cout << "After move: p is " << (p ? "valid" : "null") << '\n';
        p2->use();

        /* p2 goes out of scope here → destructor called → memory freed */
    }
    cout << "After scope: resource destroyed\n";

    /* Returning from a function — safe because of RVO/NRVO */
    auto create_resource = [](string name) {
        return make_unique<Resource>(name, 100);
    };

    auto r = create_resource("ReturnedRes");
    r->use();

    /* unique_ptr in a vector — holds a collection of polymorphic objects */
    cout << "\nunique_ptr in vector:\n";
    vector<unique_ptr<Resource>> resources;
    resources.push_back(make_unique<Resource>("A", 1));
    resources.push_back(make_unique<Resource>("B", 2));
    resources.push_back(make_unique<Resource>("C", 3));

    for (const auto &res : resources) {
        res->use();
    }
    /* All resources freed when vector is destroyed */

    /* Get the raw pointer (without giving up ownership) */
    auto ptr = make_unique<Resource>("RawAccess", 7);
    Resource *raw = ptr.get();   /* raw pointer — don't delete this! */
    raw->use();                   /* ptr still owns it */
    /* ptr destroyed at end of scope */
}

/* =========================================================================
 * SHARED_PTR DEMO
 * ========================================================================= */
void demo_shared_ptr()
{
    cout << "\n=== shared_ptr ===\n";

    /* shared_ptr uses REFERENCE COUNTING.
     * Each copy increments the count. Each destruction decrements.
     * Memory is freed when the count reaches 0. */

    shared_ptr<Resource> p1;
    {
        auto p2 = make_shared<Resource>("SharedRes", 99);
        cout << "Reference count after make_shared: " << p2.use_count() << '\n';

        p1 = p2;  /* copy is allowed — both p1 and p2 own the resource */
        cout << "Reference count after copy: " << p1.use_count() << '\n';

        {
            auto p3 = p1;
            cout << "Reference count with p3: " << p1.use_count() << '\n';
            /* p3 goes out of scope here — count decrements */
        }
        cout << "Reference count after p3 scope: " << p1.use_count() << '\n';

        /* p2 goes out of scope here — count decrements to 1 */
    }
    cout << "Reference count after p2 scope: " << p1.use_count() << '\n';
    p1->use();  /* still valid — p1 still holds a reference */

    /* Resource freed when p1 goes out of scope */
}

/* =========================================================================
 * WEAK_PTR — breaks reference cycles
 *
 * If two shared_ptrs point to each other (cycle), reference count never
 * reaches 0 → MEMORY LEAK. weak_ptr observes without owning.
 * ========================================================================= */
struct Node {
    string name;
    shared_ptr<Node> next;    /* owning — strong reference */
    weak_ptr<Node>   back;    /* observing — weak reference, no cycle */

    Node(const string &n) : name(n) {
        cout << "  Node '" << name << "' created\n";
    }
    ~Node() {
        cout << "  Node '" << name << "' destroyed\n";
    }
};

void demo_weak_ptr()
{
    cout << "\n=== weak_ptr (breaking cycles) ===\n";

    {
        auto a = make_shared<Node>("A");
        auto b = make_shared<Node>("B");
        auto c = make_shared<Node>("C");

        a->next = b;   /* A → B (strong) */
        b->next = c;   /* B → C (strong) */
        c->back = a;   /* C ⇝ A (weak — no cycle!) */

        /* Check if weak pointer is still alive */
        if (auto locked = c->back.lock()) {  /* lock() → temporary shared_ptr */
            cout << "  C's back points to: " << locked->name << '\n';
        }

        cout << "  a count: " << a.use_count()
             << "  b count: " << b.use_count()
             << "  c count: " << c.use_count() << '\n';
    }
    /* All nodes destroyed here — no leak because back is weak */
    cout << "All nodes freed (no cycle leak)\n";
}

/* =========================================================================
 * CHOOSING THE RIGHT SMART POINTER
 * ========================================================================= */
void demo_guidelines()
{
    cout << "\n=== Guidelines ===\n";

    cout << R"(
  Rule 1: Prefer unique_ptr by default.
          → Zero overhead, clear ownership, non-copyable.

  Rule 2: Use shared_ptr when ownership is genuinely shared.
          → Multiple things must keep the resource alive.

  Rule 3: Use weak_ptr to break cycles in shared_ptr graphs.
          → Also for caches: observe without extending lifetime.

  Rule 4: Pass raw pointers/references to functions, not smart pointers.
          → void process(Resource &r) — caller retains ownership.
          → void process(Resource *r) — nullable version.
          → Don't pass shared_ptr& unless you need to change ownership.

  Rule 5: Never use raw new/delete — always use make_unique/make_shared.
          → Exception safety: if constructor throws, make_unique won't leak.
)";
}

int main()
{
    demo_unique_ptr();
    demo_shared_ptr();
    demo_weak_ptr();
    demo_guidelines();

    cout << "\n=== main() ending — remaining smart pointers freed ===\n";
    return 0;
}

/*
 * Exercise:
 * 1. Write a function unique_ptr<Resource> factory(const string& name)
 *    that creates and returns a Resource wrapped in a unique_ptr.
 *    Call it in main() and verify the destructor runs at end of scope.
 *
 * 2. Create two shared_ptr<Node> objects that point to each other
 *    (a.next = b, b.back_ref = a). Make both 'back_ref' fields use
 *    shared_ptr. Run the program — do the destructors run?
 *    Now change one to weak_ptr. Do the destructors run now?
 *
 * 3. Write a simple shared_ptr<int> cache:
 *    map<string, weak_ptr<int>> cache;
 *    When a key is requested, check if the weak_ptr is still alive.
 *    If yes, return the locked shared_ptr. If no, create a new one.
 *    This is the "weak pointer as cache observer" pattern.
 *
 * 4. What is the overhead of shared_ptr vs unique_ptr vs raw pointer?
 *    Research what a "control block" is. When is the control block
 *    allocated, and when does it get freed (hint: separate from the object)?
 */
