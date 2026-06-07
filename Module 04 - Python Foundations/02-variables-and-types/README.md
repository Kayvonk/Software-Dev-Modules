# Variables and Types

## What You'll Learn

- Python's four fundamental built-in types: `int`, `float`, `str`, `bool`
- The difference between static typing (Java/C#) and dynamic typing (Python)
- How to inspect types with `type()` and identities with `id()`
- How to convert between types (type coercion)
- What `None` means and how truthy/falsy values work

---

## Explanation

### Variables as Labels

In Python, a variable is not a box that holds a value — it is a **label** that points to a value. The value lives somewhere in memory; the variable is just a name for it.

```python
x = 42       # the label 'x' now points to the integer object 42
y = x        # 'y' points to the SAME object as 'x'
x = 100      # 'x' now points to 100; 'y' still points to 42
```

This is why Python is called a "dynamically typed" language: the type belongs to the value, not the variable. You can reassign a variable to point to a completely different type at any time.

### Dynamic Typing vs Static Typing

In statically typed languages (Java, C#, C++), the type is declared with the variable:

```java
// Java — type declared at compile time, cannot change
int age = 25;
String name = "Alice";
age = "hello";   // COMPILE ERROR
```

In Python:

```python
# Python — type follows the value, not the variable
age = 25
age = "hello"    # perfectly valid — now age points to a string
```

Static typing catches errors earlier (at compile time). Dynamic typing is faster to write and more flexible. Both have their place — Python 3.5+ introduced optional **type hints** to get some benefits of static typing without losing the flexibility.

---

## Key Concepts

### The Four Core Types

```python
# int — arbitrary precision whole numbers
population = 8_100_000_000   # underscores for readability

# float — IEEE 754 double precision (64-bit)
pi = 3.141592653589793
avogadro = 6.022e23          # scientific notation

# str — immutable sequence of Unicode characters
name = "Alice"
also_valid = 'single quotes work too'

# bool — a subclass of int (True == 1, False == 0)
is_valid = True
```

### Inspecting Types

```python
x = 3.14
print(type(x))          # <class 'float'>
print(type(x).__name__) # 'float'  (just the name)
print(isinstance(x, float))  # True
print(isinstance(x, (int, float)))  # True — checks multiple types
```

### Type Conversion

```python
int("42")       # 42        — string to integer
float("3.14")   # 3.14      — string to float
str(100)        # "100"     — integer to string
int(3.9)        # 3         — truncates (does NOT round)
round(3.9)      # 4         — rounds to nearest
bool(0)         # False     — zero is falsy
bool("hello")   # True      — non-empty string is truthy
```

### None

`None` is Python's way of saying "no value". It is not `0`, not `""`, not `False` — it is its own type:

```python
result = None
if result is None:        # use 'is None', not '== None'
    print("not set yet")
```

### Truthy and Falsy

Every object has a boolean interpretation. These are **falsy**:

```python
None    0    0.0    ""    []    {}    set()    ()
```

Everything else is **truthy**. This lets you write concise conditions:

```python
name = input("Enter name: ")
if name:                   # same as: if name != ""
    print(f"Hello, {name}")
```

---

## Try It

Run the script: `python main.py`

Then in the REPL, try:

```python
>>> type(True)
<class 'bool'>
>>> isinstance(True, int)
True
>>> True + True + True
3
>>> int(True), int(False)
(1, 0)
```

---

## Summary

- Python's built-in types: `int`, `float`, `str`, `bool`, `None`
- Variables are labels pointing to values; types belong to values, not variables
- `type()` reveals the type of any object at runtime
- Convert between types explicitly: `int()`, `float()`, `str()`, `bool()`
- `None` means absence of a value; check it with `is None`
- Falsy values: `None`, `0`, `0.0`, `""`, `[]`, `{}`, `()`, `False`
