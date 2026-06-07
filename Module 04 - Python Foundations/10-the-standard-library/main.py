"""
Lesson 10: The Standard Library
Module 04 — Python Foundations

Python ships with ~300 standard library modules. You never need to install
them — they're bundled with Python. This is "batteries included".

This lesson is a curated tour of the most useful modules for everyday
programming. You'll use these constantly in real projects.
"""

import os
import sys
import json
import random
from datetime import datetime, timedelta, date
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# os — operating system interface
# ─────────────────────────────────────────────────────────────────────────────

print("=" * 55)
print("os")
print("=" * 55)

print(f"Current directory:   {os.getcwd()}")
print(f"Path separator:      {os.sep!r}")        # '\\' on Windows, '/' elsewhere
print(f"Line ending:         {os.linesep!r}")     # '\r\n' on Windows, '\n' elsewhere
print(f"CPU count:           {os.cpu_count()}")

# Environment variables — config that lives outside your code
home = os.environ.get("HOME") or os.environ.get("USERPROFILE", "unknown")
print(f"Home directory:      {home}")

# os.path — path manipulation
joined = os.path.join("src", "utils", "helpers.py")
print(f"Joined path:         {joined}")
print(f"Basename:            {os.path.basename(joined)}")
print(f"Dirname:             {os.path.dirname(joined)}")
print(f"Split ext:           {os.path.splitext(joined)}")

# ─────────────────────────────────────────────────────────────────────────────
# sys — Python interpreter interface
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("sys")
print("=" * 55)

print(f"Python version:      {sys.version.split()[0]}")
print(f"Version info:        {sys.version_info[:3]}")
print(f"Platform:            {sys.platform}")
print(f"Max integer:         {sys.maxsize}")
print(f"Command-line args:   {sys.argv}")
print(f"Module search path (first 3): {sys.path[:3]}")

# sys.exit() exits the program with a status code
# sys.exit(0)  — success
# sys.exit(1)  — failure
# We don't call it here, but in a CLI script:
#   if len(sys.argv) < 2:
#       print("Usage: python main.py <filename>")
#       sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# json — JavaScript Object Notation (universal data exchange format)
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("json")
print("=" * 55)

# Python object → JSON string
data = {
    "name": "Alice",
    "age": 30,
    "scores": [95, 87, 92],
    "active": True,
    "address": None,
}

compact = json.dumps(data)                  # compact, no extra whitespace
pretty  = json.dumps(data, indent=2)        # human-readable with indentation
print("Compact JSON:")
print(f"  {compact}")
print("\nPretty JSON:")
print(pretty)

# JSON string → Python object
restored = json.loads(compact)
print(f"\nRestored type: {type(restored)}")
print(f"Name: {restored['name']}, Scores: {restored['scores']}")

# File I/O
json_path = Path(__file__).parent / "_temp_data.json"
with open(json_path, "w") as f:
    json.dump(data, f, indent=2)           # write to file

with open(json_path, "r") as f:
    from_file = json.load(f)               # read from file

json_path.unlink()   # cleanup
print(f"Round-trip via file: name={from_file['name']}")

# JSON type mapping
print("\nJSON ↔ Python type mapping:")
print("  JSON null  ↔  Python None")
print("  JSON bool  ↔  Python bool")
print("  JSON number ↔ Python int/float")
print("  JSON string ↔ Python str")
print("  JSON array  ↔ Python list")
print("  JSON object ↔ Python dict")

# ─────────────────────────────────────────────────────────────────────────────
# datetime — dates and times
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("datetime")
print("=" * 55)

now = datetime.now()
today = date.today()

print(f"Now:             {now}")
print(f"Today:           {today}")
print(f"Formatted:       {now.strftime('%A, %B %d, %Y at %H:%M')}")

# strptime — parse a string into a datetime
birthday = datetime.strptime("1990-07-15", "%Y-%m-%d")
print(f"Birthday:        {birthday.date()}")

# Arithmetic with timedelta
one_week    = timedelta(weeks=1)
one_hundred = timedelta(days=100)
next_week   = today + one_week

print(f"Next week:       {next_week}")
print(f"+100 days:       {today + one_hundred}")

# Age calculation
birth_date = date(1995, 3, 21)
age_days   = (today - birth_date).days
print(f"Days since 1995-03-21: {age_days:,}")
print(f"That's roughly {age_days // 365} years")

# Components
print(f"\nnow.year={now.year}, month={now.month}, day={now.day}")
print(f"now.hour={now.hour}, minute={now.minute}, second={now.second}")
print(f"Weekday (0=Mon): {now.weekday()}")

# ─────────────────────────────────────────────────────────────────────────────
# pathlib — modern object-oriented path handling
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("pathlib")
print("=" * 55)

here = Path(__file__).parent

print(f"Script file:     {Path(__file__).name}")
print(f"Parent dir:      {here}")
print(f"Home dir:        {Path.home()}")

# Path properties
p = Path("/home/alice/projects/myapp/src/main.py")
print(f"\nPath:            {p}")
print(f"  name:          {p.name}")
print(f"  stem:          {p.stem}")
print(f"  suffix:        {p.suffix}")
print(f"  parent:        {p.parent}")
print(f"  parts:         {p.parts}")

# Building paths safely (handles / vs \\ automatically)
config_path = here / "config" / "settings.json"
print(f"\nBuilt path:      {config_path}")

# File operations
temp = here / "_temp_pathlib.txt"
temp.write_text("Hello from pathlib!\nLine 2\n", encoding="utf-8")
content = temp.read_text(encoding="utf-8")
print(f"Read back:       {content.splitlines()[0]!r}")
temp.unlink()   # delete

# Glob — find files matching a pattern
py_files = list(here.glob("*.py"))
print(f"\n.py files here:  {[f.name for f in py_files]}")

# ─────────────────────────────────────────────────────────────────────────────
# random — randomness and sampling
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("random")
print("=" * 55)

# Seed for reproducibility (same seed → same sequence)
# In production code, don't seed unless you need reproducibility
rng = random.Random(42)    # isolated Random instance

print(f"randint(1, 10):    {rng.randint(1, 10)}")        # inclusive on both ends
print(f"random():          {rng.random():.4f}")           # float in [0.0, 1.0)
print(f"uniform(0, 5):     {rng.uniform(0, 5):.4f}")     # float in [a, b]
print(f"gauss(mean=0, sd=1): {rng.gauss(0, 1):.4f}")     # normal distribution

items = ["rock", "paper", "scissors", "lizard", "spock"]
print(f"\nchoice:    {rng.choice(items)}")
print(f"sample(3): {rng.sample(items, 3)}")   # 3 unique items, no replacement

deck = list(range(1, 14))                      # cards 1-13
rng.shuffle(deck)                              # shuffles in place
print(f"shuffled:  {deck}")

# Weighted choice (Python 3.6+)
outcomes = ["win", "lose", "draw"]
weights  = [0.4, 0.4, 0.2]      # 40% win, 40% lose, 20% draw
results  = rng.choices(outcomes, weights=weights, k=10)
print(f"\n10 weighted outcomes: {results}")

# ─────────────────────────────────────────────────────────────────────────────
# Bonus: collections module highlights
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("collections (bonus)")
print("=" * 55)

from collections import Counter, defaultdict, deque, namedtuple

# Counter — count occurrences
words = "the cat sat on the mat the cat".split()
counter = Counter(words)
print(f"Word counts:     {dict(counter)}")
print(f"Most common:     {counter.most_common(3)}")

# defaultdict — dict with a default factory
groups: dict = defaultdict(list)
for name, score in [("Alice", 85), ("Bob", 72), ("Alice", 90), ("Bob", 88)]:
    groups[name].append(score)
print(f"\nGrouped scores:  {dict(groups)}")

# deque — efficient queue (O(1) append/pop from both ends)
queue = deque()
queue.append("first")
queue.append("second")
queue.appendleft("zero")   # add to front — O(1)!
print(f"deque: {queue}")
print(f"popleft: {queue.popleft()}")   # O(1) — unlike list.pop(0) which is O(n)

# namedtuple — tuple with named fields
Point = namedtuple("Point", ["x", "y"])
p = Point(3, 4)
print(f"\nnamedtuple Point: x={p.x}, y={p.y}, as tuple={tuple(p)}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Use os.environ to read an environment variable, with a fallback default.
#    Try: DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///dev.db")
#
# 2. Using datetime, write a function days_until_birthday(month, day) that
#    returns how many days until your next birthday.
#
# 3. Using random, simulate 10,000 rolls of two 6-sided dice and count
#    how often you roll a 7. The theoretical probability is 6/36 ≈ 16.7%.
#    Does your simulation converge to this?
# ─────────────────────────────────────────────────────────────────────────────
