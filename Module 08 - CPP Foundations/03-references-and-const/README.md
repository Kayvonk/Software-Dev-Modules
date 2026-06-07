# References and const

## What You'll Learn
- What a reference is and how it differs from a pointer
- Pass by value, pass by pointer, and pass by reference
- Why `const T&` is the preferred way to pass large objects to functions
- The four combinations of `const` with pointers
- Returning by reference and range-based for loops with references

## Explanation

A reference in C++ is an alias — a second name for an existing variable. When you write `int &ref = x;`, you're saying "let `ref` be another name for `x`." They share the same memory address. Anything you do to `ref` happens to `x`, and vice versa. Think of it like a legal name change: if Bob legally changes his name to Robert, both names refer to the same person, the same bank account, the same everything. There's no copy.

The practical importance of references is in function parameters. In C, passing a variable to a function always passes a copy — to modify the original, you had to pass a pointer (`int *p`) and then dereference it (`*p = 5`). In C++, you pass a reference (`int &n`) and the function works directly on the original without the `*` boilerplate. The syntax at the call site is identical to pass-by-value (`func(x)` not `func(&x)`), making reference parameters clean and readable.

`const` is one of the most important keywords in C++. Applied to a reference (`const string &`), it creates a contract: "I'm borrowing this object to read it, and I promise not to change it." This pattern — `const T&` — is the idiomatic C++ way to pass any object larger than a few bytes to a function. It avoids copying (efficient) while preventing accidental modification (safe). The compiler enforces the `const` contract — if your function tries to modify a `const` reference, it won't compile.

## Key Concepts

```cpp
/* Reference — alias for an existing variable */
int x = 10;
int &ref = x;    /* ref is another name for x */

ref = 42;        /* modifies x! */
cout << x;       /* prints 42 */
cout << (&x == &ref);  /* prints 1 (true) — same address */
```

```cpp
/* Pass by reference — function modifies the original */
void increment(int &n) {
    n++;          /* no * needed — n is x */
}
int x = 5;
increment(x);    /* no & at call site */
cout << x;       /* 6 */
```

```cpp
/* const reference — read without copying or modifying */
void print(const string &s) {
    cout << s << '\n';  /* can read */
    /* s += "!"; // COMPILE ERROR — const prevents modification */
}

string msg = "Hello, World!";
print(msg);            /* no copy of the string */
print("temporary");    /* const ref can bind to temporaries */
```

```cpp
/* Four const/pointer combinations */
const int *p1 = &x;    /* pointer to const: can't change *p1 */
int * const p2 = &x;   /* const pointer: can't change p2 itself */
const int * const p3 = &x; /* both const: nothing can change */
int *p4 = &x;          /* neither const: full flexibility */
```

```cpp
/* Range-based for with references */
vector<int> v = {1, 2, 3};
for (int &n : v)       { n *= 2; }    /* modify in place */
for (const int &n : v) { cout << n; } /* read-only, no copy */
```

## Common Mistakes

**Mistake 1: Forgetting `&` in a range-based for loop when you need to modify**
Without `&`, the loop variable is a copy — modifying it has no effect on the container.

```cpp
vector<int> v = {1, 2, 3};
for (int n : v)  { n *= 2; }  // modifies copies — v is unchanged!
for (int &n : v) { n *= 2; }  // modifies the actual elements
```

**Mistake 2: Returning a reference to a local variable (dangling reference)**
When a function returns, its local variables are destroyed. A reference to them becomes dangling — pointing to destroyed memory.

```cpp
int &bad_ref() {
    int local = 42;
    return local;   // DANGER: local is destroyed when function returns
}
int &ref = bad_ref();
cout << ref;   // UNDEFINED BEHAVIOR — dangling reference
```

**Mistake 3: Confusing `const int*` with `int* const`**
The position of `const` relative to `*` matters. Reading right-to-left helps: `const int *p` = "p is a pointer to const-int." `int * const p` = "p is a const pointer to int."

```cpp
int x = 1, y = 2;
const int *p = &x;  // can change p (p = &y is OK), but NOT *p
int * const q = &x; // can change *q (q[0] = 5 is OK), but NOT q itself
```

## Try It

1. Write `void swap(int &a, int &b)` using references. Compare the call site to the pointer version `swap(int *a, int *b)`. Which do you prefer?

2. Write `void normalize(vector<double> &v)` that divides every element by the maximum value (so the largest becomes 1.0). Use a range-based for loop with references.

3. Create a function `const string &longer(const string &a, const string &b)` that returns a reference to whichever string is longer. This avoids copying either string. Why must the return type be `const string&`?

## Summary

References are aliases — they share memory with the variable they refer to and require no dereference syntax. Pass by `const T&` is the idiomatic C++ way to pass large objects efficiently without modifying them. Pass by `T&` is the way to let a function modify the caller's variable. References are safer than pointers because they can't be null and can't be reseated. `const` is a compile-time contract that prevents modification — use it liberally to make code's intent clear and catch bugs at compile time.
