# Setup and Your First Program

## What You'll Learn

- How to install Python and verify it works
- The difference between running a script and using the interactive REPL
- What a variable is and how to assign one
- How to print output to the terminal

---

## Explanation

### Installing Python

1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download the latest Python 3.x release for your operating system
3. **Windows:** Check "Add Python to PATH" during installation — this is critical
4. **macOS/Linux:** Python 3 is often pre-installed; check with `python3 --version`

Verify your installation:

```bash
python --version
# Python 3.12.x
```

If `python` still points to Python 2 (common on macOS), use `python3` instead.

### Running a Script

A Python script is just a text file ending in `.py`. To run it:

```bash
python main.py
```

Python reads the file from top to bottom and executes each statement in order. When the last line runs, the program exits.

### The Interactive REPL

REPL stands for **Read–Evaluate–Print Loop**. Launch it by typing `python` (no filename):

```
$ python
>>> 2 + 2
4
>>> name = "Alice"
>>> print(f"Hello, {name}!")
Hello, Alice!
>>> exit()
```

The REPL is your laboratory. Any time you want to test a small idea — try it in the REPL first. Professional developers use it constantly.

---

## Key Concepts

### Variables

A variable is a name that refers to a value. Think of it as a label on a box:

```python
age = 25          # the label 'age' points to the integer 25
name = "Alice"    # the label 'name' points to the string "Alice"
pi = 3.14159      # the label 'pi' points to a float
```

In Python, variables don't have a fixed type. You can reassign them to a completely different kind of value at any time (this is called dynamic typing).

### Printing Output

```python
print("Hello")                  # prints a string
print(42)                       # prints a number
print(f"My name is {name}")     # f-string: embed variables inside strings
```

### Basic Arithmetic

```python
5 + 3    # 8    — addition
5 - 3    # 2    — subtraction
5 * 3    # 15   — multiplication
5 / 3    # 1.666... — true division (always float)
5 // 3   # 1    — floor division (drops the remainder)
5 % 3    # 2    — modulo (just the remainder)
2 ** 10  # 1024 — exponentiation
```

### Comments

```python
# This is a comment — Python ignores everything after the #
# Use comments to explain WHY, not WHAT (the code shows the what)
```

---

## Try It

1. Run the script: `python main.py`
2. Open the REPL (`python`) and experiment:
   - Type `import this` and read the Zen of Python
   - Try `help(print)` to see the built-in documentation for `print`
   - Try `2 ** 100` — Python handles arbitrarily large integers natively

---

## Summary

- Install Python from python.org; verify with `python --version`
- Run scripts with `python filename.py`; experiment live in the REPL with `python`
- Variables are names that point to values; Python figures out the type automatically
- `print()` sends output to the terminal; f-strings embed variable values inside strings
