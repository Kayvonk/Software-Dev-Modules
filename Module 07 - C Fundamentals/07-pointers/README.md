# Pointers

## What You'll Learn
- What a pointer is and how it relates to memory addresses
- The `&` (address-of) and `*` (dereference) operators
- How to use pointers to modify variables from inside functions
- Pointer arithmetic and the relationship between pointers and arrays
- Null pointers and why they matter for safety
- Pointer-to-pointer (`**`)

## Explanation

A pointer is a variable that stores a memory address. To understand pointers, think of computer memory as a giant hotel with millions of numbered rooms. Each room holds one byte of data. Every variable you declare lives in one or more consecutive rooms, and each room has a unique room number — its *address*. A pointer is like a post-it note with a room number written on it. The note doesn't contain the data itself; it just tells you where to find it.

The `&` operator (address-of) reads the room number of a variable: `&x` gives you the address where `x` lives. The `*` operator (dereference) is the act of going to that room and looking at (or changing) what's inside: `*p` follows the post-it note to whatever room it points to and reads the value there. This indirection is what makes pointers so powerful — one pointer can let many parts of your program access and modify the same piece of data without copying it.

The danger of pointers comes from the same freedom that makes them powerful. If you dereference a NULL pointer (a pointer with address 0), your program crashes. If you dereference an uninitialized pointer (a "wild pointer" containing garbage), you read or write random memory, silently corrupting your program. If you dereference a "dangling pointer" (one pointing to memory that's already been freed or gone out of scope), the behavior is undefined. C gives you no safety net — the responsibility to use pointers correctly falls entirely on you.

## Key Concepts

```c
int x = 42;
int *p = &x;    /* p stores the address of x */

printf("%d\n",  x);     /* 42        — value of x                 */
printf("%p\n",  &x);    /* 0x7fff… — address of x                */
printf("%p\n",  p);     /* 0x7fff… — same address (stored in p)  */
printf("%d\n",  *p);    /* 42        — dereference: value at p    */

*p = 100;               /* write through the pointer */
printf("%d\n", x);      /* 100 — x was modified!     */
```

```c
/* NULL pointer — "points to nothing" — always check before dereferencing */
int *ptr = NULL;
if (ptr != NULL) {
    printf("%d\n", *ptr);   /* safe */
}
/* *ptr without the check → segmentation fault (crash) */
```

```c
/* Pointer arithmetic — advances by sizeof(*pointer) bytes */
int arr[] = {10, 20, 30, 40, 50};
int *p = arr;    /* points to arr[0] */

p++;             /* now points to arr[1] (advanced 4 bytes) */
printf("%d\n", *p);   /* 20 */

/* These four expressions are identical */
arr[2] == *(arr + 2) == p[1] == *(p + 1)  /* all give 30 */
```

```c
/* Pointer to pointer — used for modifying pointers from functions */
int x = 5;
int *p  = &x;
int **pp = &p;

**pp = 99;              /* modify x through two dereferences */
printf("%d\n", x);      /* 99 */
```

## Common Mistakes

**Mistake 1: Dereferencing a NULL or uninitialized pointer**
Always initialize pointers. An uninitialized pointer contains garbage — reading it causes undefined behavior, writing through it corrupts random memory.

```c
int *p;        /* uninitialized — contains garbage address */
*p = 42;      /* UNDEFINED BEHAVIOR: writing to random memory */

int *p = NULL; /* safe: explicitly set to NULL */
if (p != NULL) { *p = 42; }  /* check before use */
```

**Mistake 2: Confusing `*` in a declaration vs. an expression**
The `*` in `int *p;` is *declaration syntax* — it means "p is a pointer to int." The `*` in `*p = 5;` is the *dereference operator* — it means "go to the address stored in p." These look identical but mean different things.

```c
int *p = &x;  /* DECLARATION: p is a pointer-to-int, initialized to &x */
*p = 42;      /* EXPRESSION:  dereference p, write 42 at that address  */
```

**Mistake 3: Returning a pointer to a local variable**
Local variables live on the stack. When a function returns, its stack frame is destroyed. A pointer to a local variable becomes a *dangling pointer* — pointing to memory that no longer belongs to you.

```c
int *bad(void) {
    int local = 42;
    return &local;    /* DANGER: local is destroyed when function returns */
}

int *p = bad();
printf("%d\n", *p);  /* UNDEFINED BEHAVIOR: dangling pointer */
```

## Try It

1. Write `void swap(int *a, int *b)` that swaps two integers by modifying them through pointers. Verify it works by printing before and after.

2. Write a function `int *array_find(int *arr, int len, int target)` that returns a pointer to the first occurrence of `target` in the array, or `NULL` if not found. In `main`, check the returned pointer for `NULL` before using it.

3. Use a `char *` pointer (not array indexing) to count the number of spaces in a string. Only use `*p`, `p++`, and `*p != '\0'` — no brackets.

## Summary

A pointer is a variable that stores a memory address. `&x` gives the address of `x`. `*p` dereferences a pointer to access the value at its address. Pointers enable functions to modify their callers' variables, traverse arrays efficiently, and manage dynamic memory. The three cardinal sins of pointer usage are: dereferencing NULL (crash), dereferencing an uninitialized pointer (memory corruption), and using a dangling pointer after the pointed-to memory is freed or out of scope. Master these rules and pointers become a superpower.
