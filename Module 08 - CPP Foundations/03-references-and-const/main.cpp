/*
 * Lesson 03: References and const
 * Module 08 — C++ Foundations
 *
 * C++ introduces REFERENCES — an alternative to pointers for passing
 * data to functions without copying it.
 *
 * MENTAL MODEL: A reference is an ALIAS — a second name for the same thing.
 * If your name is "Alexander" and people call you "Alex", both names refer
 * to the same person. Changing Alex changes Alexander. There's only one
 * person, just two names.
 *
 * REFERENCES vs. POINTERS:
 *   Reference:
 *     - Must be initialized when declared (cannot be null)
 *     - Cannot be reseated (always refers to the same object)
 *     - Syntax looks like a regular variable (no * needed to use it)
 *     - Safer — can't accidentally be null or point to garbage
 *
 *   Pointer:
 *     - Can be null (points to nothing)
 *     - Can be reassigned to point elsewhere
 *     - Must be dereferenced with * to use
 *     - More flexible but more dangerous
 *
 * const means "this value shall not change." It's a promise to the compiler
 * (and to human readers) that you won't modify something.
 */

#include <iostream>
#include <string>
using namespace std;

/* =========================================================================
 * Function demonstrations
 * ========================================================================= */

/* Pass by value — function gets a COPY, original untouched */
void double_value_val(int n)
{
    n *= 2;
    cout << "Inside (val): n = " << n << '\n';
}

/* Pass by pointer — C style, works but ugly */
void double_value_ptr(int *n)
{
    *n *= 2;
    cout << "Inside (ptr): *n = " << *n << '\n';
}

/* Pass by reference — C++ style, clean and safe */
void double_value_ref(int &n)
{
    /* No * needed — n IS the original variable */
    n *= 2;
    cout << "Inside (ref): n = " << n << '\n';
}

/* Pass by CONST reference — read-only access, no copy overhead */
void print_string(const string &s)
{
    /* s is a reference to avoid copying the string, but const means
     * we cannot modify s. Trying to do s = "other" would be a compile error.
     * This is the PREFERRED way to pass large objects to functions. */
    cout << "String: " << s << " (length: " << s.size() << ")\n";
}

/* Return by reference — function returns an alias to an existing variable */
/* WARNING: NEVER return a reference to a local variable! */
int &get_element(int arr[], int index)
{
    return arr[index];   /* returns alias to an array element */
}

int main()
{
    /* ===================================================================
     * BASIC REFERENCE USAGE
     * =================================================================== */
    cout << "=== References ===\n";

    int x = 10;
    int &ref = x;   /* ref is an alias for x — declared with & AFTER the type */

    cout << "x   = " << x   << '\n';
    cout << "ref = " << ref << '\n';    /* same value */

    ref = 42;   /* modifying ref modifies x! */
    cout << "After ref = 42:\n";
    cout << "x   = " << x   << '\n';   /* 42 */
    cout << "ref = " << ref << '\n';   /* 42 */

    /* Both x and ref have the SAME address */
    cout << "address of x:   " << &x   << '\n';
    cout << "address of ref: " << &ref << '\n';   /* identical */

    /* ===================================================================
     * PASS BY VALUE vs. POINTER vs. REFERENCE
     * =================================================================== */
    cout << "\n=== Pass by value vs pointer vs reference ===\n";

    int val = 5;

    cout << "Before: val = " << val << '\n';

    double_value_val(val);
    cout << "After by-value: val = " << val << '\n';   /* unchanged: 5 */

    double_value_ptr(&val);   /* must pass address with & */
    cout << "After by-ptr:   val = " << val << '\n';   /* changed: 10 */

    val = 5;   /* reset */
    double_value_ref(val);    /* no & at call site — just the variable */
    cout << "After by-ref:   val = " << val << '\n';   /* changed: 10 */

    /* ===================================================================
     * CONST VARIABLES
     * =================================================================== */
    cout << "\n=== const variables ===\n";

    const int MAX_SIZE = 100;
    const double PI = 3.14159265358979;

    cout << "MAX_SIZE = " << MAX_SIZE << '\n';
    cout << "PI       = " << PI       << '\n';

    /* MAX_SIZE = 200; // COMPILE ERROR: cannot assign to const variable */

    /* ===================================================================
     * CONST WITH REFERENCES
     *
     * const string& — "I'm borrowing this, I won't touch it"
     * This is the #1 most common pattern in C++ for function parameters:
     *   - std::string by value if you need a copy to modify
     *   - const std::string& if you just need to read it
     * =================================================================== */
    cout << "\n=== const references ===\n";

    string long_text = "This is a potentially long string that we don't want to copy";
    print_string(long_text);   /* no copy — alias with read-only access */

    /* A const reference can also bind to a TEMPORARY (r-value) */
    /* This is special — a regular non-const reference cannot: */
    const string &temp_ref = string("temporary");   /* valid — lifetime extended */
    cout << "Temp ref: " << temp_ref << '\n';
    /* string &bad_ref = string("temp"); // COMPILE ERROR for non-const */

    /* ===================================================================
     * CONST WITH POINTERS — four combinations
     *
     * The rule: const applies to whatever is to its LEFT.
     * If const is leftmost, apply it to the type.
     * =================================================================== */
    cout << "\n=== const with pointers ===\n";

    int a = 1, b = 2;

    /* 1. Pointer to const int — can't modify the value through the pointer */
    const int *p1 = &a;
    /* *p1 = 5; // COMPILE ERROR: *p1 is const */
    p1 = &b;   /* OK: can change what p1 points to */
    cout << "p1 (ptr to const): *p1 = " << *p1 << '\n';

    /* 2. Const pointer to int — can't change where the pointer points */
    int * const p2 = &a;
    *p2 = 5;   /* OK: can modify the value */
    /* p2 = &b; // COMPILE ERROR: p2 itself is const */
    cout << "p2 (const ptr): *p2 = " << *p2 << '\n';

    /* 3. Const pointer to const int — neither pointer nor value can change */
    const int * const p3 = &b;
    /* *p3 = 5; // COMPILE ERROR */
    /* p3 = &a; // COMPILE ERROR */
    cout << "p3 (const ptr to const): *p3 = " << *p3 << '\n';

    /* ===================================================================
     * RETURNING BY REFERENCE — allows assignment to function call
     * =================================================================== */
    cout << "\n=== Return by reference ===\n";

    int arr[] = {10, 20, 30, 40, 50};

    cout << "arr[2] before: " << arr[2] << '\n';
    get_element(arr, 2) = 999;   /* assigning TO a function call! */
    cout << "arr[2] after:  " << arr[2] << '\n';   /* 999 */

    /* This is how std::vector's operator[] works — it returns int& */
    /* allowing: vec[3] = 42; */

    /* ===================================================================
     * RANGE-BASED FOR WITH REFERENCES (C++11)
     * =================================================================== */
    cout << "\n=== Range-based for with references ===\n";

    int numbers[] = {1, 2, 3, 4, 5};

    /* by value — copy each element, can't modify original */
    for (int n : numbers) {
        cout << n << ' ';
    }
    cout << '\n';

    /* by reference — alias each element, CAN modify */
    for (int &n : numbers) {
        n *= 10;   /* modifies the array */
    }
    for (int n : numbers) {
        cout << n << ' ';   /* 10 20 30 40 50 */
    }
    cout << '\n';

    /* by const reference — efficient read-only access */
    for (const int &n : numbers) {
        cout << n << ' ';   /* can read but not modify */
    }
    cout << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Write a function swap_refs(int &a, int &b) using references.
 *    Compare it to the pointer version swap_ptrs(int *a, int *b).
 *    Which call site is cleaner?
 *
 * 2. Write a function void to_uppercase(string &s) that modifies
 *    a string in place, converting all lowercase letters to uppercase.
 *    (Hint: use <cctype>'s toupper() function.)
 *    Why does this need a non-const reference?
 *
 * 3. Write a function int count_vowels(const string &s) that counts
 *    vowels in a string without modifying it.
 *    Why is const string& better than string here?
 *    Better than string* here?
 *
 * 4. What is a "dangling reference"? Write an example (as a comment —
 *    don't run it) and explain why it's undefined behavior.
 */
