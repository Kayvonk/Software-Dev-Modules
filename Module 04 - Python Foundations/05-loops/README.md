# Loops

## What You'll Learn

- `for` loops: iterating over any iterable
- `range()`, `enumerate()`, and `zip()` — the essential loop companions
- `while` loops: repeating until a condition is met
- `break`, `continue`, and the surprising `else` clause
- List comprehensions: concise, readable, and fast

---

## Explanation

Loops are how programs process data at scale. Without loops, you'd need to write a separate line of code for every item you want to process. With loops, you write the logic once and apply it to thousands of items.

Python's `for` loop is different from C-style loops (`for (int i=0; i<n; i++)`). It iterates **directly over items** in a collection — no index arithmetic required. This is cleaner, less error-prone, and the idiomatic Python style.

---

## Key Concepts

### for Loop

```python
fruits = ["apple", "banana", "cherry"]
for fruit in fruits:
    print(fruit)
```

Works on any iterable: lists, strings, tuples, dicts, files, generators...

```python
for char in "Python":
    print(char)

for key in {"a": 1, "b": 2}:    # iterates over keys by default
    print(key)

for key, value in {"a": 1, "b": 2}.items():
    print(key, value)
```

### range()

```python
range(5)         # 0, 1, 2, 3, 4
range(2, 8)      # 2, 3, 4, 5, 6, 7
range(0, 10, 2)  # 0, 2, 4, 6, 8
range(5, 0, -1)  # 5, 4, 3, 2, 1
```

`range()` generates numbers on demand — it does not create a list. `range(1_000_000)` uses almost no memory.

### enumerate() — loop with index

```python
items = ["a", "b", "c"]

# Old way — don't do this
for i in range(len(items)):
    print(i, items[i])

# Pythonic way
for i, item in enumerate(items):
    print(i, item)

# Start from 1 instead of 0
for i, item in enumerate(items, start=1):
    print(i, item)
```

### zip() — parallel iteration

```python
names  = ["Alice", "Bob", "Charlie"]
scores = [92, 78, 85]

for name, score in zip(names, scores):
    print(f"{name}: {score}")
```

Stops at the shorter iterable. Use `itertools.zip_longest()` to process all items.

### while Loop

```python
n = 1
while n < 100:
    n *= 2
print(n)  # 128 — first power of 2 >= 100
```

Use `while` when the number of iterations isn't known in advance.

### break and continue

```python
# break: exit the loop immediately
for n in range(100):
    if n == 7:
        break     # found it; stop searching

# continue: skip the rest of this iteration
for n in range(10):
    if n % 2 == 0:
        continue  # skip even numbers
    print(n)      # only prints odd numbers
```

### for-else (and while-else)

The `else` clause on a loop runs **only if the loop completed without hitting `break`**:

```python
haystack = [3, 7, 12]
needle = 15

for item in haystack:
    if item == needle:
        print("Found!")
        break
else:
    print("Not found")  # runs because break was never hit
```

This is Python-unique. It cleanly expresses "search and report failure."

### List Comprehensions

The most important Python shortcut for loops:

```python
# [expression for item in iterable if condition]
squares     = [n**2 for n in range(10)]
even_sq     = [n**2 for n in range(10) if n % 2 == 0]
upper_words = [w.upper() for w in words]
```

Also: **dict** and **set** comprehensions:

```python
{name: len(name) for name in names}   # dict comprehension
{w.lower() for w in words}             # set comprehension (no duplicates)
```

And **generator expressions** (lazy — no list built upfront):

```python
total = sum(n**2 for n in range(1_000_001))  # no intermediate list
```

---

## Try It

```bash
python main.py
```

In the REPL:

```python
>>> list(range(0, 20, 3))
[0, 3, 6, 9, 12, 15, 18]

>>> list(enumerate("abc"))
[(0, 'a'), (1, 'b'), (2, 'c')]

>>> [x for x in range(20) if x % 3 == 0 and x % 5 == 0]
[0, 15]
```

---

## Summary

- `for item in iterable` is the idiomatic Python loop — no index needed
- `range(start, stop, step)` generates integer sequences efficiently
- `enumerate(iterable)` gives `(index, value)` pairs — never write `range(len(x))`
- `zip(a, b)` pairs up two iterables — stops at the shorter one
- `while condition` loops until the condition is false
- `break` exits a loop; `continue` skips to the next iteration
- `else` on a loop runs only if `break` was never hit — great for "not found" logic
- List comprehensions `[expr for x in it if cond]` are readable and fast
