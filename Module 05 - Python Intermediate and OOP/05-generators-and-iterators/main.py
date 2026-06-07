"""
Lesson 05: Generators and Iterators
Module 05 — Python Intermediate and OOP

A generator is a function that produces values one at a time using `yield`.
It pauses execution at each yield and resumes exactly where it left off when
the caller asks for the next value. This is called lazy evaluation.

WHY it matters: generating one item at a time uses O(1) memory no matter how
many items there are. Building a list first uses O(n) memory.
"""

import sys
import itertools


# ─────────────────────────────────────────────────────────────────────────────
# 1. THE yield KEYWORD — pausing and resuming a function
# ─────────────────────────────────────────────────────────────────────────────

def countdown(n: int):
    """A simple generator: counts down from n to 1."""
    print(f"  [generator] starting countdown from {n}")
    while n > 0:
        print(f"  [generator] about to yield {n}")
        yield n      # pause here, hand n to the caller
        print(f"  [generator] resumed — n was {n}")
        n -= 1
    print("  [generator] done")

print("=" * 55)
print("1. yield — pausing and resuming")
print("=" * 55)

# Calling countdown() does NOT run the body — it returns a generator object
gen = countdown(3)
print(f"Type: {type(gen)}")    # <class 'generator'>

# next() resumes the generator until the next yield
print("\nCalling next() manually:")
print(f"  got: {next(gen)}")
print(f"  got: {next(gen)}")
print(f"  got: {next(gen)}")

# StopIteration is raised when the generator is exhausted
try:
    next(gen)
except StopIteration:
    print("  StopIteration raised — generator exhausted")

# A for-loop calls next() repeatedly and handles StopIteration automatically
print("\nUsing a for-loop:")
for value in countdown(3):
    print(f"  {value}")


# ─────────────────────────────────────────────────────────────────────────────
# 2. GENERATOR FUNCTIONS — practical examples
# ─────────────────────────────────────────────────────────────────────────────

def fibonacci():
    """Infinite Fibonacci sequence — no upper bound needed."""
    a, b = 0, 1
    while True:           # runs forever, but only computes when asked
        yield a
        a, b = b, a + b

def infinite_counter(start: int = 0, step: int = 1):
    """Like range() but truly infinite."""
    current = start
    while True:
        yield current
        current += step

def take(n: int, iterable):
    """Pull the first n items from any iterable (including infinite ones)."""
    count = 0
    for item in iterable:
        if count >= n:
            break
        yield item
        count += 1

print("\n" + "=" * 55)
print("2. Generator functions")
print("=" * 55)

fib = fibonacci()
first_ten = list(take(10, fib))
print(f"First 10 Fibonacci: {first_ten}")

counter = infinite_counter(start=5, step=3)
first_five = list(take(5, counter))
print(f"Counter (5, step=3): {first_five}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. GENERATOR EXPRESSIONS
#    Like list comprehensions, but lazy: (expr for x in iterable if condition)
#    Square brackets [ ] → list (eager, all in memory)
#    Round brackets ( ) → generator (lazy, one at a time)
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("3. Generator expressions")
print("=" * 55)

numbers = range(1, 11)

# List comprehension — evaluates everything immediately
squares_list = [x ** 2 for x in numbers]
print(f"List:      {squares_list}")

# Generator expression — evaluates one item at a time
squares_gen = (x ** 2 for x in numbers)
print(f"Generator: {squares_gen}")           # <generator object>
print(f"As list:   {list(squares_gen)}")     # consume it

# Generator expressions compose well with other itertools / built-ins
total = sum(x ** 2 for x in range(1, 101))   # no list ever built
print(f"\nSum of squares 1–100: {total}")

# Chaining generator expressions — each stage is lazy
words     = ["hello", "WORLD", "Python", "rocks"]
processed = (w.lower() for w in words)
filtered  = (w for w in processed if len(w) > 4)
result    = list(filtered)
print(f"Processed words: {result}")


# ─────────────────────────────────────────────────────────────────────────────
# 4. THE ITERATOR PROTOCOL
#    Any object with __iter__ and __next__ is an iterator.
#    __iter__ returns the iterator object (often self).
#    __next__ returns the next value or raises StopIteration.
# ─────────────────────────────────────────────────────────────────────────────

class CountUp:
    """A reusable iterator that counts from `start` to `stop` (exclusive).
    Unlike a generator, a class-based iterator can be reset or inspected."""

    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        self.start   = start
        self.stop    = stop
        self.step    = step
        self.current = start

    def __iter__(self):
        """Return self — this object IS the iterator.
        If we wanted the object to be reusable (restart on each for-loop),
        we'd return CountUp(self.start, self.stop, self.step) here instead."""
        return self

    def __next__(self):
        """Return the next value or signal exhaustion."""
        if self.current >= self.stop:
            raise StopIteration
        value        = self.current
        self.current += self.step
        return value

    def __repr__(self) -> str:
        return f"CountUp({self.start}, {self.stop}, step={self.step})"


print("\n" + "=" * 55)
print("4. Iterator protocol (__iter__ / __next__)")
print("=" * 55)

counter = CountUp(0, 10, 2)
print(f"CountUp: {counter}")
print(f"Values:  {list(counter)}")

# Works with all Python iteration contexts:
for v in CountUp(1, 6):
    print(f"  {v}", end="")
print()

# Unpacking
a, b, c = CountUp(10, 13)
print(f"Unpacked: {a}, {b}, {c}")


# ─────────────────────────────────────────────────────────────────────────────
# 5. A range-LIKE CLASS
#    Demonstrates a *re-iterable* object (not a one-shot iterator).
#    The trick: __iter__ returns a fresh iterator each time.
# ─────────────────────────────────────────────────────────────────────────────

class MyRange:
    """Like built-in range() — re-iterable, not a one-shot iterator.
    You can loop over the same MyRange object multiple times."""

    def __init__(self, start: int, stop: int = None, step: int = 1) -> None:
        if stop is None:
            start, stop = 0, start
        if step == 0:
            raise ValueError("step cannot be zero")
        self.start = start
        self.stop  = stop
        self.step  = step

    def __iter__(self):
        """Return a fresh generator each time — allows multiple loops."""
        current = self.start
        if self.step > 0:
            while current < self.stop:
                yield current
                current += self.step
        else:
            while current > self.stop:
                yield current
                current += self.step

    def __len__(self) -> int:
        if self.step > 0:
            return max(0, (self.stop - self.start + self.step - 1) // self.step)
        return max(0, (self.start - self.stop - self.step - 1) // (-self.step))

    def __repr__(self) -> str:
        return f"MyRange({self.start}, {self.stop}, {self.step})"

    def __contains__(self, value: int) -> bool:
        """value in MyRange — O(1) check, no iteration needed."""
        if self.step > 0:
            return self.start <= value < self.stop and (value - self.start) % self.step == 0
        return self.start >= value > self.stop and (self.start - value) % (-self.step) == 0


print("\n" + "=" * 55)
print("5. MyRange — re-iterable custom class")
print("=" * 55)

r = MyRange(0, 10, 2)
print(f"MyRange: {r}")
print(f"list:    {list(r)}")
print(f"list:    {list(r)}")    # can iterate again — unlike a one-shot generator
print(f"len:     {len(r)}")
print(f"6 in r:  {6 in r}")
print(f"7 in r:  {7 in r}")

reverse = MyRange(10, 0, -1)
print(f"\nReverse: {list(reverse)}")


# ─────────────────────────────────────────────────────────────────────────────
# 6. MEMORY EFFICIENCY — list vs generator for 1 million numbers
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("6. Memory efficiency — list vs generator")
print("=" * 55)

N = 1_000_000

# A list holds all N integers in memory simultaneously
big_list = list(range(N))
list_size = sys.getsizeof(big_list)
print(f"list(range({N:,})):  {list_size:>10,} bytes  ({list_size / 1024 / 1024:.1f} MB)")

# A generator object holds only the state (current position, stop, step)
big_gen  = (x for x in range(N))
gen_size = sys.getsizeof(big_gen)
print(f"Generator expr:      {gen_size:>10,} bytes  ({gen_size} bytes!)")

# The sum is the same — we just didn't build the list
list_sum = sum(big_list)
gen_sum  = sum(x for x in range(N))   # new generator — previous was consumed
print(f"\nsum(list) = {list_sum:,}")
print(f"sum(gen)  = {gen_sum:,}")
print(f"Equal: {list_sum == gen_sum}")


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a generator function `read_chunks(filename, chunk_size=1024)` that
#    opens a file and yields it in chunks of `chunk_size` bytes. This lets
#    you process arbitrarily large files without loading them into memory.
#
# 2. Write a generator `flatten(nested)` that takes a list of lists (any depth)
#    and yields every element in order, without building an intermediate list.
#    Test: flatten([[1,[2,3]],[4,[5,[6]]]]) → 1, 2, 3, 4, 5, 6
# ─────────────────────────────────────────────────────────────────────────────
