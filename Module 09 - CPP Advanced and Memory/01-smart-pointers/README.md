# Smart Pointers

## What You'll Learn
- Why raw pointers require manual memory management and why that's dangerous
- `unique_ptr` — sole ownership, zero overhead, automatic cleanup
- `shared_ptr` — shared ownership via reference counting
- `weak_ptr` — non-owning observation that breaks reference cycles
- `make_unique` and `make_shared` — the only way to create smart pointers
- When to use each type and how to pass them to functions

## Explanation

Raw pointers in C++ require you to manually pair every `new` with a `delete`. This works when code is simple, but falls apart in the real world: exceptions can skip `delete`, multiple ownership paths make it unclear who should delete, and returning pointers from functions transfers ownership ambiguously. Smart pointers solve all of these problems by wrapping a raw pointer in an object that automatically calls `delete` in its destructor.

`unique_ptr` is the simplest and most common smart pointer. It enforces *exclusive ownership* — at most one `unique_ptr` can own a resource at any time. It cannot be copied (copying would create two owners, which is a contradiction), but it can be *moved*, transferring ownership to a new `unique_ptr` and setting the old one to null. The overhead compared to a raw pointer is absolutely zero — the compiler optimizes it away entirely. This is the pointer you should reach for by default: use `make_unique<T>(...)` to create one.

`shared_ptr` allows multiple owners. It maintains a *reference count*: an integer that tracks how many `shared_ptr` objects point to the same resource. Each copy increments the count; each destruction decrements it. When the count reaches zero, the resource is freed. This enables patterns like shared caches, multiple parts of a program sharing a resource, and observer trees. The cost is a small overhead for the reference count increment/decrement operations (usually atomic for thread safety). Use `make_shared<T>(...)` to create one.

## Key Concepts

```cpp
#include <memory>

/* unique_ptr — sole owner, zero overhead */
auto p = make_unique<Widget>("hello");  // ALWAYS use make_unique
p->use();                               // access like raw pointer
auto p2 = move(p);                      // transfer ownership
// p is now null; p2 owns the Widget
// Widget freed when p2 goes out of scope
```

```cpp
/* shared_ptr — shared ownership via reference counting */
auto s1 = make_shared<Widget>("shared");
auto s2 = s1;        // reference count = 2
cout << s1.use_count();  // 2
{
    auto s3 = s1;    // count = 3
}                    // s3 destroyed, count = 2
// Widget freed when both s1 and s2 are destroyed (count → 0)
```

```cpp
/* weak_ptr — observe without owning (breaks reference cycles) */
shared_ptr<Node> n1 = make_shared<Node>("A");
shared_ptr<Node> n2 = make_shared<Node>("B");
n1->next = n2;           // strong reference: A owns B
n2->back = weak_ptr(n1); // weak reference: B observes A (no ownership)

if (auto locked = n2->back.lock()) {  // lock() gives temporary shared_ptr
    locked->use();  // safe — resource exists
}
// No cycle → both nodes freed correctly
```

```cpp
/* Passing to functions — don't pass smart pointers; pass the underlying data */
void process(const Widget &w);   // by ref — caller keeps ownership
void process(Widget *w);         // by ptr — caller keeps ownership, nullable

Widget *raw = p.get();   // get raw pointer without giving up ownership
                          // NEVER delete the raw pointer manually
```

## Common Mistakes

**Mistake 1: Creating a `shared_ptr` from the same raw pointer twice**
This creates two independent reference-counted objects, both thinking they own the same memory. When both count hits zero, the memory is freed twice — double-free, undefined behavior.

```cpp
Widget *raw = new Widget();
shared_ptr<Widget> p1(raw);  // reference count 1
shared_ptr<Widget> p2(raw);  // reference count 1 — SEPARATE control block!
// When both are destroyed: double-free crash

// Correct: create once with make_shared, then copy the shared_ptr
auto p3 = make_shared<Widget>();
auto p4 = p3;  // reference count 2 — SAME control block
```

**Mistake 2: Returning `shared_ptr` from functions unnecessarily**
If the caller doesn't need shared ownership, returning `unique_ptr` is better — zero overhead, and the caller can convert it to `shared_ptr` if needed.

```cpp
// Unnecessary shared ownership — use unique_ptr instead
shared_ptr<Widget> create() { return make_shared<Widget>(); }

// Better
unique_ptr<Widget> create() { return make_unique<Widget>(); }
// Caller can do: shared_ptr<Widget> s = create(); if they need shared ownership
```

**Mistake 3: `shared_ptr` reference cycles causing memory leaks**
If objects A and B each hold a `shared_ptr` to each other, neither count ever reaches zero.

```cpp
struct A { shared_ptr<B> b; };
struct B { shared_ptr<A> a; };  // cycle!

auto a = make_shared<A>();
auto b = make_shared<B>();
a->b = b;  // A→B: count(B) = 2
b->a = a;  // B→A: count(A) = 2
// a and b go out of scope: count(A) = 1, count(B) = 1 — LEAK!

// Fix: use weak_ptr for the back-reference
struct B { weak_ptr<A> a; };   // observes without owning
```

## Try It

1. Write a class `FileHandle` that wraps a `FILE*` (opened with `fopen`). Use RAII to close the file automatically in the destructor. Wrap it in a `unique_ptr` and verify the file is closed when the pointer goes out of scope.

2. Create a `shared_ptr<vector<int>>` and share it between two functions (pass it by value — both get a copy, both increment the count). Modify the vector in one function and verify the change is visible in the other.

3. Build a doubly-linked list where each node has a `shared_ptr<Node> next` and a `weak_ptr<Node> prev`. Verify no memory leak occurs by checking that destructors run when the list is destroyed.

## Summary

Smart pointers automate the "every `new` needs a `delete`" contract that raw pointers require manually. `unique_ptr` enforces exclusive ownership with zero overhead — use it by default. `shared_ptr` supports shared ownership via reference counting with small overhead — use when multiple owners genuinely need to share a resource. `weak_ptr` breaks reference cycles — use it whenever shared objects have back-references. Always use `make_unique` and `make_shared` instead of raw `new`. Pass the underlying object (by reference or raw pointer) to functions rather than passing the smart pointer itself.
