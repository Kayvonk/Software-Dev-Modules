"""
Lesson 06: Functions
Module 04 — Python Foundations

A function is a named, reusable block of code. Functions let you:
  - Give a name to a concept (makes code readable)
  - Reuse logic without copy-pasting it (DRY: Don't Repeat Yourself)
  - Test a piece of logic in isolation
  - Build complex programs from small, understandable pieces

The rule of thumb: if you find yourself writing the same code twice,
that code belongs in a function.
"""

# ─────────────────────────────────────────────────────────────────────────────
# DEFINING AND CALLING FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def greet(name):
    """Return a greeting string for the given name.

    The triple-quoted string immediately after 'def' is the DOCSTRING.
    It's accessible as greet.__doc__ and shown by help(greet).
    Write docstrings for every public function you create.
    """
    return f"Hello, {name}!"

# Call the function — the parentheses are mandatory
message = greet("Alice")
print(message)

# ─────────────────────────────────────────────────────────────────────────────
# PARAMETERS AND ARGUMENTS
#
# Parameter = the variable in the function definition (what the function expects)
# Argument  = the value you pass when calling the function (the actual data)
# ─────────────────────────────────────────────────────────────────────────────

def add(a, b):
    return a + b

print(add(3, 5))          # positional arguments — matched by position
print(add(b=10, a=2))     # keyword arguments — matched by name, order doesn't matter

# ─────────────────────────────────────────────────────────────────────────────
# DEFAULT ARGUMENTS — make a parameter optional by giving it a default value
# ─────────────────────────────────────────────────────────────────────────────

def power(base, exponent=2):
    """Return base raised to exponent. Default: square the base."""
    return base ** exponent

print(power(4))        # 16   — exponent defaults to 2
print(power(4, 3))     # 64   — exponent overridden to 3

# GOTCHA: never use a mutable object (list, dict) as a default argument!
# The default is evaluated ONCE when the function is defined, not each call.
def bad_append(item, lst=[]):   # DON'T DO THIS
    lst.append(item)
    return lst

print(bad_append(1))   # [1]
print(bad_append(2))   # [1, 2] — same list object reused!

# Correct pattern: use None as sentinel, create the list inside the function
def good_append(item, lst=None):
    if lst is None:
        lst = []       # fresh list every call
    lst.append(item)
    return lst

print(good_append(1))  # [1]
print(good_append(2))  # [2]  — fresh list each time

# ─────────────────────────────────────────────────────────────────────────────
# *args — accept any number of positional arguments
# ─────────────────────────────────────────────────────────────────────────────

def total(*args):
    """Add up any number of values. *args is a tuple of all positional arguments."""
    return sum(args)

print(total(1, 2, 3))           # 6
print(total(10, 20, 30, 40))    # 100

# You can also "unpack" a list into positional arguments with *
numbers = [1, 2, 3, 4, 5]
print(total(*numbers))          # same as total(1, 2, 3, 4, 5)

# ─────────────────────────────────────────────────────────────────────────────
# **kwargs — accept any number of keyword arguments
# ─────────────────────────────────────────────────────────────────────────────

def display_info(**kwargs):
    """Print key=value pairs. **kwargs is a dict of all keyword arguments."""
    for key, value in kwargs.items():
        print(f"  {key}: {value}")

display_info(name="Alice", age=30, city="Berlin")

# Unpack a dict into keyword arguments with **
settings = {"width": 800, "height": 600, "fullscreen": False}
# display_info(**settings) would be like display_info(width=800, height=600, ...)
display_info(**settings)

# ─────────────────────────────────────────────────────────────────────────────
# TYPE HINTS — optional annotations that document expected types
#
# Python does NOT enforce these at runtime by default.
# They are documentation for humans and tools like mypy.
# ─────────────────────────────────────────────────────────────────────────────

def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Calculate Body Mass Index. Both values must be positive."""
    if height_m <= 0 or weight_kg <= 0:
        raise ValueError("Weight and height must be positive")
    return weight_kg / (height_m ** 2)

bmi = calculate_bmi(70, 1.75)
print(f"\nBMI: {bmi:.1f}")

# ─────────────────────────────────────────────────────────────────────────────
# RETURN VALUES
#
# A function without a return statement returns None implicitly.
# A function can return multiple values (as a tuple).
# ─────────────────────────────────────────────────────────────────────────────

def min_max(numbers: list[float]) -> tuple[float, float]:
    """Return both the minimum and maximum of a list."""
    return min(numbers), max(numbers)   # returns a tuple

low, high = min_max([3, 1, 4, 1, 5, 9, 2, 6])   # unpack the tuple
print(f"\nmin={low}, max={high}")

# ─────────────────────────────────────────────────────────────────────────────
# LAMBDA — anonymous (unnamed) functions for simple one-liners
#
# lambda args: expression
#
# Use lambdas for short functions that are passed as arguments elsewhere.
# For anything longer than one expression, use a regular def.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- lambda ---")

double = lambda x: x * 2
print(double(7))   # 14

# The most common use: as the 'key' argument to sort()
students = [("Alice", 85), ("Bob", 72), ("Charlie", 91)]
students.sort(key=lambda student: student[1])   # sort by score
print(students)

# Same thing with a regular function (often clearer for complex keys)
def get_score(student):
    return student[1]

students.sort(key=get_score, reverse=True)
print(students)

# ─────────────────────────────────────────────────────────────────────────────
# SCOPE — LEGB RULE
#
# When Python looks up a variable name, it searches in this order:
#   L — Local    (inside the current function)
#   E — Enclosing (in outer functions, if we're inside a nested function)
#   G — Global   (at the module level)
#   B — Built-in (Python's built-ins: len, print, range, ...)
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- LEGB Scope ---")

x = "global"   # Global scope

def outer():
    x = "enclosing"   # Enclosing scope (for inner())

    def inner():
        x = "local"   # Local scope
        print(f"inner sees:    {x}")   # "local"

    inner()
    print(f"outer sees:    {x}")       # "enclosing"

outer()
print(f"global sees:   {x}")           # "global"

# 'global' and 'nonlocal' keywords let you write to outer scopes
counter = 0

def increment():
    global counter    # without 'global', this would create a new local variable
    counter += 1

increment()
increment()
print(f"\ncounter = {counter}")   # 2

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a function clamp(value, min_val, max_val) that returns value
#    constrained to the range [min_val, max_val].
#    clamp(15, 0, 10) → 10, clamp(-5, 0, 10) → 0, clamp(7, 0, 10) → 7
#
# 2. Write a function flatten(*lists) that takes any number of lists and
#    returns a single flat list with all items.
#    flatten([1,2], [3,4], [5]) → [1, 2, 3, 4, 5]
#
# 3. Implement memoize(func) — a function that takes another function
#    and returns a version that caches its results.
#    (This is a simple version of what @functools.lru_cache does.)
# ─────────────────────────────────────────────────────────────────────────────
