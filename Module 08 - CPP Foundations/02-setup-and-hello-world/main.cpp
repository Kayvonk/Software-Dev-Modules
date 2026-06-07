/*
 * Lesson 02: Setup and Hello, World! (C++)
 * Module 08 — C++ Foundations
 *
 * Your first C++ program. We'll compare it to the C version and understand
 * every new piece of syntax.
 *
 * HOW TO COMPILE AND RUN:
 *   g++ -Wall -Wextra -std=c++17 -o main main.cpp
 *   ./main
 *   (or: make && ./main)
 */

/*
 * #include <iostream>
 *
 * iostream (input/output stream) is C++'s primary I/O header.
 * It provides:
 *   std::cout — output stream (console output)
 *   std::cin  — input stream (keyboard input)
 *   std::cerr — error stream (stderr, unbuffered)
 *   std::endl — end-of-line manipulator (outputs '\n' AND flushes the buffer)
 *
 * Unlike <stdio.h>'s printf(), std::cout is TYPE SAFE.
 * The compiler knows the type of each value you stream out, so there's
 * no format string to get wrong.
 */
#include <iostream>

/*
 * #include <string>
 *
 * Provides std::string — a proper string class that manages its own memory.
 * No fixed buffers, no strncpy, no null-terminator worries.
 * Unlike C's char arrays, std::string can grow/shrink freely.
 */
#include <string>

/*
 * using namespace std;
 *
 * Everything in the C++ Standard Library lives in the 'std' namespace.
 * Without this line, you'd write: std::cout, std::string, std::endl
 * With this line, you can write:  cout, string, endl
 *
 * RECOMMENDATION: In small programs and lessons, 'using namespace std'
 * is convenient. In production code and headers, avoid it — it can cause
 * naming conflicts when two libraries define the same name.
 */
using namespace std;

int main()
{
    /* -------------------------------------------------------------------
     * std::cout — the output stream
     *
     * The << operator "streams" a value into cout.
     * You can chain multiple << calls in one statement.
     * '\n' is preferred over endl because endl flushes the buffer each time,
     * which is slow if you're writing lots of output.
     * ------------------------------------------------------------------- */
    cout << "Hello, World!" << '\n';

    /* -------------------------------------------------------------------
     * std::string — a proper string type
     *
     * Compare to C: char name[50] = "Alice";  // fixed size, manual management
     *          C++: string name = "Alice";     // flexible, automatic
     *
     * std::string supports:
     *   +  for concatenation (not possible with char arrays!)
     *   == for equality comparison (char arrays need strcmp!)
     *   .size() or .length() for length
     *   .at(i) for bounds-checked character access
     *   [i] for unchecked access (like a C array)
     * ------------------------------------------------------------------- */
    string name = "C++ Learner";
    string greeting = "Hello, " + name + "!";   /* concatenation with + */

    cout << greeting << '\n';
    cout << "String length: " << greeting.size() << '\n';

    /* -------------------------------------------------------------------
     * Basic types in C++ — same as C, with a few additions
     * ------------------------------------------------------------------- */
    int    age     = 25;
    double pi      = 3.14159265358979;
    char   initial = 'C';
    bool   is_ready = true;    /* C++ has a proper bool type (true/false) */

    /* Type-safe output — notice no format specifiers! */
    cout << "Age: "   << age     << '\n';
    cout << "Pi: "    << pi      << '\n';
    cout << "Init: "  << initial << '\n';
    cout << "Ready: " << is_ready << '\n';  /* prints 1 (true) or 0 (false) */

    /* Use boolalpha to print "true"/"false" instead of 1/0 */
    cout << boolalpha;
    cout << "Ready: " << is_ready << '\n';  /* now prints "true" */
    cout << noboolalpha;  /* reset to numeric */

    /* -------------------------------------------------------------------
     * auto — type deduction (C++11)
     *
     * Instead of writing the type explicitly, let the compiler infer it.
     * The type is still fixed at compile time — this is not dynamic typing.
     * 'auto' is particularly useful with complex types (iterators, lambdas).
     * ------------------------------------------------------------------- */
    auto x       = 42;          /* deduced as int         */
    auto y       = 3.14;        /* deduced as double      */
    auto message = string("hi"); /* deduced as std::string */

    cout << "\nauto variables: " << x << ", " << y << ", " << message << '\n';

    /* -------------------------------------------------------------------
     * Memory addresses — comparing C and C++
     *
     * In C:   printf("%p\n", (void*)&x);
     * In C++: cout << &x   (for non-char pointers, prints the address)
     *
     * Note: for char*, cout prints the STRING, not the address.
     * To print a char* address, cast to void*.
     * ------------------------------------------------------------------- */
    cout << "\nMemory addresses:\n";
    cout << "address of age:  " << static_cast<void*>(&age)  << '\n';
    cout << "address of pi:   " << static_cast<void*>(&pi)   << '\n';

    /* -------------------------------------------------------------------
     * std::cin — reading input
     *
     * cin >> variable  reads from the keyboard.
     * It skips whitespace and reads until whitespace.
     * For a full line, use: getline(cin, str)
     * ------------------------------------------------------------------- */
    /* (Commented out so the program doesn't wait for input when run in demos)
    cout << "\nEnter your name: ";
    string user_name;
    getline(cin, user_name);  // reads the entire line including spaces
    cout << "Hello, " << user_name << "!\n";
    */

    /* -------------------------------------------------------------------
     * Outputting to stderr — use cerr for error messages
     * cerr is unbuffered (output appears immediately, good for errors)
     * cout is buffered (may delay output for performance)
     * ------------------------------------------------------------------- */
    cerr << "This is an error message (to stderr)\n";

    return 0;
}

/*
 * Exercise:
 * 1. Declare a std::string for each of your favorite books.
 *    Concatenate them with " | " between them and print the result.
 *    How long is the combined string? (Use .size())
 *
 * 2. Use auto for several variable declarations. Then hover over them in
 *    your editor (VS Code with the C++ extension) to confirm what type
 *    was deduced. Try: auto val = 5 / 2 — is the result int or double?
 *
 * 3. Read the user's first and last name separately using cin >>,
 *    then print "Hello, FirstName LastName!" using string concatenation.
 *    Now try with getline() instead. What's the difference in behavior?
 *
 * 4. Compare boolalpha output and numeric output:
 *    Print (1 == 1) and (1 == 2) both ways.
 *    Which is more readable? Which is more useful in code?
 */
