"""
Lesson 04: Decorators
Module 05 — Python Intermediate and OOP

A decorator is a function that takes another function and returns a new
function with added behaviour. Because functions are first-class objects in
Python, you can pass them around, store them in variables, and return them
from other functions — decorators are built on this foundation.

The @ syntax is just syntactic sugar:
    @my_decorator
    def greet(): ...
is exactly the same as:
    def greet(): ...
    greet = my_decorator(greet)
"""

import time
import functools
import math


# ─────────────────────────────────────────────────────────────────────────────
# 1. A DECORATOR FROM SCRATCH
#    The core pattern: wrapper function captures *args and **kwargs so the
#    decorator works regardless of the decorated function's signature.
# ─────────────────────────────────────────────────────────────────────────────

def shout(func):
    """Wrap a function so its return value is upper-cased."""

    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)      # call the original function
        return result.upper()               # add behaviour around it

    return wrapper                          # return the new function

@shout
def greet(name: str) -> str:
    return f"hello, {name}"

print("=" * 55)
print("1. Decorator from scratch")
print("=" * 55)
print(greet("world"))    # HELLO, WORLD


# ─────────────────────────────────────────────────────────────────────────────
# 2. functools.wraps
#    Without it, the wrapper replaces the original function's __name__,
#    __doc__, etc. functools.wraps copies those attributes back.
# ─────────────────────────────────────────────────────────────────────────────

def log_calls(func):
    """Log every call to the decorated function."""

    @functools.wraps(func)           # preserves __name__, __doc__, __annotations__
    def wrapper(*args, **kwargs):
        print(f"  [LOG] Calling {func.__name__} with args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"  [LOG] {func.__name__} returned {result!r}")
        return result

    return wrapper

@log_calls
def add(a: int, b: int) -> int:
    """Return the sum of a and b."""
    return a + b

print("\n" + "=" * 55)
print("2. functools.wraps")
print("=" * 55)
add(3, 5)
# Without @functools.wraps:  add.__name__ would be 'wrapper'
print(f"add.__name__ = {add.__name__}")   # 'add' — preserved by wraps
print(f"add.__doc__  = {add.__doc__!r}")  # preserved too


# ─────────────────────────────────────────────────────────────────────────────
# 3. @property and @property.setter
#    Lets you expose attribute-style access while running logic (validation,
#    computation) behind the scenes.
# ─────────────────────────────────────────────────────────────────────────────

class Temperature:
    """Store temperature internally in Celsius; expose Fahrenheit via property."""

    def __init__(self, celsius: float) -> None:
        self._celsius = celsius     # convention: _ means "internal, not for direct use"

    @property
    def celsius(self) -> float:
        """Read access: temp.celsius"""
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        """Write access with validation: temp.celsius = 25"""
        if value < -273.15:
            raise ValueError(f"Temperature below absolute zero: {value}")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:
        """Computed property — no setter, so it's read-only."""
        return self._celsius * 9/5 + 32

print("\n" + "=" * 55)
print("3. @property and @property.setter")
print("=" * 55)

temp = Temperature(100)
print(f"Boiling point: {temp.celsius}°C = {temp.fahrenheit}°F")

temp.celsius = 0
print(f"Freezing point: {temp.celsius}°C = {temp.fahrenheit}°F")

try:
    temp.celsius = -999   # triggers the setter's validation
except ValueError as e:
    print(f"Error: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# 4. @staticmethod and @classmethod
# ─────────────────────────────────────────────────────────────────────────────

class MathHelper:
    PI = 3.14159265

    @staticmethod
    def is_even(n: int) -> bool:
        """No access to class or instance — just a utility grouped in the class."""
        return n % 2 == 0

    @classmethod
    def circle_area(cls, radius: float) -> float:
        """Has access to the class (cls) but not to any instance.
        Useful as an alternative constructor or when behaviour depends on class data."""
        return cls.PI * radius ** 2

    @classmethod
    def from_diameter(cls, diameter: float) -> "MathHelper":
        """Alternative constructor pattern — create an instance a different way."""
        obj = cls()
        obj.radius = diameter / 2
        return obj

print("\n" + "=" * 55)
print("4. @staticmethod and @classmethod")
print("=" * 55)

print(f"is_even(4)        = {MathHelper.is_even(4)}")
print(f"circle_area(5)    = {MathHelper.circle_area(5):.4f}")
m = MathHelper.from_diameter(10)
print(f"from_diameter(10) → radius = {m.radius}")


# ─────────────────────────────────────────────────────────────────────────────
# 5. @timer — a practical decorator
#    Measures and prints how long a function takes to run.
# ─────────────────────────────────────────────────────────────────────────────

def timer(func):
    """Decorator that prints the execution time of the wrapped function."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start  = time.perf_counter()          # high-resolution timer
        result = func(*args, **kwargs)
        end    = time.perf_counter()
        elapsed_ms = (end - start) * 1000
        print(f"  [TIMER] {func.__name__} took {elapsed_ms:.3f} ms")
        return result

    return wrapper

@timer
def slow_sum(n: int) -> int:
    """Sum numbers 0..n — intentionally the slow way to show the timer."""
    return sum(range(n))

@timer
def compute_primes(limit: int) -> list[int]:
    """Sieve of Eratosthenes."""
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(math.sqrt(limit)) + 1):
        if sieve[i]:
            for j in range(i*i, limit+1, i):
                sieve[j] = False
    return [i for i, is_prime in enumerate(sieve) if is_prime]

print("\n" + "=" * 55)
print("5. @timer decorator")
print("=" * 55)

result = slow_sum(10_000_000)
print(f"  sum = {result}")

primes = compute_primes(100_000)
print(f"  found {len(primes)} primes up to 100,000")


# ─────────────────────────────────────────────────────────────────────────────
# 6. @retry(times=N) — a decorator that takes arguments
#    To pass arguments to a decorator, you need a third layer of nesting:
#    retry(times=3) returns a decorator, which wraps the function.
# ─────────────────────────────────────────────────────────────────────────────

def retry(times: int = 3, exceptions: tuple = (Exception,)):
    """Retry a function up to `times` times if it raises one of `exceptions`.

    Usage:
        @retry(times=3, exceptions=(ConnectionError, TimeoutError))
        def fetch_data(): ...
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    print(f"  [RETRY] {func.__name__} attempt {attempt}/{times} failed: {e}")
            # All attempts exhausted — re-raise the last exception
            raise last_exception
        return wrapper

    return decorator

# Simulate an unreliable function that fails the first two times
_call_count = 0

@retry(times=3, exceptions=(RuntimeError,))
def unreliable_fetch(url: str) -> str:
    global _call_count
    _call_count += 1
    if _call_count < 3:
        raise RuntimeError(f"Connection refused (attempt {_call_count})")
    return f"<html>...content from {url}...</html>"

print("\n" + "=" * 55)
print("6. @retry(times=3) — decorator with arguments")
print("=" * 55)

try:
    html = unreliable_fetch("https://example.com")
    print(f"  Success: {html[:40]}...")
except RuntimeError as e:
    print(f"  All retries failed: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a @memoize decorator that caches the return value of a function
#    based on its arguments. Test it on a recursive Fibonacci function and
#    compare the speed with and without it.
#
# 2. Write a @validate_positive decorator that raises ValueError if any
#    argument to the wrapped function is negative or zero.
# ─────────────────────────────────────────────────────────────────────────────
