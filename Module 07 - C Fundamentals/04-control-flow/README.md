# Control Flow

## What You'll Learn
- How `if`, `else if`, and `else` enable decision-making
- How `switch` / `case` handles multi-branch integer decisions
- The three loop types: `while`, `do-while`, and `for`
- How `break` and `continue` alter loop behavior
- The ternary operator for inline conditional expressions

## Explanation

Control flow is the mechanism that makes programs intelligent. Without it, a program would be a simple list of instructions executed in order — like a recipe with no branching ("if the oven isn't hot enough...") and no repetition ("stir for 5 minutes"). Control flow lets your program make decisions based on data and repeat actions the right number of times.

In C, conditions are just integer expressions. There is no separate boolean type in classic C — `0` means false, and anything else means true. This means `if (-42)` is true, `if (0.0)` is false, and `if (pointer)` tests whether a pointer is non-null. This numeric interpretation of truth is powerful but can surprise programmers coming from languages with strict boolean types.

The `for` loop is C's most versatile loop construct, packing three operations (initialize, check, update) into a single line. But understanding *why* each type of loop exists helps you choose the right one: use `while` when you don't know how many iterations you need, `do-while` when the body must run at least once (like re-prompting for valid input), and `for` when you have a clear counter or iterator.

## Key Concepts

```c
/* if / else if / else */
if (score >= 90) {
    printf("A\n");
} else if (score >= 80) {
    printf("B\n");
} else {
    printf("C or below\n");
}
```

```c
/* switch — integer/char expressions only */
/* Every case needs 'break' or execution falls through! */
switch (day) {
    case 1: printf("Monday\n");    break;
    case 2: printf("Tuesday\n");   break;
    default: printf("Other\n");    break;
}
```

```c
/* Three loop types */
int i = 0;
while (i < 5)  { printf("%d\n", i++); }   /* check first    */

do { printf("%d\n", i--); } while (i > 0); /* run at least once */

for (int j = 0; j < 5; j++) { printf("%d\n", j); } /* init;check;update */
```

```c
/* break exits the loop; continue skips to next iteration */
for (int i = 0; i < 10; i++) {
    if (i == 5) break;       /* stop at 5      */
    if (i % 2 == 0) continue; /* skip evens     */
    printf("%d ", i);         /* prints 1 3     */
}
```

```c
/* Ternary: condition ? true_value : false_value */
int max = (a > b) ? a : b;
const char *label = (x >= 0) ? "positive" : "negative";
```

## Common Mistakes

**Mistake 1: Missing `break` in a `switch` statement**
Without `break`, execution "falls through" from one case into the next. This is occasionally intentional but is almost always a bug that produces mysterious behavior.

```c
switch (x) {
    case 1:
        printf("one\n");
        /* MISSING break — falls through to case 2! */
    case 2:
        printf("two\n");  /* This runs for BOTH x==1 and x==2 */
        break;
}
```

**Mistake 2: Forgetting to update the loop variable (infinite loop)**
In a `while` loop, if you forget to modify the condition variable, the loop runs forever. C does not detect this at compile time.

```c
int i = 0;
while (i < 10) {
    printf("%d\n", i);
    /* MISSING: i++ — this runs forever! */
}
```

**Mistake 3: Off-by-one errors**
The most common loop bug. Should the condition be `< n` or `<= n`? Should you start at `0` or `1`? Think carefully about the first and last values.

```c
/* Intended: print 1 through 5 */
for (int i = 1; i < 5; i++)  { printf("%d ", i); }  /* prints 1 2 3 4 — MISSING 5! */
for (int i = 1; i <= 5; i++) { printf("%d ", i); }  /* prints 1 2 3 4 5 — correct  */
```

## Try It

1. Write a `for` loop that prints the first 10 Fibonacci numbers (0, 1, 1, 2, 3, 5, 8, 13, 21, 34). You'll need two variables to track the previous two values.

2. Use a `switch` statement that converts a digit (1–7) to a day name. Then try passing a character `char day = '3'` — does it work? Why?

3. Write a nested loop that prints a right triangle of asterisks: row 1 has 1 star, row 2 has 2 stars, up to 5 rows. Try both `for` loops and `while` loops to see which feels more natural.

## Summary

C's control flow constructs — `if/else`, `switch`, `while`, `do-while`, `for`, `break`, and `continue` — give you complete control over the order and repetition of execution. The key insight is that C treats all integer values as boolean: 0 is false, non-zero is true. The `for` loop is the workhorse for counted repetition, `while` is for condition-based loops, and `do-while` guarantees at least one run. Always use braces even for single-statement blocks to prevent classic indentation bugs.
