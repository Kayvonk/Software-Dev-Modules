# Testing with pytest

## What You'll Learn

- Why tests are worth writing (not just "to pass CI")
- The basic pytest pattern: `assert`, `pytest.raises`
- `@pytest.fixture` — reusable setup code
- `@pytest.mark.parametrize` — data-driven tests
- The built-in `tmp_path` fixture for file I/O tests
- `setup_method` / `teardown_method` for class-level setup
- `pytest.approx` for floating-point comparisons

## Explanation

Tests are executable specifications. A test file answers the question:
*"What should this code do, and what should happen when it is misused?"*

Good tests:
- Catch bugs before users do
- Document the expected behaviour (better than comments — they run)
- Make refactoring safe (change the internals, tests tell you if it still works)
- Force you to design clean, small, testable functions

pytest is the industry-standard Python test framework. It uses plain `assert`
statements (no `self.assertEqual` boilerplate) and automatically discovers
any function or method named `test_*` in files named `test_*.py`.

## Key Concepts

**Basic test:**

```python
def test_add():
    calc = Calculator()
    assert calc.add(3, 4) == 7   # fails with a detailed diff if wrong
```

**`pytest.raises` — test that exceptions are raised:**

```python
def test_divide_by_zero():
    calc = Calculator()
    with pytest.raises(ZeroDivisionError):
        calc.divide(5, 0)

# Check the message too:
with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
    calc.divide(5, 0)

# Inspect the exception object:
with pytest.raises(InsufficientFundsError) as exc_info:
    account.withdraw(9999)
assert exc_info.value.requested == 9999
```

**`@pytest.fixture` — reusable setup:**

```python
@pytest.fixture
def alice():
    return BankAccount("Alice", 100.0)

def test_deposit(alice):          # pytest injects alice automatically
    alice.deposit(50)
    assert alice.balance == 150.0

def test_withdraw(alice):         # each test gets a fresh BankAccount
    alice.withdraw(30)
    assert alice.balance == 70.0
```

Fixtures can depend on other fixtures:

```python
@pytest.fixture
def funded_calc(calc):   # depends on the `calc` fixture
    return calc          # could do setup here
```

**`@pytest.mark.parametrize` — one test, many inputs:**

```python
@pytest.mark.parametrize("a, b, expected", [
    (1,  1,  2),
    (0,  0,  0),
    (-1, 1,  0),
    (100, -100, 0),
])
def test_add(calc, a, b, expected):
    assert calc.add(a, b) == expected
# pytest runs this as 4 separate named test cases
```

**`pytest.approx` — floating-point comparisons:**

```python
# WRONG — may fail due to IEEE 754 representation
assert 0.1 + 0.2 == 0.3

# CORRECT — approx allows a tiny relative tolerance by default
assert 0.1 + 0.2 == pytest.approx(0.3)
assert calc.divide(7, 2) == pytest.approx(3.5)
```

**`tmp_path` — built-in fixture for temporary files:**

```python
def test_write_and_read(tmp_path):
    f = tmp_path / "output.txt"   # tmp_path is a pathlib.Path
    f.write_text("Hello!")
    assert f.read_text() == "Hello!"
# directory is cleaned up automatically after the test
```

**Grouping tests in classes:**

```python
class TestCalculator:
    def test_add(self, calc): ...      # same fixtures work in classes
    def test_divide(self, calc): ...

class TestBankAccount:
    def test_deposit(self, alice): ...
```

**`setup_method` / `teardown_method`:**

```python
class TestWithSetup:
    def setup_method(self):      # runs before EACH test method
        self.calc = Calculator()

    def teardown_method(self):   # runs after EACH test method
        pass                     # cleanup here

    def test_add(self):
        assert self.calc.add(1, 1) == 2
```

## Try It

Install pytest if needed:

```
pip install pytest
```

Run the full suite:

```
pytest test_main.py -v
```

Run a specific test:

```
pytest test_main.py::TestCalculator::test_divide_by_zero -v
```

Run with coverage (install pytest-cov first):

```
pip install pytest-cov
pytest --cov=main test_main.py
```

Run all tests in this lesson's directory and see a summary:

```
pytest -v --tb=short
```

## Summary

| Concept | Purpose |
|---|---|
| `assert expr` | Fail the test if expr is False — pytest shows a full diff |
| `pytest.raises(ExcType)` | Assert that a specific exception is raised |
| `@pytest.fixture` | Reusable setup; injected by name into test parameters |
| `@pytest.mark.parametrize` | Run one test function with many different inputs |
| `tmp_path` | Built-in fixture for temporary directories, cleaned up after each test |
| `pytest.approx` | Compare floats with a tolerance |
| `setup_method` / `teardown_method` | Class-level setup/teardown (prefer fixtures) |

The most important habit: write the test **before or alongside** the code, not after.
It forces you to think about the interface first and makes the code easier to test.
