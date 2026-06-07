"""
Lesson 08: Modules and Packages
Module 04 — Python Foundations

A MODULE is any .py file. A PACKAGE is a directory of modules with an __init__.py.
Python's standard library is a huge collection of modules that come with Python.

Importing lets you reuse code across files and projects — the foundation of
all large-scale software development.
"""

# ─────────────────────────────────────────────────────────────────────────────
# IMPORTING — three styles
# ─────────────────────────────────────────────────────────────────────────────

# Style 1: import the whole module (use the module name as a namespace)
import math
print(f"math.pi   = {math.pi}")
print(f"math.sqrt(2) = {math.sqrt(2):.6f}")
print(f"math.ceil(4.1) = {math.ceil(4.1)}")
print(f"math.floor(4.9) = {math.floor(4.9)}")
print(f"math.log(math.e) = {math.log(math.e)}")

# Style 2: import specific names (no namespace prefix needed)
from datetime import datetime, timedelta, date
now = datetime.now()
print(f"\nNow: {now}")
print(f"Formatted: {now.strftime('%Y-%m-%d %H:%M')}")

tomorrow = now + timedelta(days=1)
print(f"Tomorrow: {tomorrow.date()}")

# Style 3: import with an alias (common for long module names or conflicts)
import random as rng   # alias avoids shadowing any 'random' variable we might have
print(f"\nRandom int 1-10: {rng.randint(1, 10)}")
print(f"Random choice: {rng.choice(['rock', 'paper', 'scissors'])}")

# ─────────────────────────────────────────────────────────────────────────────
# STANDARD LIBRARY HIGHLIGHTS
#
# Python comes with ~300 standard library modules. You don't need to install
# anything — they're there waiting. This is "batteries included".
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- os module ---")
import os

cwd = os.getcwd()
print(f"Current directory: {cwd}")
print(f"Path exists:       {os.path.exists(cwd)}")
print(f"os.sep:            {os.sep!r}")   # '/' on Unix, '\\' on Windows

# os.path.join handles path separators automatically across platforms
joined = os.path.join("src", "utils", "helpers.py")
print(f"Joined path:       {joined}")

print("\n--- sys module ---")
import sys

print(f"Python version: {sys.version.split()[0]}")
print(f"Platform:       {sys.platform}")
print(f"Script args:    {sys.argv}")    # sys.argv[0] is the script name

print("\n--- json module ---")
import json

# Python dict → JSON string
person = {"name": "Alice", "age": 30, "languages": ["Python", "Rust"]}
json_str = json.dumps(person, indent=2)
print(json_str)

# JSON string → Python dict
loaded = json.loads(json_str)
print(f"Loaded name: {loaded['name']}, type: {type(loaded)}")

print("\n--- pathlib module (modern path handling) ---")
from pathlib import Path

here = Path(__file__).parent          # directory containing this script
readme = here / "README.md"           # / operator joins paths
print(f"This file's dir:   {here}")
print(f"README path:       {readme}")
print(f"README exists:     {readme.exists()}")

# Path properties
p = Path("/home/alice/docs/report.pdf")
print(f"stem (no ext):   {p.stem}")
print(f"suffix:          {p.suffix}")
print(f"parent:          {p.parent}")
print(f"name:            {p.name}")

# ─────────────────────────────────────────────────────────────────────────────
# IMPORTING YOUR OWN MODULE
#
# utils.py is in the same directory as this file.
# Python adds the current directory to the module search path, so we can
# import it directly by name (without .py).
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- Our own utils module ---")
from utils import celsius_to_fahrenheit, word_count, is_palindrome
# You can also do: import utils  and then utils.celsius_to_fahrenheit(...)

# Use the functions from our module
boiling = celsius_to_fahrenheit(100)
print(f"100°C = {boiling}°F")

sample_text = "To be or not to be that is the question"
counts = word_count(sample_text)
print(f"\nWord counts for Hamlet's soliloquy excerpt:")
for word, count in list(counts.items())[:5]:    # top 5 words
    print(f"  '{word}': {count}")

palindromes = ["racecar", "hello", "A man a plan a canal Panama", "Python"]
for phrase in palindromes:
    print(f"  {phrase!r:35} → palindrome: {is_palindrome(phrase)}")

# ─────────────────────────────────────────────────────────────────────────────
# if __name__ == "__main__"
#
# When Python runs a file directly, it sets __name__ = "__main__".
# When a file is imported as a module, __name__ = the module's filename.
#
# This guard means: "only run this code when this file is run directly,
# NOT when it's imported by someone else."
#
# Every script you write should have this guard around its main logic.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- __name__ ---")
print(f"This file's __name__ = {__name__!r}")
# When run directly: __main__
# When imported:     'main'

# Real usage — this is the correct pattern for all scripts:
if __name__ == "__main__":
    print("Running as the main script.")
    # Put your program's entry point logic here

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Explore the 'collections' module. Use collections.Counter to count
#    letter frequencies in a long string.
#
# 2. Use the 'itertools' module:
#    - itertools.chain() to concatenate multiple iterables
#    - itertools.combinations() to generate all pairs from a list
#
# 3. Add a new function to utils.py: clamp(value, min_val, max_val).
#    Import and use it here. Notice you don't need to restart Python
#    to pick up changes — just re-run the script.
# ─────────────────────────────────────────────────────────────────────────────
