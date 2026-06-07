"""
Lesson 01: Setup and Your First Program
Module 04 — Python Foundations

Every program you'll ever write starts somewhere. This is that somewhere.
We're going to print a message, learn what "running a script" means,
and poke around the interactive REPL.
"""

# The simplest Python program: print something to the screen.
# print() is a FUNCTION — a named, reusable block of code.
# The text inside the quotes is a STRING — a sequence of characters.
print("Hello, World!")

# ─────────────────────────────────────────────────────────────────────────────
# VARIABLES — names that point to values
#
# Think of a variable as a label you stick on a box.
# The label is the name; the box holds the value.
# You can re-label the box at any time (Python is dynamically typed).
# ─────────────────────────────────────────────────────────────────────────────

course = "Software Development"   # a string (text)
lesson = 1                        # an integer (whole number)
version = 3.12                    # a float (decimal number)
is_fun = True                     # a boolean (True or False)

print(f"Welcome to Lesson {lesson} of {course}!")
print(f"Python version used: {version}")
print(f"Is this fun? {is_fun}")

# ─────────────────────────────────────────────────────────────────────────────
# RUNNING THIS SCRIPT
#
# Open a terminal in this folder and type:
#   python main.py          ← on most systems
#   python3 main.py         ← on macOS/Linux if 'python' still means Python 2
#
# Python reads the file top-to-bottom and executes each statement in order.
# ─────────────────────────────────────────────────────────────────────────────

# Comments (lines starting with #) are ignored by Python — they're notes for humans.

# ─────────────────────────────────────────────────────────────────────────────
# THE INTERACTIVE REPL
#
# REPL = Read–Evaluate–Print Loop.
# Run:  python   (no filename)
# You get a prompt:  >>>
# Type any Python expression and hit Enter — Python evaluates and prints it.
#
#   >>> 2 + 2
#   4
#   >>> name = "Alice"
#   >>> name.upper()
#   'ALICE'
#   >>> exit()         ← to quit the REPL
#
# The REPL is your playground. Use it constantly to experiment.
# ─────────────────────────────────────────────────────────────────────────────

# Let's confirm Python is working with some basic expressions:
print()
print("Basic expressions:")
print(f"  2 + 2        = {2 + 2}")
print(f"  10 / 3       = {10 / 3:.4f}")   # / always gives a float
print(f"  10 // 3      = {10 // 3}")       # // is integer (floor) division
print(f"  10 % 3       = {10 % 3}")        # % is the remainder (modulo)
print(f"  2 ** 8       = {2 ** 8}")        # ** is exponentiation (2^8)

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Change the 'course' variable to match the subject you're most excited to learn.
# 2. Add a variable 'your_name' and print "Hello, <your_name>!"
# 3. Open the REPL and type: import this
#    Read what appears. This is "The Zen of Python" — the guiding philosophy.
# ─────────────────────────────────────────────────────────────────────────────
