/*
 * Lesson 08: Memory Management
 * Module 07 — C Fundamentals
 *
 * C gives you two regions to store data:
 *
 * STACK — automatic, fast, limited size
 *   - Local variables live here
 *   - Allocated automatically when you enter a function
 *   - Freed automatically when the function returns
 *   - Typically 1-8 MB total
 *
 * HEAP — manual, slower, large (limited only by RAM)
 *   - You request memory with malloc()/calloc()/realloc()
 *   - YOU are responsible for freeing it with free()
 *   - If you forget to free: MEMORY LEAK
 *   - If you use memory after freeing: USE-AFTER-FREE (undefined behavior)
 *   - If you free the same pointer twice: DOUBLE FREE (crash or corruption)
 *
 * MENTAL MODEL: The stack is like a notepad — you jot things down quickly
 * and tear off the page when you're done. The heap is like renting warehouse
 * space — you call the rental company (malloc), they give you a unit, and
 * YOU must call them to release it (free). If you forget, you're paying
 * forever (memory leak). If you use the unit after releasing it (dangling
 * pointer), someone else might be using that space — chaos.
 */

#include <stdio.h>
#include <stdlib.h>   /* malloc, calloc, realloc, free */
#include <string.h>   /* memset, memcpy */

void stack_vs_heap_demo(void);
void malloc_demo(void);
void calloc_demo(void);
void realloc_demo(void);
void memory_safety_demo(void);

int main(void)
{
    stack_vs_heap_demo();
    malloc_demo();
    calloc_demo();
    realloc_demo();
    memory_safety_demo();
    return 0;
}

/* =========================================================================
 * STACK vs HEAP
 * ========================================================================= */
void stack_vs_heap_demo(void)
{
    printf("=== Stack vs Heap ===\n");

    /* Stack allocation — happens automatically */
    int stack_var = 42;
    int stack_array[5] = {1, 2, 3, 4, 5};

    /* Heap allocation — you request it explicitly */
    int *heap_int   = (int *)malloc(sizeof(int));
    int *heap_array = (int *)malloc(5 * sizeof(int));

    /* Stack addresses are typically "high" (near top of virtual address space) */
    /* Heap addresses are typically "low" (near bottom, grows upward) */
    printf("Stack variable address: %p\n", (void *)&stack_var);
    printf("Heap int address:       %p\n", (void *)heap_int);

    /* ALWAYS check that malloc succeeded — it returns NULL on failure */
    if (heap_int == NULL || heap_array == NULL) {
        fprintf(stderr, "malloc failed — out of memory!\n");
        free(heap_int);    /* free whatever succeeded */
        free(heap_array);
        return;
    }

    *heap_int = 100;
    for (int i = 0; i < 5; i++) {
        heap_array[i] = stack_array[i] * 10;
    }

    printf("Stack array[2] = %d\n", stack_array[2]);
    printf("Heap array[2]  = %d\n", heap_array[2]);

    /* ALWAYS free heap memory when you're done with it */
    free(heap_int);
    free(heap_array);

    /* After free(), set the pointer to NULL.
     * This prevents accidental use-after-free — dereferencing a NULL
     * pointer causes a crash (bad but detectable), while dereferencing
     * a dangling non-NULL pointer causes silent corruption (worse). */
    heap_int   = NULL;
    heap_array = NULL;

    printf("Stack var is still valid: %d\n", stack_var);  /* fine — stack not freed */
    printf("\n");
}

/* =========================================================================
 * malloc() — memory allocation
 * Allocates N bytes of uninitialized memory on the heap.
 * Returns void* (a generic pointer) or NULL on failure.
 * ========================================================================= */
void malloc_demo(void)
{
    printf("=== malloc() ===\n");

    /* Allocate space for one int */
    int *p = (int *)malloc(sizeof(int));
    if (p == NULL) { fprintf(stderr, "malloc failed\n"); return; }

    *p = 999;
    printf("Heap int: %d at address %p\n", *p, (void *)p);
    free(p);
    p = NULL;

    /* Allocate a dynamic array */
    int n = 7;
    int *arr = (int *)malloc(n * sizeof(int));
    if (arr == NULL) { fprintf(stderr, "malloc failed\n"); return; }

    /* malloc gives UNINITIALIZED memory — contents are garbage! */
    printf("Uninitialized heap array: ");
    for (int i = 0; i < n; i++) {
        printf("%d ", arr[i]);   /* garbage values */
    }
    printf("\n");

    /* Initialize manually */
    for (int i = 0; i < n; i++) {
        arr[i] = i * i;   /* 0, 1, 4, 9, 16, 25, 36 */
    }

    printf("Initialized heap array:   ");
    for (int i = 0; i < n; i++) {
        printf("%d ", arr[i]);
    }
    printf("\n");

    free(arr);
    arr = NULL;
    printf("\n");
}

/* =========================================================================
 * calloc() — clear allocation
 * Like malloc but ZEROES all bytes. Useful when you need initialized memory.
 * calloc(count, size) allocates count * size bytes, all set to 0.
 * ========================================================================= */
void calloc_demo(void)
{
    printf("=== calloc() ===\n");

    int n = 5;
    int *arr = (int *)calloc(n, sizeof(int));
    if (arr == NULL) { fprintf(stderr, "calloc failed\n"); return; }

    /* calloc guarantees all bytes are 0 */
    printf("calloc'd array (should be all 0s): ");
    for (int i = 0; i < n; i++) {
        printf("%d ", arr[i]);   /* guaranteed: 0 0 0 0 0 */
    }
    printf("\n");

    free(arr);
    arr = NULL;
    printf("\n");
}

/* =========================================================================
 * realloc() — resize an existing heap allocation
 * Grows or shrinks an existing block of memory.
 * If growing, new bytes are uninitialized.
 * May return a DIFFERENT pointer if the block needed to move.
 * ========================================================================= */
void realloc_demo(void)
{
    printf("=== realloc() ===\n");

    /* Start with 3 ints */
    int count = 3;
    int *arr = (int *)malloc(count * sizeof(int));
    if (arr == NULL) { fprintf(stderr, "malloc failed\n"); return; }

    for (int i = 0; i < count; i++) arr[i] = i + 1;

    printf("Before realloc (%d elements): ", count);
    for (int i = 0; i < count; i++) printf("%d ", arr[i]);
    printf("\n");
    printf("Old address: %p\n", (void *)arr);

    /* Grow to 6 ints */
    count = 6;
    /* CRITICAL: use a temp pointer!
     * If realloc fails, it returns NULL but does NOT free the old pointer.
     * If you do: arr = realloc(arr, ...) and it fails,
     * you've lost your only reference to the old block — MEMORY LEAK! */
    int *temp = (int *)realloc(arr, count * sizeof(int));
    if (temp == NULL) {
        fprintf(stderr, "realloc failed\n");
        free(arr);   /* free old block — we still have the pointer */
        return;
    }
    arr = temp;   /* safe to update now */

    /* New elements are uninitialized — initialize them */
    for (int i = 3; i < count; i++) arr[i] = i + 1;

    printf("After realloc (%d elements):  ", count);
    for (int i = 0; i < count; i++) printf("%d ", arr[i]);
    printf("\n");
    printf("New address: %p (may differ from old)\n", (void *)arr);

    free(arr);
    arr = NULL;
    printf("\n");
}

/* =========================================================================
 * MEMORY SAFETY — The bugs that break C programs
 * ========================================================================= */
void memory_safety_demo(void)
{
    printf("=== Memory safety patterns ===\n");

    /* --- Pattern 1: memset — zero out a buffer --- */
    char buffer[64];
    memset(buffer, 0, sizeof(buffer));   /* fill all bytes with 0 */
    /* Now buffer is safe to use as a null-terminated string */
    printf("Empty buffer: \"%s\"\n", buffer);

    /* --- Pattern 2: memcpy — copy raw bytes --- */
    int src[] = {1, 2, 3, 4, 5};
    int dst[5];
    memcpy(dst, src, sizeof(src));   /* copy sizeof(src) bytes from src to dst */
    printf("memcpy result: %d %d %d %d %d\n",
           dst[0], dst[1], dst[2], dst[3], dst[4]);

    /* --- Pattern 3: Ownership rules ---
     *
     * The GOLDEN RULES of heap memory:
     *   1. Every malloc must have exactly one free.
     *   2. The entity that allocates memory should be responsible for freeing it.
     *   3. Never use memory after freeing it.
     *   4. Never free the same pointer twice.
     *   5. Never free a pointer you didn't malloc (e.g., stack memory).
     *   6. Always check malloc/calloc/realloc for NULL before using the result.
     */

    printf("\nGolden rules of heap memory:\n");
    printf("1. Every malloc has exactly one free.\n");
    printf("2. The allocator is responsible for freeing.\n");
    printf("3. Never use memory after free().\n");
    printf("4. Never free the same pointer twice.\n");
    printf("5. Never free stack memory.\n");
    printf("6. Always check for NULL after malloc.\n");

    /* --- Common mistakes shown as comments --- */

    /* MEMORY LEAK: malloc without free
     * int *x = malloc(4);  // allocated but never freed
     * x = malloc(8);       // previous pointer lost forever — LEAK!
     */

    /* DOUBLE FREE: crash or heap corruption
     * int *p = malloc(4);
     * free(p);
     * free(p);  // UNDEFINED BEHAVIOR — double free!
     */

    /* USE AFTER FREE: silent corruption or crash
     * int *p = malloc(sizeof(int));
     * *p = 42;
     * free(p);
     * printf("%d\n", *p);  // UNDEFINED BEHAVIOR — use after free
     */

    /* FREEING STACK MEMORY: crash
     * int x = 5;
     * free(&x);  // NEVER do this!
     */
}

/*
 * Exercise:
 * 1. Write a function char *duplicate_string(const char *src) that
 *    allocates heap memory for a copy of src and returns the pointer.
 *    (This is what the standard library's strdup() does.)
 *    The CALLER is responsible for freeing the returned pointer.
 *
 * 2. Write a simple "dynamic array" struct:
 *    typedef struct { int *data; int len; int capacity; } DynArray;
 *    Write functions:
 *      DynArray da_create(int initial_capacity);
 *      void da_push(DynArray *da, int value);  -- grows if needed
 *      void da_free(DynArray *da);
 *
 * 3. Run your program under Valgrind (Linux: valgrind ./main).
 *    Intentionally introduce a memory leak (comment out a free) and
 *    observe what Valgrind reports. Then fix it and run again.
 *
 * 4. What is the difference between a stack overflow and a heap overflow?
 *    Give a code example that would cause each.
 */
