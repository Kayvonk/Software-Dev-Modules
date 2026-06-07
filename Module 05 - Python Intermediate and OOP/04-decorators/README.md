# Decorators

## What You'll Learn

- What a decorator is and how Python's `@` syntax works
- How to write a decorator from scratch using nested functions
- Why `functools.wraps` matters
- How `@property`, `@staticmethod`, and `@classmethod` work
- How to build a `@timer` decorator and a `@retry` decorator that takes arguments

## Explanation

A decorator is a function that receives another function and returns a replacement
for it — usually a "wrapper" that adds behaviour before and/or after the original runs.

Because Python functions are first-class objects, you can pass them to other functions,
return them from functions, and store them in variables. Decorators exploit this fully.

The `@my_decorator` syntax is purely cosmetic sugar:

```python
@my_decorator
def greet(): ...

# is 100% equivalent to:
def greet(): ...
greet = my_decorator(greet)
```

Decorators are everywhere in Python: `@property`, `@staticmethod`, `@classmethod`,
`@functools.lru_cache`, `@dataclass`, Flask's `@app.route`, pytest's `@pytest.fixture`.

## Key Concepts

**The core pattern — a wrapper function:**

```python
def shout(func):
    def wrapper(*args, **kwargs):        # *args/**kwargs = accept any signature
        result = func(*args, **kwargs)   # call the original
        return result.upper()            # add behaviour
    return wrapper                       # return the wrapper, not the result

@shout
def greet(name: str) -> str:
    return f"hello, {name}"

greet("world")   # "HELLO, WORLD"
```

**`functools.wraps` — preserve the wrapped function's identity:**

```python
import functools

def log_calls(func):
    @functools.wraps(func)         # copies __name__, __doc__, __annotations__
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

# Without @functools.wraps:  greet.__name__ == "wrapper"  (broken)
# With    @functools.wraps:  greet.__name__ == "greet"    (correct)
```

**`@property` — attribute-style access with logic:**

```python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self._celsius = celsius

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("Below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:       # read-only computed property
        return self._celsius * 9/5 + 32

temp = Temperature(100)
temp.celsius = 0        # calls the setter
print(temp.fahrenheit)  # 32.0 — calls the getter
```

**`@staticmethod` vs `@classmethod`:**

```python
class MyClass:
    class_var = 42

    @staticmethod
    def utility(x):
        # No access to class or instance — just a namespaced function
        return x * 2

    @classmethod
    def from_string(cls, s: str) -> "MyClass":
        # cls is the class itself — use for alternative constructors
        obj = cls()
        obj.value = int(s)
        return obj
```

**`@timer` — wrapping for measurement:**

```python
import time, functools

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start  = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {(time.perf_counter()-start)*1000:.1f} ms")
        return result
    return wrapper

@timer
def slow_function():
    time.sleep(0.1)
```

**Decorators with arguments — three levels of nesting:**

```python
def retry(times: int = 3):
    def decorator(func):               # the actual decorator
        @functools.wraps(func)
        def wrapper(*args, **kwargs):  # the wrapper
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == times - 1:
                        raise
            return None
        return wrapper
    return decorator                   # retry(3) returns the decorator

@retry(times=3)
def fetch():
    ...
```

## Try It

```
python main.py
```

Experiment in the REPL:

```python
# Stack multiple decorators — they apply bottom-up
@log_calls
@timer
def compute(n):
    return sum(range(n))

compute(1_000_000)
# timer fires first (inner), then log_calls fires (outer)
```

## Summary

| Decorator | What it does |
|---|---|
| Custom `@my_decorator` | Wraps a function to add behaviour |
| `@functools.wraps` | Preserves the original function's metadata |
| `@property` | Getter: run code on attribute read |
| `@prop.setter` | Setter: run code (e.g. validation) on attribute write |
| `@staticmethod` | Method with no `self` or `cls` — just a namespaced function |
| `@classmethod` | Method that receives the class as `cls` — good for alt constructors |
| Decorator with args | Three levels of nesting: factory → decorator → wrapper |

The mental model: a decorator is a function transformer. You hand it a function,
it hands back a new, enhanced function.
