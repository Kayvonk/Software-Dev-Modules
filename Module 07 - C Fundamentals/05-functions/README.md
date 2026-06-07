# Functions

## What You'll Learn
- How to declare, define, and call functions in C
- Why C is "call by value" and what that means for your code
- How to simulate "pass by reference" using pointers
- Variable scope: local vs. global
- How recursion works and when it can go wrong

## Explanation

A function in C is a named block of code that takes zero or more inputs (parameters), performs some work, and optionally returns a value. Think of a function like a vending machine: you put in a selection (arguments), the machine processes internally (function body), and out comes a product (return value). Crucially, you don't know or care what happens inside the vending machine — you just know what goes in and what comes out. That separation is called *encapsulation*, and it's one of the most valuable properties of well-structured code.

The most important rule in C's calling convention is **call by value**: when you pass a variable to a function, C makes a *copy* of that variable's value. The function works with the copy. Changes to the copy have absolutely no effect on the original. This is different from some other languages where objects are "passed by reference" automatically. In C, if you want a function to modify a caller's variable, you must explicitly pass the *address* of that variable (a pointer), and the function must dereference the pointer to modify the original.

Recursion — a function calling itself — is a powerful technique for problems that naturally decompose into smaller versions of themselves (trees, fractals, mathematical sequences). But in C, every function call consumes stack space. If a recursive function goes too deep without hitting its base case, the stack runs out of memory and the program crashes with a segmentation fault. Unlike higher-level languages, C gives you no safety net: no stack overflow exception, no helpful error message, just a crash.

## Key Concepts

```c
/* Function declaration (prototype) — must come before first call */
int add(int a, int b);     /* return type, name, parameter types */

/* Function definition — provides the body */
int add(int a, int b) {
    return a + b;
}

/* Call by value — the function gets copies */
int x = 5;
int result = add(x, 3);   /* x is still 5 after this */
```

```c
/* void return type — function returns nothing, called for side effects */
void print_line(void) {
    printf("----------\n");
}
```

```c
/* Call by value FAILS to swap */
void bad_swap(int a, int b) {
    int tmp = a; a = b; b = tmp;   /* modifies copies, not originals */
}

/* Pointers let us simulate pass-by-reference */
void real_swap(int *a, int *b) {
    int tmp = *a; *a = *b; *b = tmp;
}
int x = 1, y = 2;
real_swap(&x, &y);   /* pass addresses with & */
/* Now x=2, y=1 */
```

```c
/* Recursion: base case + recursive case */
int factorial(int n) {
    if (n <= 1) return 1;           /* base case */
    return n * factorial(n - 1);   /* recursive case */
}
/* factorial(5) → 5 * 4 * 3 * 2 * 1 = 120 */
```

```c
/* Scope: variables only exist within their declaring block */
int global = 42;          /* visible everywhere in this file */

void demo(void) {
    int local = 10;       /* only visible inside demo() */
    {
        int inner = 5;    /* only visible in this inner block */
    }
    /* inner doesn't exist here */
}
/* local doesn't exist here */
```

## Common Mistakes

**Mistake 1: Expecting call-by-value to modify the original**
This is the most common beginner mistake in C. Passing a variable to a function passes a *copy*. The original is untouched unless you pass a pointer.

```c
void double_it(int n) { n = n * 2; }  /* modifies local copy — useless */

int x = 5;
double_it(x);
printf("%d\n", x);   /* prints 5, NOT 10 */

/* Fix: return the new value, or pass a pointer */
void double_it_fixed(int *n) { *n = *n * 2; }
double_it_fixed(&x);
printf("%d\n", x);   /* prints 10 */
```

**Mistake 2: Missing the base case in recursion**
A recursive function without a proper base case calls itself forever, eventually overflowing the stack and crashing — with no warning from C.

```c
/* DANGEROUS: no base case — infinite recursion → stack overflow */
int bad_factorial(int n) {
    return n * bad_factorial(n - 1);  /* never stops! */
}

/* CORRECT: base case terminates the recursion */
int good_factorial(int n) {
    if (n <= 1) return 1;             /* stops here */
    return n * good_factorial(n - 1);
}
```

**Mistake 3: Using a function before its prototype or definition**
In C, the compiler reads top-to-bottom. If you call a function before it's been declared, the compiler either errors out or (in older C) makes dangerous assumptions about its signature.

```c
int main(void) {
    printf("%d\n", add(2, 3));   /* ERROR: 'add' undeclared */
    return 0;
}
int add(int a, int b) { return a + b; }  /* defined too late */

/* Fix: add a prototype before main */
int add(int a, int b);   /* prototype */
int main(void) { ... }
int add(int a, int b) { return a + b; }
```

## Try It

1. Write `int is_prime(int n)` that returns 1 if `n` is prime, 0 otherwise. Use it in a loop to print all prime numbers from 2 to 50.

2. Write `void array_minmax(int arr[], int len, int *min, int *max)` that finds the minimum and maximum of an integer array. Because you need to return two values, use pointer parameters for both outputs.

3. Write a recursive function `int sum_digits(int n)` that sums the digits of a positive integer. For example, `sum_digits(1234)` should return 10. What is your base case? What happens with negative input?

## Summary

Functions are the building blocks of C programs. C is always call-by-value — functions receive copies of arguments and cannot modify originals unless given pointers. Forward declarations (prototypes) allow functions to be called before their definitions. Recursion is powerful but requires a base case to avoid crashing the stack. Good functions do one thing, have descriptive names, and avoid global state — these habits make C code readable, testable, and maintainable.
