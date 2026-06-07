"""
Lesson 09: File I/O and Exceptions
Module 04 — Python Foundations

Files outlive programs. Writing to a file lets your program's results
persist — databases, logs, configs, exports — everything stored is a file.

Exceptions are how Python handles the unexpected: file not found, bad input,
network timeout, division by zero. Instead of crashing, your program can
detect the problem, report it clearly, and recover if possible.
"""

from pathlib import Path
import json

# ─────────────────────────────────────────────────────────────────────────────
# WRITING FILES — open() and the with statement
#
# Always use 'with'. It guarantees the file is closed even if an error occurs.
# Without 'with', you risk leaving the file open (resource leak).
# ─────────────────────────────────────────────────────────────────────────────

print("--- Writing a file ---")

# __file__ is this script's path; .parent is its containing directory
here = Path(__file__).parent
output_path = here / "output.txt"

# Mode 'w' — write mode: creates or OVERWRITES the file
with open(output_path, "w", encoding="utf-8") as f:
    f.write("Line 1: Hello, files!\n")
    f.write("Line 2: Python makes file I/O easy.\n")
    f.writelines(["Line 3\n", "Line 4\n", "Line 5\n"])

print(f"Wrote to {output_path.name}")

# Mode 'a' — append mode: adds to the file without erasing it
with open(output_path, "a", encoding="utf-8") as f:
    f.write("Line 6: Appended later.\n")

# ─────────────────────────────────────────────────────────────────────────────
# READING FILES
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Reading a file ---")

# read() — reads the entire file as one string
with open(output_path, "r", encoding="utf-8") as f:
    content = f.read()
print(f"Entire file:\n{content}")

# readlines() — reads all lines into a list (newlines included)
with open(output_path, "r", encoding="utf-8") as f:
    lines = f.readlines()
print(f"Line count: {len(lines)}")
print(f"First line: {lines[0].rstrip()!r}")   # rstrip() removes the \n

# Iterating line by line — most memory-efficient for large files
print("\nLine-by-line:")
with open(output_path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f, start=1):
        print(f"  {i}: {line.rstrip()}")

# ─────────────────────────────────────────────────────────────────────────────
# READING THE DATA FILE — process our sample names
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Reading data.txt ---")
data_path = here / "data.txt"

names = []
with open(data_path, "r", encoding="utf-8") as f:
    for line in f:
        name = line.strip()
        if name:   # skip blank lines
            names.append(name)

print(f"Loaded {len(names)} names:")
for name in names:
    print(f"  {name}")

# ─────────────────────────────────────────────────────────────────────────────
# PATHLIB — modern, object-oriented path handling
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- pathlib ---")

# Path.read_text() / write_text() — convenient one-liners
text = data_path.read_text(encoding="utf-8")
print(f"Read {len(text)} characters via pathlib")

# Write a new file
new_path = here / "names_upper.txt"
upper_text = "\n".join(name.upper() for name in names)
new_path.write_text(upper_text, encoding="utf-8")
print(f"Wrote {new_path.name}")

# List files in a directory
print("\nFiles in this lesson directory:")
for p in sorted(here.iterdir()):
    print(f"  {p.name} ({p.stat().st_size} bytes)")

# ─────────────────────────────────────────────────────────────────────────────
# EXCEPTIONS — handling errors gracefully
#
# An exception is an object that represents an error. Python raises an
# exception when something goes wrong; your code can catch it with try/except.
#
# Without exceptions:  the program crashes with a traceback.
# With exceptions:     the program can report the problem and keep running.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Exceptions ---")

# Basic try/except
def safe_divide(a: float, b: float) -> float | None:
    """Divide a by b, returning None if b is zero."""
    try:
        return a / b
    except ZeroDivisionError:
        print("  Cannot divide by zero!")
        return None

print(safe_divide(10, 2))     # 5.0
print(safe_divide(10, 0))     # prints warning, returns None

# Multiple except clauses — catch different errors differently
def read_integer(text: str) -> int | None:
    """Parse text as an integer, returning None on failure."""
    try:
        return int(text)
    except ValueError:
        print(f"  '{text}' is not a valid integer")
        return None
    except TypeError:
        print(f"  Expected a string, got {type(text).__name__}")
        return None

print(read_integer("42"))     # 42
print(read_integer("abc"))    # None (with message)
print(read_integer(None))     # None (with message)

# else — runs only if NO exception was raised
# finally — runs ALWAYS, exception or not (perfect for cleanup)

def open_file_demo(filepath: Path) -> None:
    """Demonstrate try/except/else/finally."""
    try:
        f = open(filepath, "r")
        content = f.read()
    except FileNotFoundError:
        print(f"  File not found: {filepath}")
    except PermissionError:
        print(f"  Permission denied: {filepath}")
    else:
        # Only executes if try succeeded without exception
        print(f"  Read {len(content)} characters successfully")
        f.close()
    finally:
        # ALWAYS executes — use for cleanup (close connections, release locks)
        print("  open_file_demo completed (finally block)")

open_file_demo(data_path)           # exists
open_file_demo(here / "missing.txt") # doesn't exist

# ─────────────────────────────────────────────────────────────────────────────
# RAISING EXCEPTIONS
#
# You can raise exceptions yourself to signal that something is wrong.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Raising Exceptions ---")

def set_age(age: int) -> None:
    """Set a person's age, raising ValueError if invalid."""
    if not isinstance(age, int):
        raise TypeError(f"Age must be an int, not {type(age).__name__}")
    if age < 0 or age > 150:
        raise ValueError(f"Age {age} is not plausible (expected 0–150)")
    print(f"  Age set to {age}")

try:
    set_age(25)
    set_age(-5)
except ValueError as e:
    print(f"  Caught ValueError: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM EXCEPTIONS — subclass Exception for domain-specific errors
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Custom Exceptions ---")

class InsufficientFundsError(Exception):
    """Raised when a bank account doesn't have enough money."""
    def __init__(self, amount: float, balance: float) -> None:
        self.amount = amount
        self.balance = balance
        super().__init__(f"Cannot withdraw ${amount:.2f}: balance is ${balance:.2f}")


class BankAccount:
    def __init__(self, balance: float = 0.0) -> None:
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(amount, self.balance)   # our custom exception
        self.balance -= amount


account = BankAccount(100.0)
account.deposit(50)
print(f"  Balance: ${account.balance:.2f}")

try:
    account.withdraw(200)   # more than the balance
except InsufficientFundsError as e:
    print(f"  Caught: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# JSON FILES — a common file format for structured data
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- JSON file I/O ---")

data = {
    "names": names[:3],
    "count": len(names),
    "metadata": {"source": "data.txt", "encoding": "utf-8"}
}

json_path = here / "data.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
print(f"Wrote {json_path.name}")

with open(json_path, "r", encoding="utf-8") as f:
    loaded = json.load(f)
print(f"Loaded JSON: count={loaded['count']}, first name={loaded['names'][0]}")

# Cleanup — remove files we created
for path in [output_path, new_path, json_path]:
    if path.exists():
        path.unlink()   # delete the file
        print(f"Cleaned up {path.name}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a function read_csv(filepath) that reads a simple CSV file
#    (no header, comma-separated) and returns a list of tuples.
#    Handle FileNotFoundError and return an empty list.
#
# 2. Write a function count_words_in_file(filepath) that counts total words
#    across all lines. Handle any file errors gracefully.
#
# 3. Create a custom exception InvalidEmailError. Write a function
#    validate_email(email) that raises it if the email doesn't contain '@'.
# ─────────────────────────────────────────────────────────────────────────────
