/*
 * Lesson 02: Setup and Hello, World!
 * Module 07 — C Fundamentals
 *
 * This is your first C program. Let's understand every single character.
 *
 * HOW TO COMPILE AND RUN:
 *   gcc -Wall -Wextra -std=c17 -o main main.c
 *   ./main
 *   (or simply: make && ./main)
 */

/* -----------------------------------------------------------------------
 * #include <stdio.h>
 *
 * This is a preprocessor directive. Before your code is compiled, the C
 * preprocessor reads all lines starting with '#' and acts on them.
 *
 * #include <stdio.h> tells the preprocessor: "Copy the contents of the
 * standard I/O header file into this file right here."
 *
 * stdio.h declares functions like printf(), scanf(), fgets(), etc.
 * Without this line, the compiler wouldn't know what printf is.
 *
 * Angle brackets <> mean: look for this file in the system's standard
 * include directories (e.g., /usr/include on Linux).
 * Quotes "" mean: look in the current directory first, then system dirs.
 * ----------------------------------------------------------------------- */
#include <stdio.h>

/* -----------------------------------------------------------------------
 * int main(void)
 *
 * Every C program must have exactly one function called 'main'. This is
 * the entry point — where execution begins.
 *
 * 'int' is the return type. main() returns an integer to the operating
 * system when the program finishes. By convention:
 *   - Return 0 means "success, everything went fine"
 *   - Return non-zero means "something went wrong" (error codes)
 *
 * 'void' inside the parentheses means this function takes no arguments.
 * You can also write: int main(int argc, char *argv[])
 * to accept command-line arguments — we'll cover that later.
 * ----------------------------------------------------------------------- */
int main(void)
{
    /* -------------------------------------------------------------------
     * printf() — "print formatted"
     *
     * printf is a function defined in stdio.h that writes text to the
     * terminal (standard output).
     *
     * "\n" is an escape sequence — a backslash followed by a letter
     * that represents a special character. \n means "newline" (move to
     * the next line). Without it, the next shell prompt would appear on
     * the same line as your output.
     *
     * Other common escape sequences:
     *   \t  — tab
     *   \\  — a literal backslash
     *   \"  — a literal double-quote inside a string
     *   \0  — null terminator (the character with value 0)
     * ------------------------------------------------------------------- */
    printf("Hello, World!\n");

    /* -------------------------------------------------------------------
     * Let's print a few more things to demonstrate printf's power.
     * printf uses "format specifiers" — placeholders that get replaced
     * with actual values:
     *
     *   %d  — decimal integer (int)
     *   %f  — floating-point number (double/float)
     *   %s  — string (char array)
     *   %c  — single character
     *   %p  — pointer address (memory address in hex)
     * ------------------------------------------------------------------- */

    int my_age = 25;
    double pi = 3.14159;
    char first_letter = 'C';

    printf("I am %d years old.\n", my_age);
    printf("Pi is approximately %.2f\n", pi);   /* %.2f = 2 decimal places */
    printf("This language is called %c.\n", first_letter);

    /* -------------------------------------------------------------------
     * Let's show where these variables live in memory.
     * Every variable is stored at a memory address.
     * The & operator means "address of" — it gives you the memory
     * location of a variable.
     *
     * Think of memory like a long street with numbered houses.
     * Each variable is a house. The address is the house number.
     * %p prints that house number in hexadecimal.
     * ------------------------------------------------------------------- */
    printf("\nMemory addresses of our variables:\n");
    printf("my_age    lives at address: %p\n", (void *)&my_age);
    printf("pi        lives at address: %p\n", (void *)&pi);
    printf("first_letter lives at address: %p\n", (void *)&first_letter);

    /* -------------------------------------------------------------------
     * WHY does memory address matter?
     *
     * Notice the addresses are very close to each other — they're all on
     * the STACK. The stack is a region of memory that grows/shrinks as
     * functions are called and return. It's fast and automatic.
     *
     * Later we'll see the HEAP — memory you request manually with malloc().
     * Heap addresses look very different from stack addresses.
     * ------------------------------------------------------------------- */

    /* -------------------------------------------------------------------
     * return 0;
     *
     * We promised the operating system an int. We return 0 to signal
     * that the program completed successfully.
     *
     * If you forget this in older C standards, the behavior is undefined.
     * In C99 and later, reaching the end of main() without return
     * implicitly returns 0 — but it's good practice to be explicit.
     * ------------------------------------------------------------------- */
    return 0;
}

/*
 * Exercise:
 * 1. Add a variable for your name (as a string: char name[] = "Alice";)
 *    and print it using printf with the %s format specifier.
 *
 * 2. Print the SIZE of each variable using sizeof():
 *    printf("Size of int: %zu bytes\n", sizeof(int));
 *    printf("Size of double: %zu bytes\n", sizeof(double));
 *    (%zu is the format specifier for size_t, the type sizeof returns)
 *    What do you notice? Why does a double take more bytes than an int?
 *
 * 3. Deliberately remove the \n from one of the printf calls and
 *    recompile. What happens to the output? Why?
 *
 * 4. Try returning 1 instead of 0, then run:
 *    ./main; echo "Exit code: $?"
 *    What does $? show you?
 */
