# C++ vs C — What Changed and Why

## What You'll Learn
- How C++ extends C without breaking it
- The key philosophical differences between C and C++
- What object-oriented programming adds over procedural programming
- C++ features that immediately improve on C even before using OOP
- How to read the evolution from C to modern C++

## Explanation

C++ was created by Bjarne Stroustrup in the early 1980s as "C with Classes." The original goal was to add object-oriented programming to C while keeping C's performance and low-level control. True to that goal, C++ is a strict superset of C: virtually all valid C code is also valid C++ code. You can gradually adopt C++ features without rewriting everything from scratch.

The core philosophical shift from C to C++ is moving from *procedural* to *object-oriented* thinking. In C, you have data (structs) and functions that operate on that data — and the connection between them is entirely in your head. In C++, you have *classes* that bundle data and the functions that operate on it into a single unit. A class is like a blueprint for a machine: it specifies what data the machine stores (member variables) and what operations it can perform (member functions, also called methods). You can create as many instances of that machine as you want, each with its own data.

But even before you touch classes or OOP, C++ gives you immediate quality-of-life improvements over C. References (aliases for variables) eliminate much of the pointer boilerplate for pass-by-reference. `std::string` replaces fragile null-terminated char arrays. `std::cout` replaces `printf` with type-safe output. `new`/`delete` replace `malloc`/`free`. The Standard Template Library (STL) gives you `std::vector`, `std::map`, and dozens of well-tested containers and algorithms. You can write safer, more expressive code without writing a single class.

## Key Concepts

```cpp
// C style: struct + separate function
struct Point { double x, y; };
double distance_c(struct Point a, struct Point b) { /* ... */ }

// C++ style: class with method
class Point {
public:
    double x, y;
    double distanceTo(const Point& other) const { /* ... */ }
};
```

```cpp
// C++ improvements over C — available immediately
#include <iostream>   // instead of stdio.h
#include <string>     // instead of char arrays
#include <vector>     // instead of malloc'd arrays

std::string name = "Alice";  // no buffer overflow, no strncpy
std::vector<int> nums = {1, 2, 3, 4, 5};  // dynamic array with safety

std::cout << "Hello, " << name << "!\n";  // type-safe output
```

```cpp
// References — pass by reference without pointer syntax
void increment(int& n) {   // & in parameter = reference
    n++;                    // no * needed — n IS the original variable
}
int x = 5;
increment(x);              // no & when calling — just pass x
// x is now 6
```

```cpp
// Function overloading — same name, different parameter types
int    square(int n)    { return n * n; }
double square(double n) { return n * n; }

// C++ picks the right one based on argument type
cout << square(5)   << "\n";   // calls int version
cout << square(3.0) << "\n";   // calls double version
```

```
Key C++ features by category:

OOP Features:
  - Classes with methods
  - Access control (public/private/protected)
  - Constructors and destructors
  - Inheritance and polymorphism
  - Virtual functions

Safety improvements over C:
  - References (no raw pointer syntax for simple by-ref)
  - std::string (no manual buffer management)
  - new/delete (type-safe allocation)
  - RAII (resources released automatically)

Generic Programming:
  - Templates (type-safe generic code)
  - STL containers and algorithms

Modern C++ (C++11 and beyond):
  - Smart pointers (auto memory management)
  - Lambda expressions
  - Move semantics
  - Range-based for loops
  - auto type deduction
```

## Common Mistakes

**Mistake 1: Thinking C++ is just "C with classes added on top"**
C++ has evolved dramatically since its C-with-classes origins. Modern C++ (C++11, C++14, C++17, C++20) is a fundamentally different language in many ways — smart pointers, lambdas, move semantics, concepts, modules. Beginners sometimes write "C with cout" (using C++ syntax but C idioms) when modern C++ would be much safer and more expressive.

**Mistake 2: Using `printf` and `scanf` in C++ instead of streams**
`printf` and `scanf` are type-unsafe — the compiler can't verify that format strings match arguments. C++'s `std::cout` and `std::cin` are type-safe by design.

```cpp
// C-style: type-unsafe
int x = 42;
printf("%s\n", x);  // compiles, crashes at runtime — wrong type!

// C++ style: type-safe — won't even compile with wrong type
std::cout << x << "\n";  // always correct
```

**Mistake 3: Mixing `new`/`delete` with `malloc`/`free`**
These are not interchangeable. `new` calls the constructor; `delete` calls the destructor. `malloc`/`free` don't. Mixing them causes undefined behavior.

```cpp
class MyClass { /* has constructor/destructor */ };
MyClass *obj = (MyClass*)malloc(sizeof(MyClass));  // constructor NOT called!
free(obj);  // destructor NOT called!

MyClass *obj2 = new MyClass();  // constructor called
delete obj2;                    // destructor called — correct
```

## Try It

1. Write a simple C program with a struct and a function that operates on it. Then rewrite it in C++ as a class with a method. How does the C++ version change what the *caller's* code looks like?

2. Compare `char name[50]` (C-style string) with `std::string name` (C++ string). Write code that concatenates two strings using each approach. Which is easier? Which is safer?

3. Look up the C++ Core Guidelines (isocpp.github.io/CppCoreGuidelines). Find the section on resource management. What does the guideline say about using raw `new`/`delete` vs. smart pointers?

## Summary

C++ extends C with object-oriented features (classes, inheritance, polymorphism), generic programming (templates), and a vastly richer standard library. The key shift is from separating data and functions (C) to encapsulating them together (C++ classes). Even without using OOP, C++ immediately improves on C with references, `std::string`, `std::vector`, type-safe I/O, and RAII-based resource management. Modern C++ (C++11 and later) is a significantly different language from old-style C++, and the modern idioms should be preferred whenever possible.
