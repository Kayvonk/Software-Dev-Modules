"""
Lesson 03: Strings and Formatting
Module 04 — Python Foundations

Strings are everywhere — user input, file contents, network data, UI text.
Understanding them deeply makes you a significantly more effective programmer.

A string is an IMMUTABLE sequence of Unicode characters.
"Immutable" means once created, you cannot change individual characters.
Operations that "modify" a string always return a NEW string.
"""

# ─────────────────────────────────────────────────────────────────────────────
# CREATING STRINGS
# ─────────────────────────────────────────────────────────────────────────────

single = 'single quotes'
double = "double quotes"         # no practical difference
multiline = """This spans
multiple
lines."""
raw = r"C:\Users\alice\notes"    # raw string: backslashes are literal
bytes_str = b"bytes literal"     # NOT a string — a bytes object

print(repr(raw))       # repr() shows the actual string, including escape chars
print(multiline)

# ─────────────────────────────────────────────────────────────────────────────
# STRINGS AS SEQUENCES — indexing and slicing
#
# Python uses zero-based indexing. Negative indices count from the end.
# Slicing: s[start:stop:step] — stop is EXCLUSIVE
# ─────────────────────────────────────────────────────────────────────────────

word = "Python"
#        P  y  t  h  o  n
# index: 0  1  2  3  4  5
# neg:  -6 -5 -4 -3 -2 -1

print(f"\n--- Indexing ---")
print(f"word[0]   = {word[0]!r}")    # 'P'
print(f"word[-1]  = {word[-1]!r}")   # 'n'
print(f"word[1:4] = {word[1:4]!r}")  # 'yth'  (index 4 not included)
print(f"word[:3]  = {word[:3]!r}")   # 'Pyt'  (start defaults to 0)
print(f"word[3:]  = {word[3:]!r}")   # 'hon'  (stop defaults to end)
print(f"word[::-1]= {word[::-1]!r}") # 'nohtyP' — reversed!
print(f"len(word) = {len(word)}")     # 6

# Strings are IMMUTABLE — this would raise a TypeError:
# word[0] = 'J'   ← TypeError: 'str' object does not support item assignment

# ─────────────────────────────────────────────────────────────────────────────
# STRING METHODS — the most important ones
#
# Methods are functions "attached" to an object, called with dot notation.
# String methods always return a NEW string (remember: immutable).
# ─────────────────────────────────────────────────────────────────────────────

print(f"\n--- String Methods ---")
s = "  Hello, World!  "

print(f"upper():      {s.upper()!r}")         # all uppercase
print(f"lower():      {s.lower()!r}")         # all lowercase
print(f"strip():      {s.strip()!r}")         # remove leading/trailing whitespace
print(f"lstrip():     {s.lstrip()!r}")        # strip left only
print(f"rstrip():     {s.rstrip()!r}")        # strip right only
print(f"replace():    {s.replace('World', 'Python')!r}")
print(f"find():       {s.find('World')}")     # index of first occurrence, or -1
print(f"startswith(): {s.strip().startswith('Hello')}")
print(f"endswith():   {s.strip().endswith('!')}")

# split() — breaks a string into a list of substrings
csv = "alice,bob,charlie,diana"
names = csv.split(",")          # split on comma
print(f"\nsplit:  {names}")

# join() — the inverse of split: combine a list of strings
rejoined = " | ".join(names)   # separator goes between each element
print(f"join:   {rejoined!r}")

# count() and in
text = "the cat sat on the mat"
print(f"\ncount('the'): {text.count('the')}")
print(f"'cat' in text: {'cat' in text}")
print(f"'dog' in text: {'dog' in text}")

# ─────────────────────────────────────────────────────────────────────────────
# F-STRINGS (formatted string literals) — the modern way to embed values
#
# Prefix the string with f (or F). Anything inside {} is evaluated as Python.
# ─────────────────────────────────────────────────────────────────────────────

print(f"\n--- F-Strings ---")
name = "Alice"
score = 95.678

# Basic embedding
print(f"Name: {name}, Score: {score}")

# Format specifications after the colon
print(f"Score: {score:.2f}")          # 2 decimal places
print(f"Score: {score:8.2f}")         # width 8, right-aligned
print(f"Score: {score:<8.2f}|")       # left-aligned
print(f"Hex: {255:#x}")               # hexadecimal with 0x prefix
print(f"Percent: {0.756:.1%}")        # percentage

# Expressions inside f-strings
print(f"2 ** 10 = {2 ** 10}")
print(f"upper: {name.upper()}")
print(f"repr:  {name!r}")             # !r calls repr(), !s calls str(), !a calls ascii()

# ─────────────────────────────────────────────────────────────────────────────
# OLDER FORMATTING STYLES (you'll encounter these in existing code)
# ─────────────────────────────────────────────────────────────────────────────

# % formatting (very old, avoid in new code)
print("\n%s has %d points" % (name, 100))

# .format() method (Python 3.0+, still common)
print("{} has {} points".format(name, 100))
print("{name} has {score:.1f} points".format(name=name, score=score))

# ─────────────────────────────────────────────────────────────────────────────
# STRING IMMUTABILITY — building strings efficiently
#
# Because strings are immutable, concatenating with + in a loop creates a
# new string object every iteration — O(n²) total. Use join() or a list.
# ─────────────────────────────────────────────────────────────────────────────

print(f"\n--- Efficient String Building ---")

# Inefficient: each += creates a new string object
words = ["The", "quick", "brown", "fox"]
result_bad = ""
for word in words:
    result_bad += word + " "   # creates a new string every time

# Efficient: collect parts in a list, join once at the end
parts = []
for word in words:
    parts.append(word)
result_good = " ".join(parts)   # ONE new string object

print(f"joined: {result_good!r}")

# Or even simpler with a list comprehension:
result_best = " ".join(word.upper() for word in words)
print(f"upper:  {result_best!r}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a function is_palindrome(s) that returns True if s reads the same
#    forwards and backwards, ignoring case and spaces.
#    Hint: s.replace(" ", "").lower() then compare to its reverse.
#
# 2. Given the string "2024-01-15", extract the year, month, and day
#    using split(). Convert them to integers.
#
# 3. Using an f-string, print a "receipt":
#    Item: Coffee    Price: $  4.50
#    Item: Sandwich  Price: $ 12.99
#    (Hint: use width specifiers to align the columns)
# ─────────────────────────────────────────────────────────────────────────────
