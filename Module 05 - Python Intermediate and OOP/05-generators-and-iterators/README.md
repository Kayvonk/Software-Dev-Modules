# Generators and Iterators

## What You'll Learn

- What the `yield` keyword does and how a generator function pauses/resumes
- How to write infinite generators and pull only what you need
- Generator expressions: the lazy equivalent of list comprehensions
- The iterator protocol: `__iter__` and `__next__`
- How to build a re-iterable class (like `range`)
- The memory difference between a list and a generator for large datasets

## Explanation

Every Python `for` loop works through the *iterator protocol*: Python calls
`__iter__()` on the object to get an iterator, then calls `__next__()` repeatedly
until `StopIteration` is raised. A `list` builds all values upfront; a generator
builds them one at a time only when asked.

This lazy evaluation is the key insight:
- A list of 1 million integers uses ~8 MB of RAM.
- A generator that produces 1 million integers uses fewer than 200 bytes.

## Key Concepts

**`yield` — pausing a function:**

```python
def countdown(n: int):
    while n > 0:
        yield n     # pause here; hand n to caller; resume here on next()
        n -= 1

gen = countdown(3)       # body does NOT run yet
next(gen)                # → 3 (runs until first yield)
next(gen)                # → 2
next(gen)                # → 1
next(gen)                # raises StopIteration
```

**Infinite generators:**

```python
def fibonacci():
    a, b = 0, 1
    while True:         # no upper bound — only produces when asked
        yield a
        a, b = b, a + b

fib = fibonacci()
[next(fib) for _ in range(10)]   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

**Generator expressions:**

```python
# List comprehension — builds full list immediately
squares = [x**2 for x in range(10)]

# Generator expression — lazy, no list built
squares = (x**2 for x in range(10))

# Works anywhere an iterable is accepted
total = sum(x**2 for x in range(1, 101))   # no intermediate list
```

**The iterator protocol:**

```python
class CountUp:
    def __init__(self, start, stop):
        self.current = start
        self.stop = stop

    def __iter__(self):
        return self         # this object is its own iterator

    def __next__(self):
        if self.current >= self.stop:
            raise StopIteration
        value = self.current
        self.current += 1
        return value

list(CountUp(0, 5))   # [0, 1, 2, 3, 4]
```

**Re-iterable vs one-shot:**

```python
# A generator object is one-shot: once exhausted, it stays exhausted
gen = (x for x in range(3))
list(gen)   # [0, 1, 2]
list(gen)   # []  ← empty! already consumed

# A class with __iter__ returning a fresh iterator is re-iterable
r = MyRange(0, 3)
list(r)     # [0, 1, 2]
list(r)     # [0, 1, 2]  ← works again
```

**Memory comparison:**

```python
import sys

big_list = list(range(1_000_000))
big_gen  = (x for x in range(1_000_000))

sys.getsizeof(big_list)   # ~8,000,056 bytes  (8 MB)
sys.getsizeof(big_gen)    # ~104 bytes
```

**`next()` with a default (avoid StopIteration):**

```python
gen = (x for x in range(3))
next(gen, None)   # 0
next(gen, None)   # 1
next(gen, None)   # 2
next(gen, None)   # None  ← default, no exception
```

## Try It

```
python main.py
```

Try this in the REPL to feel the difference:

```python
import sys
# Generator: only stores the recipe, not the results
gen  = (x*x for x in range(10_000_000))
lst  = [x*x for x in range(10_000_000)]    # may take a second

print(sys.getsizeof(gen))   # ~104
print(sys.getsizeof(lst))   # ~80,000,056
```

## Summary

| Concept | Key point |
|---|---|
| `yield` | Pauses the function, hands a value to the caller |
| Generator function | Any function containing `yield`; returns a generator object |
| Generator expression | `(expr for x in iterable)` — lazy, like a list comp |
| `__iter__` | Returns the iterator object (often `self`) |
| `__next__` | Returns next value or raises `StopIteration` |
| Re-iterable | `__iter__` returns a *fresh* iterator each call |
| Memory | Generators use constant space; lists use O(n) space |

Use generators when the full dataset doesn't need to exist at once — reading
large files, streaming network data, pipeline-style data transformations.
