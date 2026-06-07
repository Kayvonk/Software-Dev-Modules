/*
 * Lesson 04: Control Flow
 * Module 07 — C Fundamentals
 *
 * Control flow determines the ORDER in which statements execute.
 * Without it, a program would just run from top to bottom in a straight
 * line with no decisions and no repetition.
 *
 * C has:
 *   - if / else if / else  (make decisions)
 *   - switch / case        (multi-branch decisions on integer values)
 *   - while                (loop while a condition is true)
 *   - do-while             (loop at least once, then check)
 *   - for                  (loop with init/condition/update in one line)
 *   - break / continue     (alter loop behavior)
 *   - goto                 (jump to a label — use sparingly)
 */

#include <stdio.h>

int main(void)
{
    /* ===================================================================
     * IF / ELSE IF / ELSE
     *
     * The condition is any expression that evaluates to an integer.
     * 0 = false. Anything else = true. This includes negative numbers!
     * =================================================================== */
    printf("=== if / else if / else ===\n");

    int score = 72;

    if (score >= 90) {
        printf("Grade: A\n");
    } else if (score >= 80) {
        printf("Grade: B\n");
    } else if (score >= 70) {
        printf("Grade: C\n");
    } else if (score >= 60) {
        printf("Grade: D\n");
    } else {
        printf("Grade: F\n");
    }

    /* WHY always use braces {}?
     * Without braces, only the NEXT SINGLE STATEMENT belongs to the if.
     * This leads to a classic mistake: */

    int x = 5;
    /* DANGEROUS (legal but misleading): */
    if (x > 10)
        printf("x > 10\n");
        printf("this ALWAYS runs!\n");  /* NOT part of the if — always executes */

    /* SAFE (always use braces): */
    if (x > 10) {
        printf("x > 10\n");
        printf("this only runs if x > 10\n");
    }

    /* ===================================================================
     * SWITCH / CASE
     *
     * Switch works ONLY on integer expressions (int, char, enum).
     * It cannot be used with floating-point or strings.
     *
     * CRITICAL: each case needs a 'break' or execution "falls through"
     * to the next case! Fall-through is sometimes intentional, but
     * usually a bug. Always document intentional fall-through.
     * =================================================================== */
    printf("\n=== switch / case ===\n");

    char grade = 'B';

    switch (grade) {
        case 'A':
            printf("Excellent!\n");
            break;  /* without this, execution would fall into case 'B' */
        case 'B':
            printf("Good job!\n");
            break;
        case 'C':
            printf("Passing.\n");
            break;
        case 'D':  /* intentional fall-through: D and F get same message */
        case 'F':
            printf("Needs improvement.\n");
            break;
        default:
            printf("Unknown grade.\n");
            break;
    }

    /* ===================================================================
     * WHILE LOOP
     *
     * The while loop checks the condition BEFORE each iteration.
     * If the condition is false from the start, the body never runs.
     * =================================================================== */
    printf("\n=== while loop ===\n");

    int count = 0;
    while (count < 5) {
        printf("count = %d\n", count);
        count++;   /* IMPORTANT: without this, infinite loop! */
    }

    /* ===================================================================
     * DO-WHILE LOOP
     *
     * The do-while loop runs the body FIRST, then checks the condition.
     * Guarantees at least one execution. Useful for menus, input validation.
     * =================================================================== */
    printf("\n=== do-while loop ===\n");

    int num = 10;
    do {
        printf("num = %d\n", num);
        num += 10;
    } while (num <= 30);

    /* ===================================================================
     * FOR LOOP
     *
     * The most common loop in C. Three parts:
     *   for (initializer; condition; update)
     *
     * All three parts are optional (for(;;) is an infinite loop).
     * The initializer runs once. The condition is checked before each
     * iteration. The update runs after each iteration.
     * =================================================================== */
    printf("\n=== for loop ===\n");

    for (int i = 0; i < 5; i++) {
        printf("i = %d\n", i);
    }
    /* Note: 'i' declared inside the for is scoped to the loop (C99+) */

    /* Counting backwards */
    printf("\nCounting down:\n");
    for (int i = 5; i > 0; i--) {
        printf("%d ", i);
    }
    printf("\n");

    /* Nested loops — multiplication table */
    printf("\nMultiplication table (3x3):\n");
    for (int row = 1; row <= 3; row++) {
        for (int col = 1; col <= 3; col++) {
            printf("%3d ", row * col);  /* %3d = minimum 3-char wide field */
        }
        printf("\n");
    }

    /* ===================================================================
     * BREAK AND CONTINUE
     *
     * break    — immediately exit the CURRENT loop or switch
     * continue — skip the REST of this iteration, go to next iteration
     * =================================================================== */
    printf("\n=== break and continue ===\n");

    /* break: stop when we find 7 */
    printf("Searching for 7: ");
    for (int i = 0; i < 20; i++) {
        if (i == 7) {
            printf("found 7! Stopping.\n");
            break;   /* exits the for loop entirely */
        }
        printf("%d ", i);
    }

    /* continue: skip even numbers */
    printf("Odd numbers only: ");
    for (int i = 0; i < 10; i++) {
        if (i % 2 == 0) {
            continue;  /* skip to next iteration */
        }
        printf("%d ", i);
    }
    printf("\n");

    /* ===================================================================
     * THE TERNARY OPERATOR (conditional expression)
     *
     * condition ? value_if_true : value_if_false
     *
     * It's not a control flow statement, but it's an inline way to
     * choose between two values based on a condition.
     * Keep it simple — don't nest ternaries, it becomes unreadable.
     * =================================================================== */
    printf("\n=== ternary operator ===\n");

    int temperature = 22;
    const char *weather = (temperature > 20) ? "warm" : "cold";
    printf("It is %s outside.\n", weather);

    int abs_val = (x >= 0) ? x : -x;
    printf("Absolute value of %d is %d\n", x, abs_val);

    return 0;
}

/*
 * Exercise:
 * 1. Write a for loop that prints the first 10 Fibonacci numbers.
 *    (0, 1, 1, 2, 3, 5, 8, 13, 21, 34)
 *
 * 2. Write a while loop that counts how many times you can halve a number
 *    (using integer division) before it reaches 0. This is related to
 *    logarithms — what's the relationship?
 *
 * 3. Using nested for loops, print this pattern:
 *    *
 *    **
 *    ***
 *    ****
 *    *****
 *
 * 4. Write a switch statement that converts a number (1-7) to the
 *    corresponding day of the week. Use the default case for invalid input.
 */
