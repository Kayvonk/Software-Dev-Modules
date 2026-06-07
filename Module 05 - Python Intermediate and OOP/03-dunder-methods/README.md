# Dunder (Magic) Methods

## What You'll Learn

- What dunder methods are and why Python calls them automatically
- The difference between `__repr__` and `__str__`
- How to make objects support `+`, `==`, `<`, `len()`, `in`, and indexing
- How to make objects iterable (`for x in obj`)
- How to make objects work with `sorted()` and comparisons

## Explanation

Dunder methods (short for *double-underscore*) are special method names that Python
calls behind the scenes when you use operators or built-in functions. They are not
magic — they are just a naming convention that Python recognises.

When you write `v1 + v2`, Python looks for `v1.__add__(v2)`. When you write
`len(cart)`, Python calls `cart.__len__()`. When you write `print(obj)`, Python
calls `str(obj)`, which calls `obj.__str__()`.

By implementing these methods on your own classes, you give your objects the same
ergonomic interface as built-in types like `list`, `dict`, and `int`.

## Key Concepts

**`__repr__` vs `__str__`:**

```python
class Vector:
    def __repr__(self) -> str:
        # Developer-facing: aim to be unambiguous and reproducible
        return f"Vector({self.x}, {self.y})"

    def __str__(self) -> str:
        # User-facing: aim to be readable
        return f"({self.x}, {self.y})"

v = Vector(3, 4)
repr(v)   # "Vector(3, 4)"  — used in the REPL, inside containers
str(v)    # "(3, 4)"        — used by print()
print(v)  # (3, 4)
```

**Arithmetic operators:**

```python
def __add__(self, other: Vector) -> Vector:
    return Vector(self.x + other.x, self.y + other.y)

def __rmul__(self, scalar: float) -> Vector:
    # Called when Python tries  scalar * obj  and scalar doesn't know how
    return self.__mul__(scalar)
```

**Comparison and sorting:**

```python
def __eq__(self, other: object) -> bool:
    if not isinstance(other, Vector):
        return NotImplemented   # let Python try the other side
    return self.x == other.x and self.y == other.y

def __lt__(self, other: Vector) -> bool:
    return abs(self) < abs(other)   # abs() calls __abs__

# With __lt__ defined, sorted() works automatically:
sorted([Vector(3,4), Vector(1,0), Vector(2,2)])
```

**Container behaviour:**

```python
def __len__(self) -> int:      # len(obj)
    return len(self._items)

def __contains__(self, x) -> bool:   # x in obj
    return x in self._items

def __getitem__(self, i):             # obj[i]
    return self._items[i]

def __iter__(self):                   # for x in obj: / x, y = obj
    return iter(self._items)
```

**Merging containers with `__add__`:**

```python
def __add__(self, other: ShoppingCart) -> ShoppingCart:
    merged = ShoppingCart()
    merged._items = self._items + other._items
    return merged

cart1 + cart2   # returns a new merged ShoppingCart
```

**Full dunder reference:**

| Syntax | Dunder called |
|---|---|
| `repr(obj)` | `__repr__` |
| `print(obj)` / `str(obj)` | `__str__` |
| `len(obj)` | `__len__` |
| `obj + other` | `__add__` |
| `other + obj` | `__radd__` |
| `obj * n` | `__mul__` |
| `n * obj` | `__rmul__` |
| `-obj` | `__neg__` |
| `abs(obj)` | `__abs__` |
| `obj == other` | `__eq__` |
| `obj < other` | `__lt__` |
| `x in obj` | `__contains__` |
| `obj[i]` | `__getitem__` |
| `for x in obj` | `__iter__` |
| `with obj` | `__enter__`, `__exit__` |

## Try It

```
python main.py
```

Try these in the Python REPL after running:

```python
from main import Vector
v = Vector(3, 4)
list(v)          # [3, 4]  — thanks to __iter__
x, y = v         # tuple unpacking via __iter__
sorted([Vector(3,4), Vector(1,0)])
```

## Summary

Dunder methods are the mechanism that makes Python operators work on custom objects.
You don't *call* them directly — you implement them and let Python call them.
The key rule: return `NotImplemented` (not `raise`) when a comparison or operation
doesn't apply, so Python can try the reflected method on the other operand.
