# Lesson 05 — TDD Basics

## What You'll Learn
The Test-Driven Development (TDD) workflow: write a failing test first, then write the minimum code to make it pass, then refactor.

---

## 1. What Is TDD?

Test-Driven Development is a practice where you write tests **before** writing implementation code.

The cycle is called **Red → Green → Refactor**:

1. **Red** — Write a test for functionality that doesn't exist yet. It fails (red).
2. **Green** — Write the minimum code to make the test pass. It passes (green).
3. **Refactor** — Clean up the code while keeping tests green.

Repeat for every small piece of behavior.

---

## 2. Why TDD?

- Forces you to think about the interface before the implementation
- You always have test coverage — it's impossible to forget to test
- Failing tests are a clear signal of missing behavior
- Refactoring is safe because tests catch regressions immediately
- Design tends to be simpler — you only build what's needed to pass tests

---

## 3. A Complete TDD Walkthrough

We'll build a `ShoppingCart` class step by step.

### Iteration 1: Red

Write a test for something that doesn't exist:

```python
# test_cart.py
from cart import ShoppingCart

def test_new_cart_is_empty():
    cart = ShoppingCart()
    assert cart.total() == 0
```

Run it:
```bash
pytest test_cart.py
# ERROR: ModuleNotFoundError: No module named 'cart'
```

### Iteration 1: Green

Write the minimum code:

```python
# cart.py
class ShoppingCart:
    def total(self):
        return 0
```

```bash
pytest test_cart.py  # PASSED
```

### Iteration 2: Red

Add a test for adding items:

```python
def test_add_item_increases_total():
    cart = ShoppingCart()
    cart.add("apple", price=1.50, quantity=2)
    assert cart.total() == 3.00
```

Run: **FAILS** — `add` doesn't exist.

### Iteration 2: Green

```python
class ShoppingCart:
    def __init__(self):
        self._items = []

    def add(self, name, price, quantity=1):
        self._items.append({"name": name, "price": price, "quantity": quantity})

    def total(self):
        return sum(item["price"] * item["quantity"] for item in self._items)
```

Run: **PASSES**

### Iteration 3: Red

Test for applying a discount:

```python
def test_apply_discount():
    cart = ShoppingCart()
    cart.add("book", price=20.00)
    cart.apply_discount(10)  # 10% off
    assert cart.total() == 18.00
```

Run: **FAILS** — `apply_discount` doesn't exist.

### Iteration 3: Green

```python
def apply_discount(self, percent):
    self._discount = percent / 100

def total(self):
    subtotal = sum(item["price"] * item["quantity"] for item in self._items)
    return subtotal * (1 - getattr(self, "_discount", 0))
```

### Iteration 3: Refactor

Clean up the discount initialization:

```python
def __init__(self):
    self._items = []
    self._discount = 0.0

def apply_discount(self, percent):
    self._discount = percent / 100

def total(self):
    subtotal = sum(item["price"] * item["quantity"] for item in self._items)
    return subtotal * (1 - self._discount)
```

All tests still pass after refactoring.

---

## 4. Red → Green → Refactor Rules

| Phase | Rule |
|-------|------|
| Red | Write ONE failing test for the next piece of behavior |
| Green | Write the MINIMUM code to make it pass — no more |
| Refactor | Improve the code; never add new behavior |

**Never write implementation without a failing test first.**  
**Never add more code than needed to pass the current test.**

---

## 5. Running the Example

```bash
cd example/
pytest -v
```

Expected output:
```
test_cart.py::test_new_cart_is_empty PASSED
test_cart.py::test_add_item_increases_total PASSED
test_cart.py::test_add_multiple_items PASSED
test_cart.py::test_apply_discount PASSED
test_cart.py::test_discount_zero_by_default PASSED
test_cart.py::test_quantity_defaults_to_one PASSED
```

---

## 6. When NOT to Use TDD Strictly

TDD works best for:
- Business logic with clear requirements
- Algorithms and data transformations
- Anything with defined input/output contracts

TDD is less natural for:
- Exploratory prototyping (figure out the shape first, add tests after)
- UI layout and visual behavior
- Integrations with external services you're still learning

Even when you don't do strict TDD, writing tests immediately after you implement a small piece of behavior gets you most of the benefit.

---

## Key Takeaways

- TDD is **Red → Green → Refactor** — always in that order
- Write ONE test at a time, for ONE behavior at a time
- Green phase: write the simplest possible code that passes — don't over-engineer
- Refactor phase: improve code quality without adding features
- TDD keeps your codebase covered by default and makes refactoring safe
