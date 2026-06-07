"""
Lesson 04: Control Flow
Module 04 — Python Foundations

Programs need to make decisions. Control flow statements let your code
take different paths depending on conditions. Without them, every program
would be a straight line from start to finish — not very useful.
"""

# ─────────────────────────────────────────────────────────────────────────────
# IF / ELIF / ELSE — the basic decision
#
# Python uses INDENTATION (4 spaces by convention) to define blocks.
# There are no braces {} like in C, Java, or JavaScript.
# This means indentation is meaningful — misaligned code breaks things.
# ─────────────────────────────────────────────────────────────────────────────

print("--- if / elif / else ---")

temperature = 22   # Celsius

if temperature < 0:
    condition = "freezing"
elif temperature < 10:
    condition = "cold"
elif temperature < 20:
    condition = "cool"
elif temperature < 30:
    condition = "comfortable"
else:
    condition = "hot"

# Only ONE branch executes — Python checks each condition in order and
# stops at the first one that's True.
print(f"{temperature}°C is {condition}")

# ─────────────────────────────────────────────────────────────────────────────
# COMPARISON OPERATORS
# == (equal)   != (not equal)   < > <= >=
# is / is not  — identity (same object in memory, not just same value)
# in / not in  — membership
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Comparison Operators ---")
x = 5

# == checks VALUE equality; 'is' checks if two names point to the SAME object
a = [1, 2, 3]
b = [1, 2, 3]
c = a

print(f"a == b: {a == b}")   # True  — same values
print(f"a is b: {a is b}")   # False — different objects in memory
print(f"a is c: {a is c}")   # True  — c is just another name for a

# Use == for values; use 'is' only for None, True, False
print(f"x is None: {x is None}")    # False
print(f"x is not None: {x is not None}")  # True

# in — membership test
colours = ["red", "green", "blue"]
print(f"'red' in colours: {'red' in colours}")
print(f"'yellow' in colours: {'yellow' in colours}")

# ─────────────────────────────────────────────────────────────────────────────
# TRUTHY AND FALSY — what counts as True in a condition?
#
# Falsy: None, 0, 0.0, "", [], {}, set(), ()
# Everything else: truthy
#
# This lets you write concise, readable conditions without explicit == checks.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Truthy / Falsy in conditions ---")

name = ""
if name:
    print(f"Hello, {name}!")
else:
    print("No name provided.")   # empty string is falsy

items = [1, 2, 3]
if items:
    print(f"Processing {len(items)} items...")   # non-empty list is truthy

# ─────────────────────────────────────────────────────────────────────────────
# LOGICAL OPERATORS — combining conditions
#
# and, or, not  (lowercase — NOT &&, ||, ! like in C/JavaScript)
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Logical Operators ---")
age = 25
has_ticket = True
is_vip = False

# and: both must be True
if age >= 18 and has_ticket:
    print("Entry allowed.")

# or: at least one must be True
if has_ticket or is_vip:
    print("Can attend the event.")

# not: flips True/False
if not is_vip:
    print("Not a VIP, but still welcome.")

# ─────────────────────────────────────────────────────────────────────────────
# SHORT-CIRCUIT EVALUATION
#
# 'and' stops as soon as it finds a False value (no point continuing).
# 'or'  stops as soon as it finds a True  value.
# This matters because the right side may not be evaluated at all.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Short-Circuit Evaluation ---")

def expensive_check():
    print("  (expensive_check called)")
    return True

user = None
# Without short-circuit, user.name would crash if user is None.
# With 'and', if 'user is not None' is False, Python doesn't evaluate the right side.
if user is not None and expensive_check():
    print("user has a name")
else:
    print("user is None — short-circuit prevented the crash")

# 'or' as a default value (classic Python pattern)
stored_name = None
display_name = stored_name or "Anonymous"   # if stored_name is falsy, use "Anonymous"
print(f"display_name: {display_name}")

# ─────────────────────────────────────────────────────────────────────────────
# MATCH / CASE — Python 3.10+ structural pattern matching
#
# Like switch/case in other languages, but far more powerful.
# It can match values, types, structures, and patterns simultaneously.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- match / case (Python 3.10+) ---")

def http_status(code: int) -> str:
    match code:
        case 200:
            return "OK"
        case 201:
            return "Created"
        case 400:
            return "Bad Request"
        case 401 | 403:         # OR pattern: 401 or 403
            return "Auth error"
        case 404:
            return "Not Found"
        case 500 | 502 | 503:
            return "Server error"
        case _:                 # _ is the wildcard — matches anything else
            return "Unknown"

for code in [200, 201, 401, 404, 500, 418]:
    print(f"  HTTP {code}: {http_status(code)}")

# match also works with data types and structures — much richer than a simple switch
def describe_point(point: tuple) -> str:
    match point:
        case (0, 0):
            return "origin"
        case (x, 0):
            return f"on the x-axis at x={x}"
        case (0, y):
            return f"on the y-axis at y={y}"
        case (x, y):
            return f"at ({x}, {y})"

for p in [(0, 0), (3, 0), (0, -5), (3, 4)]:
    print(f"  {p} → {describe_point(p)}")

# ─────────────────────────────────────────────────────────────────────────────
# CONDITIONAL EXPRESSION (ternary) — one-liner if/else
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Conditional Expression ---")
score = 72
grade = "Pass" if score >= 50 else "Fail"
print(f"Score {score}: {grade}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a function fizzbuzz(n) that returns "Fizz" if n is divisible by 3,
#    "Buzz" if divisible by 5, "FizzBuzz" if divisible by both, else the number.
#    Use if/elif/else and the modulo operator %.
#
# 2. Rewrite fizzbuzz using match/case. Can you do it cleanly?
#    Hint: match (n % 3, n % 5): case (0, 0): ...
#
# 3. What is the result of:  [] or "default"  ?
#    What about:  [] and "default"  ?
#    Explain WHY based on short-circuit rules.
# ─────────────────────────────────────────────────────────────────────────────
