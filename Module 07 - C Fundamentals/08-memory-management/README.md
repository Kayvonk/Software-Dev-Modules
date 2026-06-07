# Memory Management

## What You'll Learn
- The difference between stack and heap memory
- How to allocate heap memory with `malloc`, `calloc`, and `realloc`
- How to release memory with `free`
- The three most dangerous heap bugs: memory leaks, use-after-free, and double-free
- Safe patterns for dynamic memory management

## Explanation

Every C program works with two kinds of memory: the **stack** and the **heap**. The stack is like a notepad — fast, automatic, and self-cleaning. When you enter a function, local variables are scribbled on the notepad. When the function returns, that page is torn off and discarded. Stack memory is managed entirely by the compiler; you don't have to think about it. The downside is that the notepad is small (typically 1–8 MB) and the data vanishes when the function exits.

The heap is like renting warehouse space. You call the rental company (`malloc`) and say "I need room for 100 integers." They find a suitable space, hand you the address, and you go to work. When you're done, you call them back (`free`) to release the space. The heap can be enormous — limited only by your available RAM — and the memory persists for as long as you hold the address, surviving across function calls and even accessible from any part of your program. The price of this power is total responsibility: if you forget to call `free`, you have a memory leak. If you use the memory after calling `free`, you have use-after-free (undefined behavior). If you call `free` twice on the same pointer, you have a double-free (crash or heap corruption).

These bugs are among the most dangerous in all of software engineering. They are the source of countless real-world vulnerabilities: buffer overflows, heap sprays, use-after-free exploits. Tools like Valgrind (Linux), AddressSanitizer (`-fsanitize=address`), and careful code review are your defenses. The discipline of treating heap memory like a scarce, shared resource — always freeing what you allocate, always checking for NULL, never using freed memory — is what separates professional C programmers from those who write crashes.

## Key Concepts

```c
#include <stdlib.h>

/* malloc — allocates N uninitialized bytes, returns void* or NULL */
int *arr = (int *)malloc(10 * sizeof(int));
if (arr == NULL) { /* handle error */ }

/* calloc — allocates count*size bytes, ALL ZEROED */
int *zeroed = (int *)calloc(10, sizeof(int));  /* all 0s */

/* realloc — resize existing allocation; may return new pointer */
int *bigger = (int *)realloc(arr, 20 * sizeof(int));
if (bigger == NULL) { free(arr); /* handle error */ }
arr = bigger;

/* free — release the memory; ALWAYS match every malloc with a free */
free(arr);
arr = NULL;   /* set to NULL to prevent accidental use-after-free */
```

```c
/* Stack vs Heap: where variables live */
void example(void) {
    int stack_var = 42;           /* stack: auto-allocated, auto-freed  */
    int *heap_var = malloc(4);    /* heap: you allocate, you free        */

    printf("%p\n", (void *)&stack_var); /* high address (stack grows down) */
    printf("%p\n", (void *)heap_var);   /* low address (heap grows up)     */

    free(heap_var);   /* must free — stack_var needs no free */
}
```

```c
/* Safe realloc pattern — avoid losing the old pointer if realloc fails */
int *tmp = (int *)realloc(arr, new_size * sizeof(int));
if (tmp == NULL) {
    /* arr still valid — handle error, then free(arr) */
    free(arr);
    return;
}
arr = tmp;   /* safe to update */
```

## Common Mistakes

**Mistake 1: Forgetting to check for `NULL` after `malloc`**
`malloc` returns `NULL` if the system can't allocate the requested memory. Using a `NULL` pointer without checking causes a segfault.

```c
int *p = (int *)malloc(1000000000 * sizeof(int));  /* may fail! */
*p = 42;   /* CRASH if p is NULL — never skip the check */

/* Correct */
if (p == NULL) {
    fprintf(stderr, "Out of memory\n");
    exit(EXIT_FAILURE);
}
*p = 42;   /* safe */
```

**Mistake 2: Memory leak — forgetting `free`**
Every heap allocation must be matched with exactly one `free`. Forgetting to free is called a memory leak. In long-running programs (servers, daemons), even small leaks accumulate and eventually exhaust all memory.

```c
void leaky_function(void) {
    int *data = (int *)malloc(100 * sizeof(int));
    /* ... do work ... */
    return;   /* forgot to free(data)! Leak: 400 bytes lost every call */
}

/* Fix */
void clean_function(void) {
    int *data = (int *)malloc(100 * sizeof(int));
    if (!data) return;
    /* ... do work ... */
    free(data);   /* always free before returning */
}
```

**Mistake 3: Use-after-free and dangling pointers**
After calling `free(p)`, the memory at `p` may be reallocated for something else. Any read or write through `p` is undefined behavior.

```c
int *p = (int *)malloc(sizeof(int));
*p = 42;
free(p);
printf("%d\n", *p);  /* USE-AFTER-FREE: undefined behavior */

/* Fix: set to NULL after free */
free(p);
p = NULL;
if (p != NULL) { printf("%d\n", *p); }  /* safe: never executed */
```

## Try It

1. Write `char *str_duplicate(const char *src)` that allocates a copy of `src` on the heap and returns it (like the standard `strdup`). The caller is responsible for freeing the result. Test it with `free()` when done.

2. Implement a simple growable array: a struct with `int *data`, `int len`, `int capacity`. Write `push(arr, value)` that doubles the capacity when full using `realloc`. Write `destroy(arr)` that frees the data.

3. Compile your program with AddressSanitizer: `gcc -fsanitize=address -g main.c -o main`. Introduce a deliberate memory error (write past the end of a `malloc`'d array) and observe the detailed error report. Then fix it and verify a clean run.

## Summary

Stack memory is automatic and fast but limited and temporary. Heap memory is manual and flexible but requires you to explicitly `malloc` and `free`. The three cardinal heap bugs are: memory leaks (forgot to free), use-after-free (used memory after freeing), and double-free (freed the same pointer twice). Always check `malloc` for `NULL`, always match every allocation with a `free`, and always set freed pointers to `NULL`. Tools like Valgrind and AddressSanitizer are essential for catching these bugs in practice.
