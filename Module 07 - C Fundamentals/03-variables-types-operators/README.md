# Variables, Types, and Operators

## What You'll Learn
- C's fundamental data types and their sizes in memory
- Why integer overflow happens and why C doesn't protect you from it
- Arithmetic, comparison, logical, and bitwise operators
- The difference between integer and floating-point division
- How to use `sizeof` to inspect type sizes at runtime

## Explanation

In C, every variable has a type, and that type is fixed the moment you declare the variable. There is no dynamic typing, no type inference (in classic C), and no runtime type checking. When you write `int x = 5;`, the compiler reserves exactly 4 bytes of memory, gives that region the name `x`, and interprets whatever bits are stored there as a two's complement signed integer. The type is a promise to the compiler about how those bytes should be read.

Think of memory as a long row of numbered post-office boxes, each holding exactly one byte. An `int` rents four consecutive boxes. A `double` rents eight. A `char` rents one. When you declare a variable, C claims those boxes and labels them with your variable's name. The type tells C: "when someone looks inside these boxes, read the bits as *this kind of number*." If you lie to the compiler about the type — say you store a `float`'s bits but read them as an `int` — you'll get nonsense, because the bit patterns mean completely different things to different types.

Operators in C work at a low level. The most dangerous pitfall for beginners is integer division: `17 / 5` in C equals `3`, not `3.4`, because both operands are integers and the result must also be an integer. C doesn't round — it truncates toward zero. Similarly, integer overflow is silent: if you add 1 to `INT_MAX`, the result wraps around to `INT_MIN`. C assumes you know your type limits. Understanding this is essential for writing correct, safe C code.

## Key Concepts

```c
/* Integer types — typical sizes on a 64-bit system */
char      c  = 'A';       /* 1 byte  */
short     s  = 1000;      /* 2 bytes */
int       i  = 100000;    /* 4 bytes */
long      l  = 1000000L;  /* 8 bytes (64-bit Linux/macOS) */
long long ll = 9000000000LL; /* 8 bytes guaranteed */

/* unsigned: same size, but no negative values — twice positive range */
unsigned int ui = 4000000000U;

/* Floating-point types */
float  f = 3.14f;       /* 4 bytes, ~7 significant digits  */
double d = 3.14159265;  /* 8 bytes, ~15 significant digits */
```

```c
/* Checking sizes and limits */
#include <stdio.h>
#include <limits.h>   /* INT_MAX, INT_MIN, etc. */

printf("int is %zu bytes\n", sizeof(int));
printf("INT_MAX = %d\n", INT_MAX);   /* 2,147,483,647 */
printf("INT_MIN = %d\n", INT_MIN);   /* -2,147,483,648 */
```

```c
/* Integer division vs. floating-point division */
int a = 17, b = 5;
printf("%d\n",   a / b);           /* 3   — truncated! */
printf("%.4f\n", (double)a / b);   /* 3.4000 — cast forces float division */
```

```c
/* Bitwise operators — common in systems programming */
unsigned int READ    = 1 << 0;  /* 0001 */
unsigned int WRITE   = 1 << 1;  /* 0010 */

unsigned int flags = 0;
flags |= READ;           /* set a bit   */
flags &= ~WRITE;         /* clear a bit */
int has_read = flags & READ;  /* test a bit: non-zero = true */
```

## Common Mistakes

**Mistake 1: Integer overflow with no warning**
C does not stop you from overflowing an integer. The value wraps around silently, which can produce completely wrong results in calculations, especially in embedded systems or security-critical code.

```c
int x = INT_MAX;   /* 2,147,483,647 */
x = x + 1;        /* SILENT OVERFLOW: x is now -2,147,483,648 */
printf("%d\n", x); /* prints -2147483648 — no error, no warning! */
```

**Mistake 2: Expecting decimal results from integer division**
This trips up almost every beginner from Python (where `/` always gives a float).

```c
int result = 7 / 2;   /* result = 3, NOT 3.5 */
/* Fix: cast at least one operand to double */
double result2 = (double)7 / 2;   /* result2 = 3.5 */
```

**Mistake 3: Confusing `=` (assignment) with `==` (comparison)**
Writing `if (x = 5)` sets `x` to 5 and then evaluates to true (since 5 is non-zero). This is a legal C expression but almost certainly a bug. Enable `-Wall` to get a warning.

```c
int x = 10;
if (x = 5) { ... }   /* BUG: assigns 5 to x, always true */
if (x == 5) { ... }  /* CORRECT: tests if x equals 5 */
```

## Try It

1. Declare both a `float` and a `double` storing the value `0.1`. Print each with `%.20f`. Why are neither exactly 0.1? What does this tell you about how floating-point works in binary?

2. Use `sizeof` to print the size of every fundamental type on your system. Are any surprising? Does `long` match your expectation?

3. Use bitwise operators to implement a simple permission system with three flags (READ=1, WRITE=2, EXECUTE=4). Write code to: set READ and EXECUTE, check if WRITE is set, and clear EXECUTE. Print the state of each flag after each operation.

## Summary

C's type system is explicit and unforgiving — every variable has a fixed type that determines its size, range, and legal operations. Integer overflow wraps silently, integer division truncates toward zero, and there are no automatic type conversions that would lose precision (you must cast explicitly). Bitwise operators give you fine-grained control over individual bits, which is essential for flags, hardware registers, and network protocols. Understanding types at the bit level is what separates a C programmer from someone who just knows syntax.
