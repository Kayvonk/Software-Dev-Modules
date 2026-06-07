"""
Lesson 07: Data Structures
Module 04 — Python Foundations

Python has four built-in collection types. Picking the right one is an
important skill — each has different performance characteristics and semantics.

  list  — ordered, mutable, allows duplicates
  dict  — key→value mapping, ordered (since Python 3.7), mutable
  set   — unordered, no duplicates, fast membership testing
  tuple — ordered, IMMUTABLE, allows duplicates

"The right data structure makes the algorithm trivial;
 the wrong one makes it a nightmare." — unnamed programmer
"""

# ─────────────────────────────────────────────────────────────────────────────
# LIST — the workhorse collection
#
# Use when: you need ordered items, may have duplicates, need to add/remove
# ─────────────────────────────────────────────────────────────────────────────

print("=" * 50)
print("LIST")
print("=" * 50)

fruits = ["apple", "banana", "cherry"]

# Accessing
print(f"First:  {fruits[0]}")
print(f"Last:   {fruits[-1]}")
print(f"Slice:  {fruits[1:]}")

# Modifying
fruits.append("date")           # add to end — O(1)
fruits.insert(1, "avocado")     # insert at index — O(n)
popped = fruits.pop()           # remove and return last — O(1)
fruits.remove("banana")         # remove first occurrence by value — O(n)
print(f"\nAfter modifications: {fruits}")

# Searching
print(f"index of 'apple':  {fruits.index('apple')}")
print(f"count of 'cherry': {fruits.count('cherry')}")
print(f"'apple' in fruits: {'apple' in fruits}")

# Sorting — SORTS IN PLACE (modifies the original list)
numbers = [3, 1, 4, 1, 5, 9, 2, 6]
numbers.sort()                          # ascending, in-place
print(f"\nsorted ascending:    {numbers}")
numbers.sort(reverse=True)             # descending
print(f"sorted descending:   {numbers}")

# sorted() — returns a NEW sorted list without modifying the original
words = ["banana", "apple", "cherry"]
by_length = sorted(words, key=len)     # sort by string length
print(f"sorted by length:    {by_length}")

# Reverse
words.reverse()        # reverses in place
print(f"reversed:            {words}")
print(f"reversed (new list): {words[::-1]}")  # slice — creates new list

# ─────────────────────────────────────────────────────────────────────────────
# DICT — key-to-value mapping
#
# Use when: you want to look up values by a meaningful name/key, not an index.
# Keys must be immutable (str, int, tuple); values can be anything.
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 50)
print("DICT")
print("=" * 50)

person = {
    "name": "Alice",
    "age": 30,
    "city": "Berlin",
}

# Access — two ways
print(f"name: {person['name']}")           # KeyError if missing
print(f"country: {person.get('country', 'Unknown')}")  # safe, returns default

# Modify
person["email"] = "alice@example.com"     # add new key
person["age"] = 31                         # update existing key
del person["city"]                         # delete a key

# Iterating
print("\nKeys:   ", list(person.keys()))
print("Values: ", list(person.values()))
print("Items:  ", list(person.items()))    # list of (key, value) tuples

for key, value in person.items():
    print(f"  {key}: {value}")

# update() — merge another dict into this one
extra = {"language": "Python", "age": 32}  # 'age' will overwrite
person.update(extra)
print(f"\nAfter update: {person}")

# Common patterns
scores = {"Alice": 85, "Bob": 72, "Charlie": 91}
print(f"\nMax scorer: {max(scores, key=scores.get)}")

# dict comprehension
squared = {n: n**2 for n in range(1, 6)}
print(f"squared dict: {squared}")

# Counting items with a dict (use collections.Counter for this in real code)
sentence = "the quick brown fox jumps over the lazy dog"
word_count = {}
for word in sentence.split():
    word_count[word] = word_count.get(word, 0) + 1
print(f"\nword 'the' appears {word_count['the']} times")

# ─────────────────────────────────────────────────────────────────────────────
# SET — unordered collection of unique items
#
# Use when: you need to:
#   - Remove duplicates from a collection
#   - Test membership quickly (O(1) vs O(n) for a list)
#   - Perform mathematical set operations (union, intersection, difference)
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 50)
print("SET")
print("=" * 50)

primes = {2, 3, 5, 7, 11}
evens  = {2, 4, 6, 8, 10}

print(f"primes: {primes}")   # order not guaranteed

# Membership — O(1) because sets use a hash table internally
print(f"7 in primes:  {7 in primes}")    # True
print(f"9 in primes:  {9 in primes}")    # False

# Set operations
print(f"\nUnion (|):        {primes | evens}")        # all items from both
print(f"Intersection (&): {primes & evens}")          # items in BOTH
print(f"Difference (-):   {primes - evens}")          # in primes, not in evens
print(f"Symmetric diff (^): {primes ^ evens}")        # in one or the other, not both

# Remove duplicates from a list (ordering is lost)
data = [1, 2, 2, 3, 3, 3, 4]
unique = list(set(data))
print(f"\nOriginal: {data}, unique: {sorted(unique)}")

# add, remove, discard
primes.add(13)
primes.discard(2)    # discard: no error if missing
print(f"primes after add/discard: {primes}")

# ─────────────────────────────────────────────────────────────────────────────
# TUPLE — immutable ordered sequence
#
# Use when: the collection should not change after creation.
# Common uses: coordinates, RGB colours, database rows, function return values,
# dictionary keys (can't use a list as a key, but can use a tuple).
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 50)
print("TUPLE")
print("=" * 50)

point = (3, 4)
rgb   = (255, 128, 0)
single_element = (42,)   # note the trailing comma — without it, it's just (42)

print(f"point:  {point}, type: {type(point)}")
print(f"single: {single_element}, type: {type(single_element)}")

# Tuples support indexing and slicing just like lists
print(f"x={point[0]}, y={point[1]}")

# Unpacking — very common in Python
x, y = point                        # simple unpacking
r, g, b = rgb
first, *rest = [1, 2, 3, 4, 5]     # * captures the remainder
print(f"\nunpacking: x={x}, y={y}, r={r}")
print(f"first={first}, rest={rest}")

# Tuples are slightly faster than lists for iteration (CPython optimises them)
# and can be used as dictionary keys because they're hashable

# Named tuples — add names to positions for clarity
from collections import namedtuple
Point = namedtuple("Point", ["x", "y"])
p = Point(3, 4)
print(f"\nnamedtuple: p.x={p.x}, p.y={p.y}")

# ─────────────────────────────────────────────────────────────────────────────
# WHEN TO USE WHICH
# ─────────────────────────────────────────────────────────────────────────────

print("\n--- When to use which ---")
print("""
  list  → ordered sequence, may change, items may repeat
          shopping cart, to-do items, lines in a file

  dict  → look something up by name (key → value)
          user profiles, config settings, word counts

  set   → unique items, fast membership test, set math
          tags, visited URLs, removing duplicates

  tuple → fixed collection, used as a dict key, function return
          coordinates, RGB, database rows
""")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Given a list of words, build a dict mapping each word to its length.
#    Then find the longest word.
#
# 2. Given two lists of student names (class A and class B), find:
#    - students in both classes (intersection)
#    - students in exactly one class (symmetric difference)
#
# 3. Implement a function group_by(items, key_func) that groups items from
#    a list into a dict of lists based on a key function.
#    group_by(["apple","banana","cherry","avocado"], key_func=lambda w: w[0])
#    → {"a": ["apple","avocado"], "b": ["banana"], "c": ["cherry"]}
# ─────────────────────────────────────────────────────────────────────────────
