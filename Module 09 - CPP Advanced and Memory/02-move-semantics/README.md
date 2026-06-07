# Move Semantics

## What You'll Learn
- The difference between lvalues and rvalues
- Why copying large objects is expensive and how moves avoid that cost
- The move constructor and move assignment operator
- `std::move` — casting an lvalue to an rvalue reference
- The Rule of Five for resource-managing classes
- `noexcept` on move operations and why it matters

## Explanation

Before C++11, whenever you returned a large object from a function or stored one in a vector, C++ had to copy it — allocating new memory and copying every byte. For small objects this is fine, but for a vector with a million elements, that copy is catastrophic. Move semantics solve this: instead of copying ("photocopying the book"), you *move* the resource ("handing over the physical book"). The original object is left in a valid but empty state, and the new object takes ownership of the resource without any allocation.

The fundamental insight is the distinction between lvalues and rvalues. An *lvalue* is something with a name and a persistent address — a variable, an array element, a dereferenced pointer. An *rvalue* is a temporary that doesn't persist — the result of an expression like `x + y`, a literal like `42`, or the return value of a function. You can take an lvalue's address (with `&`); you can't take an rvalue's address. C++ allows *moving from rvalues* because nobody else is going to use them — they're about to be destroyed anyway.

`std::move` is just a cast — it doesn't move anything by itself. It converts an lvalue into an rvalue reference, which tells the compiler "I'm done with this lvalue, it's OK to move from it." After a move, the original object is in a "moved-from" state: valid (no crash if you access it) but empty (the internal data is gone). Accessing a moved-from object's data is undefined behavior; you should only reassign it or let it be destroyed.

## Key Concepts

```cpp
/* lvalue vs rvalue */
int x = 5;          // x is an lvalue (has a name, an address)
int y = x + 3;      // (x+3) is an rvalue (temporary expression)
int &&rr = x + 3;   // rvalue reference — binds to temporaries
```

```cpp
/* Move constructor — steal resources */
class Buffer {
    int *m_data;
    size_t m_size;
public:
    // Move constructor: steal other's pointer, leave it null
    Buffer(Buffer &&other) noexcept
        : m_data(other.m_data), m_size(other.m_size)
    {
        other.m_data = nullptr;  // leave in valid state
        other.m_size = 0;
    }
    // Move assignment: release old, steal new
    Buffer &operator=(Buffer &&other) noexcept {
        if (this == &other) return *this;
        delete[] m_data;         // free our old resource
        m_data = other.m_data;   // steal
        m_size = other.m_size;
        other.m_data = nullptr;
        other.m_size = 0;
        return *this;
    }
};
```

```cpp
/* std::move — cast lvalue to rvalue to enable moving */
Buffer b1(1000);
Buffer b2 = std::move(b1);   // move constructor: free!
// b1 is now in moved-from state (data is null) — don't use b1!

/* After move, b2 owns the data, b1 is empty */
```

```cpp
/* Rule of Five: if you define one, define all five */
class Resource {
public:
    ~Resource();                          // 1. Destructor
    Resource(const Resource &);           // 2. Copy constructor
    Resource &operator=(const Resource&); // 3. Copy assignment
    Resource(Resource &&) noexcept;       // 4. Move constructor
    Resource &operator=(Resource &&) noexcept; // 5. Move assignment
};
```

## Common Mistakes

**Mistake 1: Using a moved-from object**
After `std::move`, the object is in an indeterminate (but valid) state. Reading its data is undefined behavior.

```cpp
vector<int> v = {1, 2, 3};
auto v2 = std::move(v);
cout << v.size();    // UB? implementation-defined — v may be empty
cout << v2.size();   // 3 — v2 has the data
// Rule: after move, don't use the source object
```

**Mistake 2: Forgetting `noexcept` on move operations**
`std::vector` will only use move operations during reallocation if they're `noexcept`. Without `noexcept`, it falls back to copying — negating all the performance benefits.

```cpp
// Without noexcept — vector uses copy during reallocation!
class Widget {
    Widget(Widget &&other);  // no noexcept — vector won't move

    Widget(Widget &&other) noexcept;  // noexcept — vector will move
};
```

**Mistake 3: `std::move` on a `const` object**
Moving from a `const` object calls the *copy* constructor, not the move constructor, because you can't modify (or steal from) a const object.

```cpp
const vector<int> cv = {1, 2, 3};
auto v2 = std::move(cv);  // calls COPY constructor — no move!
// cv is still valid and unchanged
```

## Try It

1. Add copy and move counters (static int variables) to `DynamicArray`. Add 10 elements to a `vector<DynamicArray>` using `push_back`. Compare the move/copy counts to using `emplace_back` or `reserve` first.

2. Write `void efficient_append(vector<string> &dest, vector<string> &&src)` that moves elements from `src` into `dest` without copying. Use `std::move` on individual elements and clear `src` afterward.

3. Implement a simplified `unique_ptr<int>` with: delete copy constructor and assignment, implement move constructor and assignment, `operator*`, and destructor. Verify it cannot be copied and can be moved.

## Summary

Move semantics let C++ transfer resources (heap memory, file handles, network connections) from one object to another without copying — by "stealing" the pointer/handle and leaving the source in a valid-but-empty state. The move constructor (`T(T&&)`) and move assignment (`T& operator=(T&&)`) implement this. `std::move` is a cast that enables moving from named lvalues. Always mark move operations `noexcept` so standard containers use them efficiently. After moving from an object, don't use it again. The Rule of Five: if you define any of destructor, copy constructor, copy assignment, move constructor, or move assignment, you should define all five.
