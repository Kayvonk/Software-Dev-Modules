/*
 * Lesson 06: Arrays and Strings
 * Module 07 — C Fundamentals
 *
 * Arrays in C are contiguous blocks of memory holding elements of the same type.
 * Strings in C are just arrays of char terminated by a null byte ('\0').
 *
 * MENTAL MODEL: An array is like a parking lot — numbered spaces in a row.
 * Space 0, space 1, space 2... Each space holds ONE car (one element).
 * The lot's "address" is the address of space 0.
 * There's no fence around the lot — you can accidentally drive into the
 * neighboring building (buffer overflow) and C won't stop you.
 */

#include <stdio.h>
#include <string.h>   /* strlen, strcpy, strcat, strcmp, etc. */

int main(void)
{
    /* ===================================================================
     * ARRAYS: DECLARATION AND INITIALIZATION
     * =================================================================== */
    printf("=== Arrays ===\n");

    /* Declaration with size — elements are uninitialized (garbage values) */
    int scores[5];

    /* Declaration with initializer list — compiler counts the elements */
    int primes[] = {2, 3, 5, 7, 11};  /* size is inferred as 5 */

    /* Partial initialization — remaining elements are set to 0 */
    int zeros[10] = {0};  /* all 10 elements become 0 */

    /* Access and modify with 0-based indexing */
    scores[0] = 95;
    scores[1] = 87;
    scores[2] = 91;
    scores[3] = 78;
    scores[4] = 84;

    /* Compute size at runtime: sizeof(array) / sizeof(first element) */
    int num_primes = sizeof(primes) / sizeof(primes[0]);

    printf("Primes (%d elements): ", num_primes);
    for (int i = 0; i < num_primes; i++) {
        printf("%d ", primes[i]);
    }
    printf("\n");

    /* Compute average score */
    int total = 0;
    int num_scores = sizeof(scores) / sizeof(scores[0]);
    for (int i = 0; i < num_scores; i++) {
        total += scores[i];
    }
    printf("Average score: %.1f\n", (double)total / num_scores);

    /* ===================================================================
     * OUT-OF-BOUNDS ACCESS — THE MOST DANGEROUS BUG IN C
     *
     * C arrays have NO bounds checking. If you access index 5 of a
     * 5-element array (valid indices: 0-4), C will:
     *   - Read or write whatever memory happens to be at that address
     *   - Not warn you, not crash (usually), not raise an exception
     *   - Silently corrupt data or read garbage
     *
     * This is the root cause of most C security vulnerabilities
     * (buffer overflows, stack smashing, heap corruption).
     * =================================================================== */
    printf("\n=== Danger: out-of-bounds (shown safely via comment) ===\n");
    /* DO NOT DO THIS: */
    /* printf("%d\n", scores[10]);  // reads garbage memory — undefined behavior */
    /* scores[10] = 99;             // writes to random memory — corruption     */
    printf("(out-of-bounds examples shown in comments only — never do this!)\n");

    /* ===================================================================
     * 2D ARRAYS
     *
     * A 2D array is an array of arrays. In memory, it's stored in
     * ROW-MAJOR ORDER — all of row 0 comes before all of row 1.
     *
     * matrix[row][col]
     * =================================================================== */
    printf("\n=== 2D Arrays ===\n");

    int matrix[3][4] = {
        {1,  2,  3,  4},
        {5,  6,  7,  8},
        {9, 10, 11, 12}
    };

    for (int row = 0; row < 3; row++) {
        for (int col = 0; col < 4; col++) {
            printf("%4d", matrix[row][col]);
        }
        printf("\n");
    }

    /* ===================================================================
     * STRINGS: NULL-TERMINATED ARRAYS OF CHAR
     *
     * A C string is an array of char where the last character is '\0'
     * (the null terminator — byte value 0).
     *
     * "Hello" is stored as: H e l l o \0
     *                        0 1 2 3 4  5  (indices)
     *
     * The null terminator is how functions like printf know where the
     * string ends — they read characters until they hit '\0'.
     * If '\0' is missing, functions read past the end of the buffer!
     * =================================================================== */
    printf("\n=== Strings ===\n");

    /* String literal — stored in read-only memory, cannot be modified */
    const char *literal = "Hello, World!";

    /* String as an array — stored on the stack, CAN be modified */
    char greeting[20] = "Hello";   /* reserves 20 bytes; 6 used ("Hello\0") */

    printf("Literal:  %s\n", literal);
    printf("Greeting: %s\n", greeting);
    printf("Length of greeting: %zu\n", strlen(greeting));  /* 5, not 6 */
    printf("Size of greeting array: %zu\n", sizeof(greeting)); /* 20 */

    /* ===================================================================
     * STRING FUNCTIONS FROM <string.h>
     *
     * ALWAYS be careful about buffer sizes! These functions can overflow
     * buffers if the destination isn't large enough.
     * =================================================================== */
    char dest[50];

    /* strcpy — copy a string into a buffer */
    strcpy(dest, "Hello");         /* dest now contains "Hello\0" */
    printf("After strcpy: %s\n", dest);

    /* strcat — concatenate (append) a string */
    strcat(dest, ", World!");      /* appends ", World!" to dest */
    printf("After strcat: %s\n", dest);

    /* strlen — length of string (NOT including the null terminator) */
    printf("strlen: %zu\n", strlen(dest));

    /* strcmp — compare two strings lexicographically
     * Returns: 0 if equal, negative if s1 < s2, positive if s1 > s2 */
    char s1[] = "apple";
    char s2[] = "banana";
    int cmp = strcmp(s1, s2);
    printf("strcmp(\"apple\", \"banana\") = %d (negative means apple < banana)\n", cmp);

    /* SAFE alternatives: strncpy, strncat — specify max bytes to prevent overflow */
    char safe_buf[10];
    strncpy(safe_buf, "Hello, this is too long!", sizeof(safe_buf) - 1);
    safe_buf[sizeof(safe_buf) - 1] = '\0';  /* ALWAYS null-terminate manually! */
    printf("Safe copy: %s\n", safe_buf);

    /* ===================================================================
     * ITERATING OVER A STRING
     * =================================================================== */
    printf("\n=== Iterating over a string ===\n");
    char word[] = "C language";

    /* Method 1: use strlen */
    for (size_t i = 0; i < strlen(word); i++) {
        printf("[%c]", word[i]);
    }
    printf("\n");

    /* Method 2: stop at null terminator (more efficient — strlen not called each iteration) */
    for (char *p = word; *p != '\0'; p++) {
        printf("[%c]", *p);  /* *p dereferences the pointer to get the character */
    }
    printf("\n");

    /* Count vowels */
    int vowels = 0;
    for (int i = 0; word[i] != '\0'; i++) {
        char ch = word[i];
        if (ch=='a' || ch=='e' || ch=='i' || ch=='o' || ch=='u' ||
            ch=='A' || ch=='E' || ch=='I' || ch=='O' || ch=='U') {
            vowels++;
        }
    }
    printf("Vowels in \"%s\": %d\n", word, vowels);

    (void)zeros;  /* suppress unused warning */
    return 0;
}

/*
 * Exercise:
 * 1. Write a function reverse_string(char *str) that reverses a string
 *    IN PLACE (without creating a new array). Hint: swap characters from
 *    both ends working toward the middle.
 *
 * 2. Write a function int count_char(const char *str, char target) that
 *    counts how many times 'target' appears in 'str'.
 *
 * 3. Write a function to find the maximum value in an integer array.
 *    Signature: int array_max(const int *arr, int len);
 *    Why is 'const int *' better than 'int *' here?
 *
 * 4. What happens if you do: char *s = "hello"; s[0] = 'H'; ?
 *    Try it. What error do you get? Why? (Hint: string literals are
 *    in read-only memory.)
 */
