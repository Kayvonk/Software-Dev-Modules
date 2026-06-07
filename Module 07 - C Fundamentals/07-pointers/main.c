/*
 * Lesson 07: Pointers
 * Module 07 — C Fundamentals
 *
 * Pointers are the most important — and most feared — concept in C.
 * Once you truly understand them, you understand how memory actually works.
 *
 * MENTAL MODEL: Think of memory as a giant hotel.
 *   - Each room has a unique room number (memory address).
 *   - Each room holds some data (the value stored there).
 *   - A pointer is a POST-IT NOTE that has a room number written on it.
 *
 * A pointer variable stores an address — it "points to" another location.
 * When you follow the pointer (dereference it), you go to that room and
 * look at or modify what's inside.
 *
 * KEY OPERATIONS:
 *   &variable  — "address of": gives you the room number of a variable
 *   *pointer   — "dereference": go to the room and look/touch what's there
 */

#include <stdio.h>
#include <stdlib.h>   /* for NULL definition */

/* -------------------------------------------------------------------------
 * Forward declarations
 * ---------------------------------------------------------------------- */
void demonstrate_pointer_arithmetic(void);
void demonstrate_pointers_and_arrays(void);
void demonstrate_pointer_to_pointer(void);
void increment(int *n);

int main(void)
{
    /* ===================================================================
     * BASIC POINTER CONCEPTS
     * =================================================================== */
    printf("=== Basic pointer concepts ===\n\n");

    int x = 42;          /* x is an int stored at some address */
    int *p = &x;         /* p is a pointer to int; it stores x's address */

    /* Visualize what we have:
     *
     *   x:  [  42  ]   at address, say, 0x7fff1234
     *   p:  [0x7fff1234]  (p stores the address of x)
     */

    printf("x        = %d\n",  x);           /* the value in x          */
    printf("&x       = %p\n",  (void *)&x);  /* the address of x        */
    printf("p        = %p\n",  (void *)p);   /* the address stored in p */
    printf("*p       = %d\n",  *p);          /* dereference: value AT p = 42 */
    printf("&p       = %p\n",  (void *)&p);  /* the address of p itself */

    printf("\n--- Modifying x through p ---\n");
    *p = 100;            /* dereference p and WRITE 100 into that location */
    printf("After *p = 100: x = %d\n", x);  /* x is now 100! */

    /* -------------------------------------------------------------------
     * NULL POINTER — "this pointer points nowhere"
     *
     * NULL is a special pointer value (typically 0 or ((void*)0)).
     * It signals "I don't point to a valid object."
     * Dereferencing NULL causes a SEGFAULT (crash) — use as a safety sentinel.
     * ALWAYS check pointers for NULL before dereferencing them.
     * ------------------------------------------------------------------- */
    printf("\n--- NULL pointer ---\n");
    int *null_ptr = NULL;
    printf("null_ptr = %p\n", (void *)null_ptr);
    /* DO NOT: *null_ptr = 5; — this would crash immediately */
    if (null_ptr != NULL) {
        printf("safe to dereference\n");
    } else {
        printf("pointer is NULL — not dereferencing (would crash!)\n");
    }

    /* -------------------------------------------------------------------
     * POINTER TYPES MATTER
     *
     * The type of a pointer determines:
     *   1. How many bytes are read/written when you dereference it
     *   2. How pointer arithmetic works (how many bytes per ++)
     *
     * int *    → reads 4 bytes (on most systems)
     * char *   → reads 1 byte
     * double * → reads 8 bytes
     *
     * If you cast a pointer to the wrong type, you read the wrong number
     * of bytes and get nonsense. This is dangerous but legal in C.
     * ------------------------------------------------------------------- */
    printf("\n--- Pointer types ---\n");
    int   ival = 0x41424344;    /* 4 bytes: 0x41='A', 0x42='B', etc. */
    char *cptr = (char *)&ival; /* reinterpret the bytes as chars */

    printf("int value: 0x%X\n", ival);
    /* On a little-endian system, cptr[0] is the LEAST significant byte */
    printf("Byte 0 (via char*): 0x%02X = '%c'\n", (unsigned char)cptr[0], cptr[0]);

    /* -------------------------------------------------------------------
     * FUNCTIONS MODIFYING VARIABLES VIA POINTERS
     * ------------------------------------------------------------------- */
    printf("\n--- Pass by pointer ---\n");
    int val = 10;
    printf("Before increment: val = %d\n", val);
    increment(&val);
    printf("After increment:  val = %d\n", val);

    /* ===================================================================
     * POINTER ARITHMETIC
     * =================================================================== */
    demonstrate_pointer_arithmetic();

    /* ===================================================================
     * POINTERS AND ARRAYS
     * =================================================================== */
    demonstrate_pointers_and_arrays();

    /* ===================================================================
     * POINTER TO POINTER
     * =================================================================== */
    demonstrate_pointer_to_pointer();

    return 0;
}

void increment(int *n)
{
    (*n)++;  /* parentheses required: *n++ would increment the pointer, not the value */
}

void demonstrate_pointer_arithmetic(void)
{
    printf("\n=== Pointer Arithmetic ===\n");

    /* When you add 1 to a pointer, it advances by sizeof(*pointer) bytes.
     * So an int* advances by 4 bytes per ++.
     * A char* advances by 1 byte per ++.
     * This is what makes pointer arithmetic useful for traversing arrays. */

    int arr[] = {10, 20, 30, 40, 50};
    int *p = arr;   /* p points to arr[0] — array name IS a pointer to first element */

    printf("arr[0] via p:     %d  (address: %p)\n", *p, (void *)p);

    p++;  /* advance by sizeof(int) = 4 bytes */
    printf("arr[1] via p++:   %d  (address: %p)\n", *p, (void *)p);

    p += 2;  /* skip 2 elements (advance by 2*4 = 8 bytes) */
    printf("arr[3] via p+=2:  %d  (address: %p)\n", *p, (void *)p);

    /* Pointer subtraction gives the NUMBER OF ELEMENTS between two pointers */
    int *start = arr;
    int *end   = arr + 5;  /* one past the last valid element */
    printf("Number of elements: %td\n", end - start);  /* %td for ptrdiff_t */

    /* Traverse array with a pointer loop — exactly how standard library functions work */
    printf("All elements via pointer: ");
    for (int *q = arr; q < end; q++) {
        printf("%d ", *q);
    }
    printf("\n");
}

void demonstrate_pointers_and_arrays(void)
{
    printf("\n=== Pointers and Arrays ===\n");

    /*
     * CRITICAL INSIGHT: In most contexts, an array name "decays" to a
     * pointer to its first element. These are equivalent:
     *   arr[i]   ←→   *(arr + i)
     *
     * But arrays and pointers are NOT identical:
     *   - sizeof(array) gives the total size in bytes
     *   - sizeof(pointer) gives only the size of the pointer (4 or 8 bytes)
     *   - You cannot reassign an array name (arr = something is illegal)
     */

    int arr[5] = {1, 2, 3, 4, 5};
    int *p = arr;  /* p points to arr[0] */

    printf("arr[2]    = %d\n", arr[2]);       /* index notation */
    printf("*(arr+2)  = %d\n", *(arr + 2));   /* pointer notation — equivalent */
    printf("p[2]      = %d\n", p[2]);         /* pointer used as array — same! */
    printf("*(p+2)    = %d\n", *(p + 2));     /* all four are identical */

    printf("\nsizeof(arr) = %zu (total bytes)\n", sizeof(arr));  /* 20 */
    printf("sizeof(p)   = %zu (pointer size)\n", sizeof(p));    /* 8 on 64-bit */

    /* When you pass an array to a function, it decays to a pointer.
     * Inside the function, sizeof gives the POINTER size, not array size.
     * This is why functions that take arrays also need a length parameter. */
}

void demonstrate_pointer_to_pointer(void)
{
    printf("\n=== Pointer to Pointer ===\n");

    /*
     * A pointer to a pointer stores the address of another pointer.
     * This is used for:
     *   - Arrays of strings (char **)
     *   - Functions that need to modify a pointer (void func(int **pp))
     *   - Dynamic 2D arrays
     */

    int x = 99;
    int *p  = &x;   /* p  holds address of x  */
    int **pp = &p;  /* pp holds address of p  */

    printf("x   = %d\n",  x);
    printf("*p  = %d\n",  *p);    /* dereference once: get x  */
    printf("**pp = %d\n", **pp);  /* dereference twice: get x */

    **pp = 77;   /* modify x through two levels of indirection */
    printf("After **pp = 77: x = %d\n", x);

    /* Common use case: array of strings */
    const char *days[] = {"Mon", "Tue", "Wed", "Thu", "Fri"};
    /* days is char *[] — pointer to the first char*  */
    /* (or equivalently, char **) */
    for (int i = 0; i < 5; i++) {
        printf("days[%d] = %s\n", i, days[i]);
    }
}

/*
 * Exercise:
 * 1. Write a function that takes an int array and its length and reverses
 *    the array IN PLACE using only pointer arithmetic (no indexing with []).
 *
 * 2. Write a function: void str_to_upper(char *s)
 *    that converts all lowercase letters in s to uppercase by modifying
 *    the string in place. (Hint: 'a'-'z' are ASCII 97-122; subtract 32
 *    to convert. Or use toupper() from <ctype.h>.)
 *
 * 3. Demonstrate the difference between:
 *       const int *p     (pointer to const int: can't modify *p)
 *       int * const p    (const pointer to int: can't change p itself)
 *       const int * const p  (both const)
 *    Write code that proves each restriction at compile time.
 *
 * 4. What is a "wild pointer"? What is a "dangling pointer"?
 *    Write an example of each (in comments — don't actually run them!).
 *    How do you avoid each?
 */
