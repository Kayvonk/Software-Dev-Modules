# File I/O and Exceptions

## What You'll Learn

- Reading and writing files with `open()` and the `with` statement
- Text vs binary modes, encoding, line-by-line reading
- The `pathlib.Path` approach to file operations
- `try / except / else / finally` for handling errors
- How to raise exceptions and create custom exception classes

---

## Explanation

### Why Files Matter

Variables exist only while the program runs. Files let your program's results **persist** across runs — settings, user data, logs, exported reports. Understanding file I/O is essential for almost any real application.

### Why Exceptions Matter

Anything that touches the outside world (files, network, user input) can fail. The file might not exist. The network might be down. The user might type text where a number was expected. Exceptions give you a structured way to handle failure without crashing.

---

## Key Concepts

### open() and the with Statement

```python
# Always use 'with' — it closes the file automatically, even on error
with open("data.txt", "r", encoding="utf-8") as f:
    content = f.read()       # read entire file as a string
```

Without `with`, you'd need to call `f.close()` manually — and if an exception occurs before that line, the file stays open (a resource leak).

**File modes:**

| Mode | Meaning                                          |
|------|--------------------------------------------------|
| `r`  | Read (default); file must exist                  |
| `w`  | Write; creates or **overwrites** the file        |
| `a`  | Append; creates if missing, adds to existing     |
| `x`  | Exclusive create; fails if file already exists   |
| `rb` | Read binary (images, compressed files, etc.)     |

Always specify `encoding="utf-8"` for text files — the default varies by platform.

### Reading Patterns

```python
# Read everything at once
with open("file.txt") as f:
    text = f.read()           # one big string

# Read all lines into a list
with open("file.txt") as f:
    lines = f.readlines()     # list of strings, each ending in \n

# Read line by line — most memory-efficient for large files
with open("file.txt") as f:
    for line in f:
        process(line.strip())  # strip() removes the trailing \n
```

### Writing

```python
with open("output.txt", "w", encoding="utf-8") as f:
    f.write("Hello\n")
    f.writelines(["Line 2\n", "Line 3\n"])
```

### pathlib.Path — Modern Path Handling

```python
from pathlib import Path

p = Path("data") / "input.txt"    # / operator joins paths
p.exists()                          # True or False
p.read_text(encoding="utf-8")       # shortcut for open+read
p.write_text("content", encoding="utf-8")
p.parent                            # the containing directory
p.suffix                            # ".txt"
p.stem                              # "input"

for file in Path(".").iterdir():    # list directory contents
    print(file.name)
```

### try / except / else / finally

```python
try:
    result = int(user_input)        # code that might fail
except ValueError:
    print("Not a valid number")     # handle one specific error
except (TypeError, KeyError) as e:
    print(f"Other error: {e}")      # handle multiple errors
else:
    print(f"Got: {result}")         # runs only if NO exception occurred
finally:
    print("This always runs")       # cleanup: close connections, etc.
```

**Exception hierarchy (common ones):**

```
Exception
├── ValueError      — wrong value type (e.g., int("abc"))
├── TypeError       — wrong type (e.g., "a" + 1)
├── KeyError        — dict key not found
├── IndexError      — list index out of range
├── FileNotFoundError — file doesn't exist
├── PermissionError — no permission to read/write
├── ZeroDivisionError — division by zero
└── AttributeError  — object has no such attribute
```

### Raising Exceptions

```python
def withdraw(amount, balance):
    if amount > balance:
        raise ValueError(f"Insufficient funds: need {amount}, have {balance}")
```

### Custom Exceptions

```python
class InsufficientFundsError(Exception):
    """Raised when an account has insufficient funds."""
    def __init__(self, amount, balance):
        super().__init__(f"Cannot withdraw {amount}: balance is {balance}")
        self.amount = amount
        self.balance = balance

# Usage
try:
    account.withdraw(500)
except InsufficientFundsError as e:
    print(e)
    print(f"You were short by {e.amount - e.balance}")
```

Custom exceptions make error handling more precise and self-documenting.

---

## Try It

```bash
python main.py
```

The script reads `data.txt`, writes several output files, demonstrates exceptions, and cleans up after itself.

---

## Summary

- Always use `with open(...)` — it guarantees the file is closed, even on error
- Modes: `r` (read), `w` (write/overwrite), `a` (append), `rb`/`wb` (binary)
- Always specify `encoding="utf-8"` for text files
- `pathlib.Path` is the modern, clean way to work with file paths
- `try/except` catches specific exceptions; `finally` always runs (great for cleanup)
- `raise SomeError("message")` signals that something is wrong
- Create custom exceptions by subclassing `Exception` — gives callers precise control
