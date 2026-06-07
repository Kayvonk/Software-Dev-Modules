"""
Lesson 05: Loops
Module 04 — Python Foundations

Loops let you repeat a block of code — once per item in a collection,
or until a condition is met. They're how you process data at scale:
read every line in a file, check every item in a cart, etc.
"""

# ─────────────────────────────────────────────────────────────────────────────
# FOR LOOP — iterate over any "iterable"
#
# An iterable is anything you can step through item by item:
# lists, strings, tuples, dicts, files, generators, ranges, ...
# ─────────────────────────────────────────────────────────────────────────────

print("--- for loop ---")
fruits = ["apple", "banana", "cherry"]
for fruit in fruits:
    print(f"  {fruit}")

# Strings are iterable too — you get one character per iteration
word = "Python"
for char in word:
    print(char, end=" ")
print()  # newline

# ─────────────────────────────────────────────────────────────────────────────
# range() — generate a sequence of integers without building a list
#
# range(stop)            — 0 to stop-1
# range(start, stop)     — start to stop-1
# range(start, stop, step) — step by step (can be negative)
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- range() ---")
for i in range(5):            # 0, 1, 2, 3, 4
    print(i, end=" ")
print()

for i in range(2, 10, 2):    # 2, 4, 6, 8
    print(i, end=" ")
print()

for i in range(5, 0, -1):    # 5, 4, 3, 2, 1 (countdown)
    print(i, end=" ")
print()

# range doesn't create a list in memory — it generates one number at a time.
# range(1_000_000) uses almost no memory.

# ─────────────────────────────────────────────────────────────────────────────
# enumerate() — loop with index AND value
#
# You almost never need to write: for i in range(len(items)): item = items[i]
# enumerate() gives you both directly.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- enumerate() ---")
colours = ["red", "green", "blue"]
for index, colour in enumerate(colours):
    print(f"  {index}: {colour}")

# Start counting from 1 instead of 0
for index, colour in enumerate(colours, start=1):
    print(f"  {index}. {colour}")

# ─────────────────────────────────────────────────────────────────────────────
# zip() — loop over multiple iterables in parallel
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- zip() ---")
names = ["Alice", "Bob", "Charlie"]
scores = [92, 78, 85]

for name, score in zip(names, scores):
    print(f"  {name}: {score}")

# zip stops at the SHORTEST iterable — extra items in longer ones are ignored.
# Use itertools.zip_longest() if you need to process all items.

# ─────────────────────────────────────────────────────────────────────────────
# WHILE LOOP — repeat while a condition is true
#
# Use 'for' when you know how many iterations (or what you're iterating over).
# Use 'while' when the stopping condition is dynamic.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- while loop ---")
count = 0
while count < 5:
    print(f"  count = {count}")
    count += 1   # don't forget to update the condition or you get an infinite loop!

# A common while pattern: read until a sentinel value
user_input = ""
total = 0
numbers = [10, 20, 0, 30]   # simulating input; 0 is the sentinel
idx = 0
while idx < len(numbers) and numbers[idx] != 0:
    total += numbers[idx]
    idx += 1
print(f"\nSum before sentinel: {total}")

# ─────────────────────────────────────────────────────────────────────────────
# break, continue, else
#
# break    — exit the loop immediately
# continue — skip the rest of this iteration, go to the next
# else     — runs ONLY if the loop finished WITHOUT hitting a break
#            (this surprises many people; it's a unique Python feature)
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- break, continue, else ---")

# break: stop early when you've found what you need
target = 5
for n in range(10):
    if n == target:
        print(f"Found {target}!")
        break   # stop searching
else:
    print("Not found")   # runs only if we never hit 'break'

# continue: skip even numbers
print("\nOdd numbers 0-9:")
for n in range(10):
    if n % 2 == 0:
        continue   # skip back to the top of the loop
    print(n, end=" ")
print()

# The for-else pattern is great for "search and report not-found"
haystack = [3, 7, 12, 18, 22]
needle = 15
for item in haystack:
    if item == needle:
        print(f"\nFound {needle}")
        break
else:
    print(f"\n{needle} not found in {haystack}")

# ─────────────────────────────────────────────────────────────────────────────
# LIST COMPREHENSIONS — concise loop + filter + transform in one expression
#
# [expression for item in iterable if condition]
#
# Comprehensions are more readable AND faster than equivalent for loops
# because they run the loop in C internally.
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- List Comprehensions ---")

# Traditional loop
squares_loop = []
for n in range(1, 6):
    squares_loop.append(n ** 2)

# Comprehension — same result, one line
squares_comp = [n ** 2 for n in range(1, 6)]

print(f"squares: {squares_comp}")
assert squares_loop == squares_comp

# With a filter (the 'if' part)
even_squares = [n ** 2 for n in range(10) if n % 2 == 0]
print(f"even squares: {even_squares}")

# Transforming strings
words = ["hello", "WORLD", "Python"]
normalised = [w.lower().strip() for w in words]
print(f"normalised: {normalised}")

# Dict comprehension — same idea, for dictionaries
name_lengths = {name: len(name) for name in names}
print(f"name lengths: {name_lengths}")

# Set comprehension — unique values only
sentence = "the cat sat on the mat"
unique_words = {word for word in sentence.split()}
print(f"unique words: {sorted(unique_words)}")

# Generator expression — like a list comprehension but lazy (no list built yet)
total_sq = sum(n ** 2 for n in range(1001))   # no intermediate list created
print(f"sum of squares 0-1000: {total_sq}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Use a list comprehension to generate all Pythagorean triples (a, b, c)
#    where a < b < c and a, b, c <= 30.
#    (a² + b² = c²)  Hint: three nested for loops in one comprehension.
#
# 2. Write a while loop that computes the collatz sequence for n=27:
#    if n is even: n = n / 2; if n is odd: n = 3n + 1; stop when n = 1.
#    Count and print the number of steps.
#
# 3. Use enumerate and zip together to print a numbered comparison:
#    Given before = [10, 20, 30] and after = [15, 18, 35], print:
#    1. 10 → 15 (+5)
#    2. 20 → 18 (-2)
#    3. 30 → 35 (+5)
# ─────────────────────────────────────────────────────────────────────────────
