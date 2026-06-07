"""
Lesson 03: Dunder (Magic) Methods
Module 05 — Python Intermediate and OOP

Dunder methods (double-underscore on both sides, e.g. __add__) are hooks
that Python calls automatically when you use operators or built-in functions.
Implementing them lets your custom objects behave just like built-in types.

  len(cart)       → calls cart.__len__()
  v1 + v2         → calls v1.__add__(v2)
  item in cart    → calls cart.__contains__(item)
  repr(v)         → calls v.__repr__()
  cart[0]         → calls cart.__getitem__(0)
  for item in cart → calls cart.__iter__()
"""

from __future__ import annotations   # lets us use 'Vector' in type hints inside the class
import math


# ─────────────────────────────────────────────────────────────────────────────
# VECTOR — a 2D mathematical vector
# Demonstrates arithmetic and comparison dunders
# ─────────────────────────────────────────────────────────────────────────────

class Vector:
    """2D vector with full operator support via dunder methods."""

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    # ── String representations ──────────────────────────────────────────────

    def __repr__(self) -> str:
        """Developer-facing string. Goal: repr(obj) should ideally be
        something you could paste back into Python to recreate the object."""
        return f"Vector({self.x}, {self.y})"

    def __str__(self) -> str:
        """User-facing string. Called by print() and str().
        If __str__ is not defined, Python falls back to __repr__."""
        return f"({self.x}, {self.y})"

    # ── Arithmetic operators ─────────────────────────────────────────────────

    def __add__(self, other: Vector) -> Vector:
        """v1 + v2  →  component-wise addition."""
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector) -> Vector:
        """v1 - v2  →  component-wise subtraction."""
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Vector:
        """v * scalar  →  scale the vector. Note: this handles v * 3."""
        return Vector(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: float) -> Vector:
        """scalar * v  →  Python tries v.__mul__(scalar) first; if that
        returns NotImplemented, it tries scalar.__rmul__(v). We define
        __rmul__ so that 3 * v works the same as v * 3."""
        return self.__mul__(scalar)

    def __neg__(self) -> Vector:
        """-v  →  negate both components."""
        return Vector(-self.x, -self.y)

    def __abs__(self) -> float:
        """abs(v)  →  the magnitude (length) of the vector."""
        return math.sqrt(self.x ** 2 + self.y ** 2)

    # ── Comparison operators ────────────────────────────────────────────────

    def __eq__(self, other: object) -> bool:
        """v1 == v2  →  True if both components match.
        We check isinstance to avoid comparing with unrelated types."""
        if not isinstance(other, Vector):
            return NotImplemented   # tells Python to try the other operand's __eq__
        return self.x == other.x and self.y == other.y

    def __lt__(self, other: Vector) -> bool:
        """v1 < v2  →  compare by magnitude. Enables sorting a list of vectors."""
        return abs(self) < abs(other)

    def __le__(self, other: Vector) -> bool:
        """v1 <= v2"""
        return abs(self) <= abs(other)

    # ── Sequence-like behaviour ─────────────────────────────────────────────

    def __len__(self) -> int:
        """len(v)  →  a 2D vector always has 2 components."""
        return 2

    def __iter__(self):
        """for component in v:  →  yield x, then y.
        Also enables: x, y = v  (tuple unpacking)."""
        yield self.x
        yield self.y

    def __getitem__(self, index: int) -> float:
        """v[0] → x,  v[1] → y.  Allows indexing like a sequence."""
        return (self.x, self.y)[index]

    def __contains__(self, value: float) -> bool:
        """value in v  →  True if value matches x or y."""
        return value == self.x or value == self.y

    # ── Helper ──────────────────────────────────────────────────────────────

    def dot(self, other: Vector) -> float:
        """Dot product (not a dunder, just a useful method)."""
        return self.x * other.x + self.y * other.y


# ─────────────────────────────────────────────────────────────────────────────
# SHOPPING CART — a container class
# Demonstrates container dunders
# ─────────────────────────────────────────────────────────────────────────────

class ShoppingCart:
    """A cart that holds (name, price) tuples with container dunder support."""

    def __init__(self) -> None:
        self._items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        self._items.append((name, price))

    # ── String representations ──────────────────────────────────────────────

    def __repr__(self) -> str:
        return f"ShoppingCart({self._items!r})"

    def __str__(self) -> str:
        if not self._items:
            return "ShoppingCart (empty)"
        lines = [f"  {name}: ${price:.2f}" for name, price in self._items]
        total = sum(price for _, price in self._items)
        lines.append(f"  ─────────────")
        lines.append(f"  Total: ${total:.2f}")
        return "ShoppingCart:\n" + "\n".join(lines)

    # ── Container behaviour ──────────────────────────────────────────────────

    def __len__(self) -> int:
        """len(cart)  →  number of items."""
        return len(self._items)

    def __contains__(self, name: str) -> bool:
        """'Milk' in cart  →  True if any item has that name."""
        return any(item_name == name for item_name, _ in self._items)

    def __iter__(self):
        """for item in cart:  →  yields each (name, price) tuple."""
        return iter(self._items)

    def __getitem__(self, index: int) -> tuple[str, float]:
        """cart[0]  →  first item."""
        return self._items[index]

    # ── Arithmetic ───────────────────────────────────────────────────────────

    def __add__(self, other: ShoppingCart) -> ShoppingCart:
        """cart1 + cart2  →  merge two carts into a new one."""
        merged = ShoppingCart()
        merged._items = self._items + other._items
        return merged

    def __eq__(self, other: object) -> bool:
        """Two carts are equal if they contain the same items in the same order."""
        if not isinstance(other, ShoppingCart):
            return NotImplemented
        return self._items == other._items


# ─────────────────────────────────────────────────────────────────────────────
# DEMONSTRATION
# ─────────────────────────────────────────────────────────────────────────────

print("=" * 55)
print("Vector — arithmetic and comparison dunders")
print("=" * 55)

v1 = Vector(3, 4)
v2 = Vector(1, 2)

# __repr__ and __str__
print(f"repr: {repr(v1)}")       # Vector(3, 4)
print(f"str:  {str(v1)}")        # (3, 4)
print(f"print calls str: ", end=""); print(v1)

# Arithmetic — each operator invisibly calls a dunder method
print(f"\nv1 + v2   = {v1 + v2}")    # __add__
print(f"v1 - v2   = {v1 - v2}")    # __sub__
print(f"v1 * 3    = {v1 * 3}")     # __mul__
print(f"3 * v1    = {3 * v1}")     # __rmul__
print(f"-v1       = {-v1}")        # __neg__
print(f"abs(v1)   = {abs(v1):.2f}") # __abs__ — magnitude of (3,4) is 5.0

# Comparison
print(f"\nv1 == v1  = {v1 == v1}")   # True  — __eq__
print(f"v1 == v2  = {v1 == v2}")   # False
print(f"v1 < v2   = {v1 < v2}")    # False — |v1|=5, |v2|≈2.24 — __lt__

# Sorting uses __lt__
vectors = [Vector(3, 4), Vector(1, 0), Vector(2, 2)]
sorted_v = sorted(vectors)
print(f"\nSorted by magnitude: {sorted_v}")

# Sequence behaviour
print(f"\nlen(v1)   = {len(v1)}")    # __len__
print(f"v1[0]     = {v1[0]}")      # __getitem__
print(f"3 in v1   = {3 in v1}")    # __contains__
print(f"9 in v1   = {9 in v1}")

# __iter__ enables unpacking and for-loops
x, y = v1    # tuple unpacking via __iter__
print(f"\nUnpacking: x={x}, y={y}")
print("Iterating:", end=" ")
for component in v1:
    print(component, end=" ")
print()


print("\n" + "=" * 55)
print("ShoppingCart — container dunders")
print("=" * 55)

cart1 = ShoppingCart()
cart1.add("Milk",   2.99)
cart1.add("Bread",  3.49)
cart1.add("Cheese", 5.99)

cart2 = ShoppingCart()
cart2.add("Apples", 1.50)
cart2.add("Yogurt", 4.25)

# __str__
print(cart1)

# __len__
print(f"\nItems in cart1: {len(cart1)}")   # __len__

# __contains__
print(f"'Milk' in cart1:   {'Milk' in cart1}")    # __contains__ True
print(f"'Butter' in cart1: {'Butter' in cart1}")  # False

# __getitem__
name, price = cart1[0]
print(f"\nFirst item: {name} (${price:.2f})")    # __getitem__

# __iter__
print("\nAll items (via for-loop + __iter__):")
for name, price in cart1:
    print(f"  {name}: ${price:.2f}")

# __add__
combined = cart1 + cart2   # __add__
print(f"\nCombined cart ({len(combined)} items):")
print(combined)

# __eq__
cart3 = ShoppingCart()
cart3.add("Milk",   2.99)
cart3.add("Bread",  3.49)
cart3.add("Cheese", 5.99)
print(f"cart1 == cart3: {cart1 == cart3}")   # True — same contents
print(f"cart1 == cart2: {cart1 == cart2}")   # False


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a __hash__ method to Vector so that vectors can be used as dictionary
#    keys. (Hint: return hash((self.x, self.y)). Note: when you define __eq__,
#    Python sets __hash__ to None by default, so this is necessary.)
#
# 2. Add a __mul__ overload to ShoppingCart that applies a discount:
#    cart * 0.9 should return a new cart with all prices reduced by 10%.
# ─────────────────────────────────────────────────────────────────────────────
