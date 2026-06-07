# Setup and Hello, World!

## What You'll Learn
- How to install GCC and set up a C development environment
- The anatomy of a minimal C program
- How to compile and run C code from the terminal
- What preprocessor directives, `main()`, and `return 0` actually mean
- How to use `printf` with format specifiers

## Explanation

Before you write a single line of C, you need a compiler. Unlike Python (which is interpreted), C code must be translated into machine code before it can run. That translation is done by the compiler — and the industry standard is GCC (GNU Compiler Collection). On Linux/macOS, install it with your package manager (`sudo apt install gcc` or `xcode-select --install`). On Windows, install MSYS2 or use WSL.

A C program is a collection of functions, and every program must have exactly one function named `main`. When you run a compiled C binary, the operating system calls `main()` and starts executing from the top. Think of `main` as the front door of your house — the operating system knocks on the front door, and your program answers. Every room of logic inside the house is reached by walking through that front door.

`printf` (print formatted) is your primary tool for output. It lives in the standard I/O library (`stdio.h`), which you must explicitly include at the top of your file. This is different from Python where `print` is always available — in C, you only get what you explicitly ask for. That philosophy — explicit over implicit — runs through the entire language.

## Key Concepts

```c
/* Minimal valid C program */
#include <stdio.h>    /* Include the standard I/O header */

int main(void)        /* Entry point; returns int to the OS */
{
    printf("Hello, World!\n");   /* \n = newline character */
    return 0;         /* 0 = success; non-zero = error */
}
```

```bash
# Compile (creates an executable called 'main')
gcc -Wall -Wextra -std=c17 -o main main.c

# Run
./main

# Compile flags explained:
# -Wall        Enable all common warnings
# -Wextra      Enable extra warnings
# -std=c17     Use the C17 standard (latest stable)
# -o main      Name the output file 'main'
```

```c
/* printf format specifiers */
int    x = 42;
double y = 3.14;
char   c = 'A';
char   s[] = "hello";

printf("%d\n",   x);      /* decimal integer     → 42      */
printf("%.2f\n", y);      /* float, 2 decimals   → 3.14    */
printf("%c\n",   c);      /* single character    → A       */
printf("%s\n",   s);      /* string              → hello   */
printf("%p\n",   &x);     /* memory address      → 0x7fff… */
printf("%zu\n",  sizeof(int)); /* size in bytes  → 4       */
```

```makefile
# Using the provided Makefile:
make        # builds the program
make clean  # removes the compiled binary
```

## Common Mistakes

**Mistake 1: Forgetting `#include <stdio.h>`**
If you call `printf` without including `stdio.h`, the compiler may produce a warning or error like `implicit declaration of function 'printf'`. In C, you must explicitly declare (or include the declaration of) every function you use before you call it. Always include the appropriate headers.

```c
/* WRONG — missing include */
int main(void) {
    printf("Hello\n");   /* Error: implicit declaration of 'printf' */
    return 0;
}

/* CORRECT */
#include <stdio.h>
int main(void) {
    printf("Hello\n");   /* Fine — printf is declared in stdio.h */
    return 0;
}
```

**Mistake 2: Forgetting the newline `\n` in `printf`**
Without `\n`, your output won't end with a newline. The next shell prompt will appear on the same line as your output, which looks messy and can confuse scripts that parse your program's output. Always end output lines with `\n`.

```c
printf("Hello");    /* Output: Hello$ (prompt on same line) */
printf("Hello\n");  /* Output: Hello  (then newline, then prompt) */
```

**Mistake 3: Using the wrong format specifier**
Each data type has its own format specifier. Mixing them causes undefined behavior — the program may print garbage or crash.

```c
int x = 42;
printf("%f\n", x);   /* WRONG: %f expects a double, got an int */
printf("%d\n", x);   /* CORRECT */
```

## Try It

1. Add a variable `char name[] = "YourName";` and print a greeting using `%s`. Then print the size of the name array using `sizeof(name)` with `%zu`. Does the size match what you expect?

2. Print the memory address of three different variables using `%p`. Are the addresses close together or far apart? What does that tell you about where they're stored?

3. Modify the `Makefile` to add a second target called `run` that compiles *and* runs the program in one step: `make run`. Hint: targets can depend on other targets.

## Summary

Every C program starts at `main()`, uses `#include` to pull in library declarations, and must be compiled before it can run. `printf` is your workhorse for output, with format specifiers (`%d`, `%f`, `%s`, etc.) mapping to specific data types. Returning `0` from `main` signals success to the operating system. These fundamentals underpin every C program you'll ever write.
