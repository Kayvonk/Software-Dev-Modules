# Functions

## What You'll Learn

- How to define and call functions with `def`
- Positional vs keyword arguments, and default parameter values
- `*args` and `**kwargs` for flexible function signatures
- Type hints: optional but valuable documentation
- Lambda functions for simple one-liners
- Python's LEGB scope rule: where variables are found

---

## Explanation

A function is a **named, reusable piece of logic**. Without functions, every program would be one enormous block of code — impossible to read, test, or reuse.

The core principle: **Don't Repeat Yourself (DRY)**. If you write the same logic in two places, what happens when you find a bug? You have to find and fix every copy. Functions solve this: write once, call everywhere.

---

## Key Concepts

### Defining a Function

```python
def function_name(parameter1, parameter2):
    """Docstring: explain what this function does."""
    result = parameter1 + parameter2
    return result
```

- `def` — keyword that starts a function definition
- Indented body — the code that runs when the function is called
- `return` — sends a value back to the caller; without it, `None` is returned
- Docstring — triple-quoted string on the first line; use `help(func)` to read it

### Arguments

```python
def greet(name, greeting="Hello"):  # 'greeting' has a default
    return f"{greeting}, {name}!"

greet("Alice")             # positional: "Hello, Alice!"
greet("Bob", "Hi")         # positional: "Hi, Bob!"
greet(greeting="Hey", name="Charlie")  # keyword — order doesn't matter
```

**Default argument gotcha:** never use a mutable object (list, dict) as a default:

```python
# WRONG — the list is shared across all calls!
def append_to(item, lst=[]):
    lst.append(item)
    return lst

# RIGHT — use None and create inside the function
def append_to(item, lst=None):
    if lst is None:
        lst = []
    lst.append(item)
    return lst
```

### *args and **kwargs

```python
def add_all(*args):      # args is a tuple of all positional arguments
    return sum(args)

add_all(1, 2, 3)         # 6
add_all(10, 20, 30, 40)  # 100

def display(**kwargs):   # kwargs is a dict of all keyword arguments
    for k, v in kwargs.items():
        print(f"{k}: {v}")

display(name="Alice", age=30)
```

Unpack a list/dict when calling:

```python
nums = [1, 2, 3]
add_all(*nums)           # unpacks as positional args

config = {"width": 800, "height": 600}
display(**config)        # unpacks as keyword args
```

### Type Hints

```python
def calculate_area(width: float, height: float) -> float:
    """Return the area of a rectangle."""
    return width * height
```

Python does **not** enforce these at runtime. They are documentation for humans and static analysers (mypy, Pyright). In larger codebases, they are invaluable.

### Multiple Return Values

Python functions can return multiple values as a tuple:

```python
def divmod_custom(a, b):
    return a // b, a % b    # returns a tuple

quotient, remainder = divmod_custom(17, 5)
```

### Lambda

```python
square = lambda x: x ** 2   # equivalent to: def square(x): return x ** 2

# Most useful as a sorting key
names = ["Charlie", "Alice", "Bob"]
names.sort(key=lambda name: len(name))   # sort by length
```

### LEGB Scope

When Python looks up a name, it searches:

1. **L**ocal — inside the current function
2. **E**nclosing — outer function (for nested functions)
3. **G**lobal — module level
4. **B**uilt-in — `len`, `print`, `range`, etc.

```python
x = "global"

def outer():
    x = "enclosing"
    def inner():
        x = "local"
        print(x)    # "local"
    inner()
    print(x)        # "enclosing"

outer()
print(x)            # "global"
```

Modifying global variables from inside a function requires the `global` keyword (use sparingly — it makes code hard to reason about):

```python
count = 0
def increment():
    global count
    count += 1
```

---

## Try It

```bash
python main.py
```

In the REPL:

```python
>>> def square(x): return x**2
>>> list(map(square, [1, 2, 3, 4, 5]))
[1, 4, 9, 16, 25]

>>> sorted(["banana", "apple", "kiwi"], key=len)
['kiwi', 'apple', 'banana']
```

---

## Summary

- `def name(params): body` defines a function; `name(args)` calls it
- Default arguments make parameters optional: `def f(x, y=10)`
- `*args` collects extra positional args into a tuple; `**kwargs` collects keyword args into a dict
- Type hints (`x: int, -> str`) document intent but are not enforced at runtime
- `lambda x: expr` creates a small anonymous function — best used as a callback/key
- LEGB: Python looks for names Local → Enclosing → Global → Built-in
