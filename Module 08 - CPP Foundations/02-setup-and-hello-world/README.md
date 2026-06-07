# Setup and Hello, World! (C++)

## What You'll Learn
- How to install G++ and compile C++ programs
- The difference between `<iostream>` and `<stdio.h>`
- Using `std::cout`, `std::cin`, and `std::string`
- Type-safe I/O vs. `printf`'s format strings
- The `auto` keyword and type deduction
- Namespaces and `using namespace std`

## Explanation

C++ compiles with `g++` (the C++ frontend of GCC) rather than `gcc`. The flags are very similar: `-Wall -Wextra` for warnings, `-std=c++17` to use the C++17 standard. The resulting binary works exactly the same way — it's native machine code, just as fast as C.

The biggest surface difference from C is I/O. Instead of `printf("Hello, %d\n", x)`, you write `std::cout << "Hello, " << x << '\n'`. The `<<` operator is overloaded for every built-in type — the compiler automatically knows whether `x` is an int, double, string, or bool and formats it correctly. There's no format string to get wrong, no `%d` vs `%f` confusion. If you try to stream a type that doesn't support `<<`, you get a compile error, not a runtime crash.

`std::string` is one of C++'s most immediate improvements over C. It allocates and grows memory automatically, supports concatenation with `+`, equality comparison with `==`, and has a rich set of methods (`.find()`, `.substr()`, `.replace()`, etc.). You never have to track a buffer size or remember a null terminator. The tradeoff is a slight overhead compared to raw char arrays — but for most programs, that's a completely acceptable price for safety and convenience.

## Key Concepts

```bash
# Compile and run
g++ -Wall -Wextra -std=c++17 -o main main.cpp
./main

# Or use the provided Makefile
make && ./main
make clean
```

```cpp
#include <iostream>
#include <string>
using namespace std;   // lets you write cout instead of std::cout

int main() {
    cout << "Hello, World!" << '\n';   // type-safe output
    return 0;
}
```

```cpp
/* std::string — safe, flexible strings */
string s1 = "Hello";
string s2 = "World";
string s3 = s1 + ", " + s2 + "!";  // concatenation with +
cout << s3.size() << '\n';           // length without '\0'
cout << (s1 == s2) << '\n';          // comparison with ==
```

```cpp
/* auto — compiler deduces the type */
auto x = 42;          // int
auto y = 3.14;        // double
auto s = string("hi"); // string

/* bool — a real boolean type */
bool flag = true;
cout << boolalpha << flag << '\n';  // prints "true" not "1"
```

```cpp
/* Reading input */
string name;
cout << "Enter name: ";
getline(cin, name);   // reads entire line including spaces
cout << "Hello, " << name << '\n';
```

## Common Mistakes

**Mistake 1: Using `endl` everywhere — causes slow output**
`std::endl` outputs `'\n'` *and* flushes the output buffer. Flushing is expensive if done frequently. Use `'\n'` for normal output; reserve `endl` for when you genuinely need an immediate flush (before a long computation, for example).

```cpp
// SLOW: flushes the buffer on every line
for (int i = 0; i < 10000; i++) {
    cout << i << endl;  // endl = '\n' + flush every time
}

// FAST: only flushes once at the end (or when program exits)
for (int i = 0; i < 10000; i++) {
    cout << i << '\n';  // just a newline character
}
```

**Mistake 2: Using `cin >>` when you need `getline`**
`cin >>` stops reading at the first whitespace. `getline` reads the entire line. If you mix them, the newline left in the buffer by `cin >>` can confuse the next `getline`.

```cpp
int age;
cin >> age;           // reads "25", but '\n' remains in the buffer
string name;
getline(cin, name);   // reads the remaining '\n' — name is empty!

// Fix: consume the leftover newline
cin.ignore();         // discard the '\n'
getline(cin, name);   // now reads correctly
```

**Mistake 3: `using namespace std` in header files**
Putting `using namespace std;` in a `.h` file forces every file that includes it to pull in the entire `std` namespace, which can cause name collisions. Only use it in `.cpp` files, or write `std::` explicitly.

## Try It

1. Write a program that asks for the user's first name, last name, and age using `cin >>`. Then print a formatted greeting. What happens if you enter a name with a space (like "Mary Jane")? Fix it using `getline`.

2. Compare `std::string` to C-style strings: write the same string reversal function both ways — once using `char[]` and pointer arithmetic, once using `std::string` with `.at()` or `[]`. Which is shorter? Which is safer?

3. Try deliberately misusing `cout`: create an `int x = 42` and try to print it with a format string like `printf("%s\n", x)`. Contrast this with `cout << x` — which one does the compiler catch?

## Summary

C++ programs use `g++` with `-std=c++17` (or later). `std::cout` replaces `printf` with type-safe, extensible output. `std::string` replaces C char arrays with a safe, flexible string type. The `auto` keyword lets the compiler deduce variable types, reducing boilerplate. `bool` is a proper boolean type with `true`/`false` literals. These features are available immediately — you don't need to learn classes before benefiting from C++'s improvements over C.
