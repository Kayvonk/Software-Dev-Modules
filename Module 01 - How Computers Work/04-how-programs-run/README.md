# How Programs Run

## What You'll Learn

- What source code, compilation, and interpretation mean
- The journey from human-readable code to machine instructions
- The difference between compiled and interpreted languages
- What happens in memory when a program starts
- How the call stack and heap work

---

## Explanation

When you write a line of code like `print("Hello, world!")`, the computer doesn't understand those English words. CPUs only execute **machine code** — raw binary instructions specific to their architecture (x86, ARM, etc.). The journey from your source code to running machine instructions is one of the most important things to understand as a developer.

There are two primary paths: **compilation** and **interpretation**. A **compiler** reads your entire source file, analyzes it, and translates it into a machine code binary all at once. The result is an executable file (`.exe` on Windows, no extension on Linux/macOS). When you run it, the OS loads the binary directly and the CPU executes it at full speed. Languages like C, C++, Go, and Rust are compiled. A compiled program runs fast because no translation is happening at runtime — it's already in the CPU's native language.

An **interpreter** takes a different approach: it reads your source code line by line at runtime and executes each statement immediately, translating on the fly. Python, JavaScript (in some contexts), and Ruby are interpreted. This makes them more flexible — you can test code interactively without a compilation step — but the interpreter itself adds overhead, making interpreted languages generally slower than compiled ones. Many modern languages use a hybrid approach: Java and C# compile to an intermediate **bytecode** that runs on a **virtual machine (VM)**, getting some benefits of both worlds.

Once a program starts running, the OS gives it a section of RAM organized into distinct regions. The **stack** is a fast, automatically managed region used for function calls — each time you call a function, a "stack frame" is pushed onto it containing the function's local variables and a return address. When the function returns, its frame is popped off. The **heap** is a larger, manually managed region used for data that needs to outlive a single function call — this is where objects and dynamic allocations live. In languages like Python and JavaScript, a **garbage collector** automatically frees heap memory that's no longer referenced. In C, the programmer manages it manually.

---

## Key Concepts

### From Source Code to Execution

**Compiled Path (e.g., C):**
```
Source Code (.c)
      ↓ Compiler (gcc, clang)
  Assembly (.s)
      ↓ Assembler
  Object Code (.o)
      ↓ Linker (+ libraries)
  Executable Binary
      ↓ OS loads into RAM
  Machine Code running on CPU
```

**Interpreted Path (e.g., Python):**
```
Source Code (.py)
      ↓ Python interpreter reads line by line
  Bytecode (compiled to .pyc internally)
      ↓ Python Virtual Machine (CPython)
  Machine instructions on CPU
```

**Hybrid Path (e.g., Java):**
```
Source Code (.java)
      ↓ javac compiler
  Bytecode (.class)
      ↓ JVM (Just-In-Time compiler)
  Native machine code on CPU
```

### Memory Layout of a Running Program

```
High addresses
┌──────────────────────┐
│       Stack          │  ← grows downward
│   (function frames,  │
│    local variables)  │
│          ↓           │
├──────────────────────┤
│      (free space)    │
│          ↑           │
├──────────────────────┤
│        Heap          │  ← grows upward
│   (dynamic objects,  │
│    malloc/new/etc.)  │
├──────────────────────┤
│    Global / Static   │  ← fixed size, set at compile time
├──────────────────────┤
│    Program Code      │  ← read-only machine instructions
│      (Text)          │
Low addresses
└──────────────────────┘
```

### The Call Stack in Action

```python
def greet(name):
    message = "Hello, " + name   # stack frame for greet()
    return message

def main():
    result = greet("Alice")      # stack frame for main()
    print(result)

main()
```

```
When main() calls greet("Alice"):

Stack (top = active frame):
┌──────────────────────┐
│  greet()             │  ← current frame
│  name = "Alice"      │
│  message = "Hello, Alice" │
│  return address →    │  → back to main()
├──────────────────────┤
│  main()              │
│  result = ???        │
└──────────────────────┘

When greet() returns:
┌──────────────────────┐
│  main()              │  ← current frame
│  result = "Hello, Alice" │
└──────────────────────┘
```

### Compiled vs. Interpreted vs. JIT

| Property | Compiled (C/Go) | Interpreted (Python) | JIT (Java/JS) |
|---|---|---|---|
| Speed | Fastest | Slower | Near-compiled |
| Distribution | Binary exe | Source + runtime | Bytecode + JVM |
| Dev feedback loop | Slower (must compile) | Instant | Medium |
| Portability | Platform-specific binary | Any machine with interpreter | Any machine with JVM |
| Error detection | At compile time | At runtime | Mix |

### What Happens When You Run a Program

```
1. You type: python3 hello.py  (or run ./hello)
2. The OS locates the file on disk
3. The OS creates a new process with a PID
4. The OS allocates memory regions (stack, heap, text, data)
5. The program's code is loaded into the text segment
6. The OS sets the CPU's instruction pointer to the entry point
7. The CPU begins executing instructions
8. When the program exits (or crashes), the OS reclaims memory
```

---

## Try It

### Exercise 1 — Observe the Difference: Compile vs. Interpret

**Step 1:** Write a tiny C program and compile it:

```c
// hello.c
#include <stdio.h>
int main() {
    printf("Hello from C!\n");
    return 0;
}
```

Compile and run:
```bash
gcc hello.c -o hello
./hello
ls -lh hello          # See the binary file size
file hello            # See what type of file it is
```

**Step 2:** Write an equivalent Python script:

```python
# hello.py
print("Hello from Python!")
```

Run it:
```bash
python3 hello.py
file hello.py         # Compare file types
```

Notice that `hello` (compiled) is a standalone binary the OS can run directly. `hello.py` is plain text — it needs Python to run it.

---

### Exercise 2 — Watch the Call Stack with a Recursive Function

Run this Python code and observe the stack overflow error:

```python
# stack_demo.py
import sys

def countdown(n):
    print(f"Level {n}, stack depth: {len(sys._current_frames())}")
    countdown(n - 1)   # recursive call — no base case!

countdown(1)
```

Python will crash with `RecursionError: maximum recursion depth exceeded`. This happens because each call to `countdown()` pushes a new frame onto the stack, and the stack has a finite size. Now fix it with a base case:

```python
def countdown(n):
    if n <= 0:
        print("Done!")
        return
    print(f"Counting down: {n}")
    countdown(n - 1)

countdown(5)
```

---

### Exercise 3 — Inspect a Running Process's Memory

On Linux or macOS, you can look at a process's memory map:

```bash
# Run Python in background, then inspect it
python3 -c "import time; time.sleep(60)" &
PID=$!
echo "PID is $PID"

# View memory regions (Linux)
cat /proc/$PID/maps | head -30

# Or use pmap
pmap $PID
```

You'll see regions labeled:
- `r-xp` — executable code (text segment)
- `rw-p` — read/write data (stack and heap)
- `r--p` — read-only data

Kill the process when done: `kill $PID`

---

## Summary

Programs travel from human-readable source code to machine instructions through either compilation (translating the whole program upfront) or interpretation (translating on the fly at runtime). Once running, a program's memory is organized into the text segment (code), data/BSS (globals), heap (dynamic allocations), and stack (function call frames). Understanding this journey helps you write better code, debug crashes, and reason about performance at a fundamental level.
