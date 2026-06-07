/*
 * Lesson 05: Functions
 * Module 07 — C Fundamentals
 *
 * Functions are the fundamental unit of code organization in C.
 * They let you name a block of logic, give it inputs, and get an output.
 *
 * MENTAL MODEL: A function is like a specialized machine on a factory floor.
 * You feed raw materials in (arguments), it does work inside (body),
 * and produces a finished part (return value). The machine doesn't care
 * what happens outside — and the outside doesn't see inside the machine.
 *
 * KEY CONCEPTS:
 *   - Declaration vs. Definition
 *   - Parameters and return values
 *   - Call by value (C ALWAYS passes by value)
 *   - Scope — local variables vs. global variables
 *   - Recursion
 */

#include <stdio.h>

/* =========================================================================
 * FUNCTION DECLARATIONS (also called "prototypes")
 *
 * In C, a function must be declared BEFORE it is called.
 * If the definition comes after main(), we need a forward declaration here.
 * The compiler reads top-to-bottom — it needs to know the function's
 * signature before it encounters a call to it.
 *
 * A declaration tells the compiler: "this function exists, here's its
 * return type and parameter types." The definition provides the body.
 * ========================================================================= */
int add(int a, int b);
double average(double x, double y);
void print_separator(void);
int factorial(int n);
void swap_attempt(int a, int b);
void swap_real(int *a, int *b);

/* =========================================================================
 * GLOBAL VARIABLES
 *
 * A variable declared outside any function is "global" — it lives for the
 * entire lifetime of the program and is accessible from any function.
 *
 * WHY global variables are dangerous:
 * - Any function can modify them — creates hidden coupling between functions
 * - Hard to reason about: you must track state across the whole program
 * - Not thread-safe
 *
 * Rule of thumb: prefer passing data as function arguments over globals.
 * ========================================================================= */
int global_call_count = 0;   /* tracks how many times add() is called */

/* =========================================================================
 * FUNCTION DEFINITIONS
 * ========================================================================= */

/*
 * add() — simplest possible function
 * Takes two ints, returns their sum.
 * a and b are LOCAL COPIES. Modifying them here doesn't affect the caller.
 */
int add(int a, int b)
{
    global_call_count++;     /* side effect: increment the global counter */
    return a + b;            /* the value of 'a + b' is returned to caller */
}

/*
 * average() — demonstrates double return type and double parameters
 */
double average(double x, double y)
{
    return (x + y) / 2.0;   /* 2.0 forces floating-point division */
}

/*
 * print_separator() — void return type means "returns nothing"
 * Called for its SIDE EFFECT (printing), not its return value.
 */
void print_separator(void)
{
    printf("------------------------------------\n");
}

/*
 * factorial() — recursive function
 *
 * Recursion: a function that calls itself.
 * Every recursive function needs:
 *   1. A BASE CASE — a condition where it stops calling itself
 *   2. A RECURSIVE CASE — where it calls itself with a simpler input
 *
 * Without a base case, the function recurses forever and causes a
 * STACK OVERFLOW (the call stack fills up and crashes).
 *
 * factorial(5) = 5 * factorial(4)
 *              = 5 * 4 * factorial(3)
 *              = 5 * 4 * 3 * factorial(2)
 *              = 5 * 4 * 3 * 2 * factorial(1)
 *              = 5 * 4 * 3 * 2 * 1
 *              = 120
 */
int factorial(int n)
{
    if (n <= 1) {
        return 1;           /* BASE CASE: factorial(0) = factorial(1) = 1 */
    }
    return n * factorial(n - 1);  /* RECURSIVE CASE */
}

/*
 * swap_attempt() — demonstrates that C is CALL BY VALUE
 *
 * This function tries to swap two integers, but it FAILS.
 * WHY? Because C passes copies of the arguments.
 * 'a' and 'b' inside this function are LOCAL COPIES.
 * Swapping them has NO effect on the caller's variables.
 */
void swap_attempt(int a, int b)
{
    int temp = a;
    a = b;
    b = temp;
    printf("Inside swap_attempt: a=%d, b=%d\n", a, b);  /* swapped here... */
}

/*
 * swap_real() — the CORRECT way to swap: use pointers
 *
 * Instead of passing the VALUES of the integers, we pass the ADDRESSES
 * of the caller's variables. Now we can modify the originals directly.
 * This is the only way in C to have a function modify caller variables.
 * (This is what "passing by reference" means — we simulate it with pointers.)
 */
void swap_real(int *a, int *b)
{
    /* *a means "the value at the address stored in a" */
    int temp = *a;
    *a = *b;
    *b = temp;
    printf("Inside swap_real: *a=%d, *b=%d\n", *a, *b);
}

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main(void)
{
    /* --- Calling functions --- */
    print_separator();
    printf("add(3, 4) = %d\n", add(3, 4));
    printf("add(10, 20) = %d\n", add(10, 20));
    printf("add() was called %d times\n", global_call_count);

    print_separator();
    printf("average(5.0, 9.0) = %.2f\n", average(5.0, 9.0));

    /* --- Demonstrating call by value --- */
    print_separator();
    int x = 10, y = 20;
    printf("Before swap_attempt: x=%d, y=%d\n", x, y);
    swap_attempt(x, y);
    printf("After swap_attempt:  x=%d, y=%d\n", x, y);  /* x and y unchanged! */

    printf("\n");
    printf("Before swap_real: x=%d, y=%d\n", x, y);
    swap_real(&x, &y);   /* pass ADDRESSES with the & operator */
    printf("After swap_real:  x=%d, y=%d\n", x, y);   /* now they're swapped */

    /* --- Scope demonstration --- */
    print_separator();
    /* 'i' declared here is LOCAL to this block */
    {
        int i = 100;
        printf("i inside inner block = %d\n", i);
    }
    /* 'i' no longer exists here — trying to use it would be a compile error */

    /* --- Recursion --- */
    print_separator();
    for (int n = 0; n <= 7; n++) {
        printf("factorial(%d) = %d\n", n, factorial(n));
    }

    /* --- Stack frame visualization ---
     * Every function call creates a "stack frame" — a region of stack
     * memory containing:
     *   - The function's local variables
     *   - The return address (where to jump back when the function returns)
     *   - The function's parameters (copies of the arguments)
     *
     * When factorial(5) calls factorial(4) calls factorial(3)...
     * each call adds a frame to the stack. When the base case returns,
     * frames are popped off one by one.
     *
     * The stack has limited size (typically 1-8 MB). Very deep recursion
     * causes a STACK OVERFLOW crash — not an exception like in Python,
     * just a segmentation fault and crash.
     */
    printf("\nAddress of local variable in main:        %p\n", (void *)&x);

    return 0;
}

/*
 * Exercise:
 * 1. Write a function is_prime(int n) that returns 1 if n is prime,
 *    0 otherwise. Test it by printing all primes from 2 to 50.
 *
 * 2. Write a recursive function power(int base, int exp) that computes
 *    base^exp without using the math library. What is your base case?
 *
 * 3. Write a function min_of_three(int a, int b, int c) that returns the
 *    smallest of three integers. Now write max_of_three. Can you implement
 *    one in terms of the other?
 *
 * 4. What happens if you call factorial(-1)? What's the maximum value of
 *    n for which factorial(n) fits in an int? Fix factorial() to handle
 *    negative input gracefully (return -1 as an error signal).
 */
