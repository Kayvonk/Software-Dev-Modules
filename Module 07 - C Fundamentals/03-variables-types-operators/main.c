/*
 * Lesson 03: Variables, Types, and Operators
 * Module 07 — C Fundamentals
 *
 * C is a statically, explicitly typed language. Every variable has a type
 * that is fixed at compile time. The type tells the compiler:
 *   1. How many bytes to allocate
 *   2. How to interpret the bits stored at those bytes
 *   3. What operations are legal on that variable
 */

#include <stdio.h>
#include <limits.h>   /* INT_MAX, INT_MIN, CHAR_MAX, etc. */
#include <float.h>    /* FLT_MAX, DBL_MAX, etc. */

int main(void)
{
    /* ===================================================================
     * FUNDAMENTAL TYPES
     * The sizes shown are typical on a 64-bit system. Use sizeof() to
     * check the actual size on YOUR system — C only guarantees minimums.
     * =================================================================== */

    /* --- Integer types --- */
    char   c  = 'A';       /* 1 byte: a single character (or very small int) */
    short  s  = 1000;      /* 2 bytes: small integer (-32768 to 32767)        */
    int    i  = 100000;    /* 4 bytes: standard integer                       */
    long   l  = 1000000L;  /* 4 or 8 bytes depending on platform              */
    long long ll = 9000000000LL; /* 8 bytes: guaranteed 64-bit integer        */

    /* unsigned variants — only positive values, but twice the positive range */
    unsigned int ui = 4000000000U;   /* 0 to 4,294,967,295 on 32-bit int    */

    /* --- Floating-point types --- */
    float  f  = 3.14f;     /* 4 bytes: ~7 significant decimal digits         */
    double d  = 3.14159265358979; /* 8 bytes: ~15-16 significant digits      */

    printf("=== Sizes of fundamental types ===\n");
    printf("char:      %zu byte(s)\n", sizeof(char));
    printf("short:     %zu byte(s)\n", sizeof(short));
    printf("int:       %zu byte(s)\n", sizeof(int));
    printf("long:      %zu byte(s)\n", sizeof(long));
    printf("long long: %zu byte(s)\n", sizeof(long long));
    printf("float:     %zu byte(s)\n", sizeof(float));
    printf("double:    %zu byte(s)\n", sizeof(double));

    printf("\n=== Value ranges (from <limits.h> and <float.h>) ===\n");
    printf("INT_MIN  = %d\n", INT_MIN);
    printf("INT_MAX  = %d\n", INT_MAX);
    printf("UINT_MAX = %u\n", UINT_MAX);

    /* ===================================================================
     * WHY TYPES MATTER: Integer Overflow
     *
     * If you store a value larger than the type can hold, it WRAPS AROUND.
     * This is a common source of bugs (and security vulnerabilities).
     * The compiler won't warn you — you must know your type limits.
     * =================================================================== */
    printf("\n=== Integer overflow demonstration ===\n");
    int max_int = INT_MAX;
    printf("INT_MAX          = %d\n", max_int);
    printf("INT_MAX + 1      = %d  (OVERFLOW! wraps to negative)\n", max_int + 1);

    unsigned char byte_val = 255;   /* max value for unsigned char */
    printf("255 as uchar     = %u\n", byte_val);
    printf("255 + 1 as uchar = %u  (wraps to 0)\n", (unsigned char)(byte_val + 1));

    /* ===================================================================
     * ARITHMETIC OPERATORS
     * =================================================================== */
    printf("\n=== Arithmetic operators ===\n");
    int a = 17, b = 5;

    printf("%d + %d  = %d\n",  a, b, a + b);   /* addition       */
    printf("%d - %d  = %d\n",  a, b, a - b);   /* subtraction    */
    printf("%d * %d  = %d\n",  a, b, a * b);   /* multiplication */
    printf("%d / %d  = %d\n",  a, b, a / b);   /* INTEGER division: 17/5 = 3, not 3.4! */
    printf("%d %% %d = %d\n",  a, b, a % b);   /* modulo (remainder): 17 % 5 = 2 */

    /* WHY does integer division truncate?
     * Because both operands are ints, the result is an int.
     * There's no room to store the fractional part.
     * To get a decimal result, cast at least one operand to double: */
    printf("17 / 5 (int)    = %d\n",   17 / 5);
    printf("17.0 / 5 (dbl)  = %.4f\n", 17.0 / 5);
    printf("(double)17 / 5  = %.4f\n", (double)17 / 5);

    /* ===================================================================
     * COMPARISON AND LOGICAL OPERATORS
     * In C, there is no boolean type by default (before C99 stdbool.h).
     * Comparisons produce int: 0 = false, any non-zero = true.
     * =================================================================== */
    printf("\n=== Comparison operators ===\n");
    printf("5 == 5: %d\n", 5 == 5);   /* 1 (true)  */
    printf("5 != 5: %d\n", 5 != 5);   /* 0 (false) */
    printf("5 >  3: %d\n", 5 >  3);   /* 1 */
    printf("5 <  3: %d\n", 5 <  3);   /* 0 */
    printf("5 >= 5: %d\n", 5 >= 5);   /* 1 */

    printf("\n=== Logical operators ===\n");
    printf("1 && 0: %d\n", 1 && 0);   /* AND: 0 (false && false) */
    printf("1 || 0: %d\n", 1 || 0);   /* OR:  1 */
    printf("!1:     %d\n", !1);        /* NOT: 0 */

    /* ===================================================================
     * INCREMENT / DECREMENT AND COMPOUND ASSIGNMENT
     * =================================================================== */
    printf("\n=== Increment and compound assignment ===\n");
    int x = 10;
    printf("x = %d\n", x);

    x++;           /* post-increment: x becomes 11 */
    printf("After x++: x = %d\n", x);

    ++x;           /* pre-increment: x becomes 12 */
    printf("After ++x: x = %d\n", x);

    /* The difference between x++ and ++x matters WHEN USED IN EXPRESSIONS */
    int pre  = ++x;   /* increment FIRST, then use: pre  = 13, x = 13 */
    int post = x++;   /* use FIRST, then increment: post = 13, x = 14 */
    printf("pre  = %d, x = %d (after ++x)\n", pre,  x);
    printf("post = %d, x = %d (after x++)\n", post, x);

    x += 5;   /* equivalent to x = x + 5 */
    x -= 3;   /* equivalent to x = x - 3 */
    x *= 2;   /* equivalent to x = x * 2 */
    x /= 4;   /* equivalent to x = x / 4 */
    printf("After compound assignments: x = %d\n", x);

    /* ===================================================================
     * BITWISE OPERATORS
     * These operate directly on the binary representation of a number.
     * They're used heavily in systems programming, flags, and bit fields.
     * =================================================================== */
    printf("\n=== Bitwise operators ===\n");
    unsigned int flags = 0b0000;    /* binary literal (C23) or use 0 */
    unsigned int READ    = 1 << 0;  /* bit 0: 0001 */
    unsigned int WRITE   = 1 << 1;  /* bit 1: 0010 */
    unsigned int EXECUTE = 1 << 2;  /* bit 2: 0100 */

    flags |= READ;    /* set the READ bit:    flags = 0001 */
    flags |= WRITE;   /* set the WRITE bit:   flags = 0011 */

    printf("Has READ?    %s\n", (flags & READ)    ? "yes" : "no");
    printf("Has WRITE?   %s\n", (flags & WRITE)   ? "yes" : "no");
    printf("Has EXECUTE? %s\n", (flags & EXECUTE) ? "yes" : "no");

    flags &= ~WRITE;  /* clear the WRITE bit: flags = 0001 */
    printf("After clearing WRITE:\n");
    printf("Has WRITE?   %s\n", (flags & WRITE) ? "yes" : "no");

    /* Suppress "set but not used" warnings for variables declared above */
    (void)c; (void)s; (void)i; (void)l; (void)ll;
    (void)ui; (void)f; (void)d;

    return 0;
}

/*
 * Exercise:
 * 1. Declare a variable of type 'float' and a variable of type 'double',
 *    both storing the value 0.1. Print them with 20 decimal places (%.20f).
 *    What do you notice? Why does this happen? (Hint: floating-point
 *    representation in binary is not always exact.)
 *
 * 2. Write expressions using only bitwise operators that:
 *    a) Test if a number is odd (bit 0 is set)
 *    b) Multiply a number by 4 (left-shift by 2)
 *    c) Get the lower 4 bits of a number (mask with 0x0F)
 *
 * 3. What happens when you divide an int by 0? Compile and run it.
 *    Then try dividing a double by 0. Are the results the same?
 *    (Hint: integer division by zero is undefined behavior; floating-point
 *    division by zero is defined by IEEE 754.)
 */
