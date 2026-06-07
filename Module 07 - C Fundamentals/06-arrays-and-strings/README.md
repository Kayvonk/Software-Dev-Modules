# Arrays and Strings

## What You'll Learn
- How arrays store multiple values in contiguous memory
- Why C arrays have no bounds checking and how this causes buffer overflows
- How C strings are null-terminated character arrays
- Essential string functions from `<string.h>`
- Safe vs. unsafe string operations

## Explanation

An array in C is a contiguous block of memory — all elements are stored side by side, one after another, with no gaps. Think of it as a parking lot with numbered spaces: space 0, space 1, space 2, and so on. Each space holds exactly one element (one car), and all spaces are the same size. The "address" of the array is the address of space 0. This layout is why array access is blazingly fast — to reach element `arr[i]`, the CPU just computes `base_address + i * sizeof(element)` and reads directly from that location.

The danger is that C imposes absolutely no fence around the parking lot. If you write `arr[100]` on a 10-element array, C will happily read or write whatever memory happens to live at that address. There's no bounds check, no exception, no warning — just silent memory corruption. This is the root cause of buffer overflows, which account for a huge fraction of real-world security vulnerabilities. The discipline of tracking array sizes manually is one of the first things every C programmer must internalize.

Strings in C are built on top of arrays: a C string is simply an array of `char` where the last element is the null character `'\0'` (byte value zero). The string `"Hello"` occupies 6 bytes: `H`, `e`, `l`, `l`, `o`, `\0`. Every string function (`strlen`, `printf`'s `%s`, `strcpy`, etc.) reads characters one by one until it finds the `'\0'`. If the null terminator is missing or in the wrong place, these functions will read past the end of the buffer — a classic source of bugs.

## Key Concepts

```c
/* Array declaration and initialization */
int scores[5];                     /* uninitialized (garbage values!) */
int primes[] = {2, 3, 5, 7, 11};  /* size inferred = 5               */
int zeros[10] = {0};               /* all elements initialized to 0   */

/* Access with 0-based indices */
primes[0] = 2;   /* first element */
primes[4] = 11;  /* last element  */

/* Calculate size safely */
int len = sizeof(primes) / sizeof(primes[0]);  /* 5 */
```

```c
/* Strings: null-terminated char arrays */
char name[10] = "Alice";  /* A l i c e \0 _ _ _ _ (6 used, 10 allocated) */

/* Read-only: string literal */
const char *label = "read-only";   /* do NOT write to this */

/* strlen does NOT count the null terminator */
printf("%zu\n", strlen("Hello")); /* 5, not 6 */
printf("%zu\n", sizeof("Hello")); /* 6 — includes \0 */
```

```c
/* Key string functions from <string.h> */
#include <string.h>

char buf[50];
strcpy(buf, "Hello");          /* copy — UNSAFE if buf too small */
strcat(buf, ", World!");       /* append */
size_t len = strlen(buf);      /* length (excluding \0) */
int eq = strcmp("abc", "abc"); /* 0 if equal */

/* SAFER alternatives — always prefer these */
strncpy(buf, src, sizeof(buf) - 1);
buf[sizeof(buf) - 1] = '\0';  /* strncpy may not null-terminate! */
```

```c
/* Iterating a string two ways */
char word[] = "hello";

for (int i = 0; word[i] != '\0'; i++) {  /* index-based    */
    printf("%c", word[i]);
}

for (char *p = word; *p; p++) {           /* pointer-based  */
    printf("%c", *p);
}
```

## Common Mistakes

**Mistake 1: Off-by-one buffer overflow**
Forgetting to allocate space for the null terminator is the most common string bug.

```c
char name[5];
strcpy(name, "Alice");   /* "Alice" is 6 bytes (A-l-i-c-e-\0) — OVERFLOW! */
/* name needs to be at least 6 bytes */
char name2[6];
strcpy(name2, "Alice");  /* correct */
```

**Mistake 2: Comparing strings with `==` instead of `strcmp`**
`==` on two `char *` pointers compares the *addresses*, not the *contents*. This is almost never what you want.

```c
char s1[] = "hello";
char s2[] = "hello";

if (s1 == s2)              /* compares addresses — almost always false! */
if (strcmp(s1, s2) == 0)   /* compares contents — correct */
```

**Mistake 3: Modifying a string literal**
String literals like `"hello"` are stored in read-only memory. Trying to modify them causes a segmentation fault (crash).

```c
char *s = "hello";
s[0] = 'H';    /* CRASH: segmentation fault — read-only memory */

char s2[] = "hello";  /* array copy on the stack — modifiable */
s2[0] = 'H';          /* fine: s2 is now "Hello" */
```

## Try It

1. Write `void reverse_string(char *s)` that reverses a string in place (no extra buffer). Use two indices starting at each end, swapping and moving toward the middle. Test with `"hello"` (odd length) and `"abcd"` (even length).

2. Write a function `int is_palindrome(const char *s)` that returns 1 if the string reads the same forwards and backwards. Use your `reverse_string` or work directly with indices.

3. Declare an `int arr[5]` without initializing it. Print all 5 elements with `%d`. Run it multiple times. Are the values the same? What does this tell you about uninitialized memory?

## Summary

C arrays are contiguous blocks of identically-typed memory, accessed by 0-based index with no safety checks. C strings are null-terminated character arrays — every string operation relies on finding `'\0'` to know where the string ends. Buffer overflows happen when you write past the end of an array, and C provides no protection against them. Always track your array lengths, always allocate room for the null terminator, always use `strcmp` for string comparison, and prefer the safer `strncpy`/`strncat` functions over their unchecked counterparts.
