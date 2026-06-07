"""
Lesson 02: Variables and Types
Module 04 — Python Foundations

Python's type system is DYNAMIC — a variable is just a name that can point
to any value of any type. The type lives with the VALUE, not the variable.
This is different from languages like Java or C# where you declare the type
of a variable and it can never change.
"""

# ─────────────────────────────────────────────────────────────────────────────
# THE FOUR FUNDAMENTAL TYPES
# ─────────────────────────────────────────────────────────────────────────────

# int — whole numbers, no size limit in Python
population = 8_100_000_000   # underscores in literals are visual separators
negative = -42
print(f"int:   {population}, type: {type(population)}")

# float — numbers with a decimal point (IEEE 754 double precision)
pi = 3.141592653589793
temperature = -273.15
scientific = 6.022e23         # 6.022 × 10^23 (Avogadro's number)
print(f"float: {pi}, type: {type(pi)}")
print(f"float: {scientific:.3e}")

# str — text, enclosed in single or double quotes (no difference)
greeting = "Hello, World!"
language = 'Python'
print(f"str:   {greeting!r}, type: {type(greeting)}")

# bool — exactly two values: True or False (note the capital letters)
is_valid = True
is_finished = False
print(f"bool:  {is_valid}, type: {type(is_valid)}")

# ─────────────────────────────────────────────────────────────────────────────
# type() — inspect the type of any value at runtime
# id()   — inspect the memory address (identity) of any object
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- type() and id() ---")
x = 42
print(f"x = {x}")
print(f"  type(x)  = {type(x)}")
print(f"  id(x)    = {id(x)}")   # some integer (memory address)

# Python interns small integers (-5 to 256) — same object for same value
a = 100
b = 100
print(f"\na = 100, b = 100")
print(f"  a is b   = {a is b}")   # True — Python reuses the same object
print(f"  a == b   = {a == b}")   # True — same value

# Large integers are NOT interned
c = 1000
d = 1000
print(f"\nc = 1000, d = 1000")
print(f"  c is d   = {c is d}")   # May be False — different objects
print(f"  c == d   = {c == d}")   # True — same value

# ─────────────────────────────────────────────────────────────────────────────
# TYPE COERCION — explicitly converting between types
#
# Python does NOT automatically coerce types in most cases (unlike JavaScript).
# You must be explicit. This prevents a whole class of bugs.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Type Coercion ---")

# int → float (safe, no data loss)
n = 7
f = float(n)
print(f"float({n}) = {f}")

# float → int (TRUNCATES — does not round)
pi_approx = 3.9
as_int = int(pi_approx)
print(f"int({pi_approx}) = {as_int}")   # 3, not 4!

# str → int / float
age_str = "25"
age_int = int(age_str)
print(f'int("25") = {age_int}')

price_str = "9.99"
price_float = float(price_str)
print(f'float("9.99") = {price_float}')

# int → str
count = 42
count_str = str(count)
print(f'str(42) = {count_str!r}')

# This would raise a ValueError — can't convert non-numeric string to int
# int("hello")   ← don't do this without a try/except

# ─────────────────────────────────────────────────────────────────────────────
# DYNAMIC TYPING IN ACTION
#
# The variable name is just a label. You can re-assign it to any type.
# This is powerful but requires discipline — changing a variable's type
# mid-program is usually a sign of confused thinking.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Dynamic Typing ---")
value = 10
print(f"value = {value}, type = {type(value).__name__}")

value = "now I'm a string"
print(f"value = {value!r}, type = {type(value).__name__}")

value = [1, 2, 3]
print(f"value = {value}, type = {type(value).__name__}")

# ─────────────────────────────────────────────────────────────────────────────
# NONE — Python's "nothing" value
#
# None is its own type (NoneType). It represents absence — not zero, not
# empty string, not False. Just "nothing here".
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- None ---")
result = None
print(f"result = {result}, type = {type(result)}")

# The idiomatic way to check for None is 'is None', not '== None'
if result is None:
    print("No result yet.")

# ─────────────────────────────────────────────────────────────────────────────
# TRUTHY AND FALSY
#
# Every Python value has a boolean interpretation. When used in an if statement,
# these values behave like False (falsy):
#   None, 0, 0.0, "", [], {}, set(), ()
# Everything else is truthy.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Truthy / Falsy ---")
for val in [None, 0, 0.0, "", [], {}, False, "hello", 42, [1]]:
    print(f"  bool({val!r:12}) = {bool(val)}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. What does int(True) return? What about int(False)? Why?
#    (Hint: in Python, bool is a subclass of int)
#
# 2. What happens when you add an int and a float?
#    Try: type(1 + 1.0)
#
# 3. Try converting a float to int using round() instead of int().
#    What's the difference between int(2.9) and round(2.9)?
# ─────────────────────────────────────────────────────────────────────────────
