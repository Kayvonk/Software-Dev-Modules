# Unit Testing in Python with pytest

## What You'll Learn
- The Arrange-Act-Assert (AAA) pattern
- pytest basics: test discovery, assertions, running tests
- Fixtures for reusable test setup
- Parametrize for table-driven tests
- `pytest.approx` for floating-point comparisons
- Built-in fixtures: `tmp_path`, `capsys`
- Markers: `skip`, `xfail`

---

## Explanation

A unit test verifies that a single function or class behaves correctly in isolation. "Isolation" means: no real databases, no network calls, no file system access (unless that is the thing being tested). Dependencies are replaced with fakes or mocks.

A good unit test:
- Tests one behaviour per test (one concept per `assert`)
- Has a name that describes what it tests (`test_withdraw_insufficient_funds_raises`, not `test_withdraw`)
- Is fast (milliseconds)
- Is deterministic (always produces the same result)
- Is independent (does not depend on test execution order)

---

## Key Concepts

### Running Tests

```bash
pip install pytest pytest-cov

pytest                          # discover and run all test_*.py files
pytest test_main.py             # run one file
pytest test_main.py::TestCalculator  # run one class
pytest test_main.py::TestCalculator::test_add_positive_numbers  # run one test
pytest -v                       # verbose: show each test name
pytest -x                       # stop at first failure
pytest -k "transfer"            # run tests whose name contains "transfer"
pytest --cov=main test_main.py  # run with coverage report
pytest --tb=short               # shorter tracebacks on failure
```

### Test Discovery

pytest finds tests automatically:
- Files named `test_*.py` or `*_test.py`
- Functions starting with `test_`
- Classes starting with `Test` (no `__init__` needed)
- Methods inside those classes starting with `test_`

### The AAA Pattern

Every test follows the same structure:

```python
def test_deposit_increases_balance(self, account):
    # Arrange — set up the objects and inputs
    # (here the fixture provides the account; nothing else to arrange)

    # Act — call the function being tested
    account.deposit(50)

    # Assert — verify the outcome
    assert account.balance == 150.0
```

For simple tests, Arrange and Act can be combined:
```python
def test_add_positive_numbers(self):
    assert Calculator().add(2, 3) == 5
```

### Floating-Point Comparisons

**Never use `==` for floating-point numbers:**
```python
# This FAILS — 0.1 + 0.2 is 0.30000000000000004 in IEEE 754
assert 0.1 + 0.2 == 0.3   # AssertionError!

# Use pytest.approx — it handles floating-point tolerance
assert 0.1 + 0.2 == pytest.approx(0.3)  # passes

# For relative tolerance (useful for large numbers):
assert 1234.5678 == pytest.approx(1234.567, rel=1e-4)
```

### Testing Exceptions

```python
# Test that an exception is raised
with pytest.raises(ZeroDivisionError):
    Calculator().divide(10, 0)

# Test the exception message
with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
    Calculator().divide(10, 0)

# Capture the exception for further inspection
with pytest.raises(InsufficientFundsError) as exc_info:
    account.withdraw(1000)
assert "Insufficient funds" in str(exc_info.value)
```

### Fixtures

Fixtures provide reusable setup. They run before each test that requests them. pytest injects them by matching the parameter name:

```python
@pytest.fixture
def account():
    return BankAccount(100.0)  # fresh $100 account for every test

def test_deposit(account):      # pytest sees "account" param → runs the fixture
    account.deposit(50)
    assert account.balance == 150.0
```

**Fixture scope** controls how often the fixture runs:
```python
@pytest.fixture(scope="function")   # default: new instance per test
@pytest.fixture(scope="class")      # one instance per test class
@pytest.fixture(scope="module")     # one instance per test file
@pytest.fixture(scope="session")    # one instance for the entire test run
```

Use `session` or `module` scope for expensive setup like database connections.

**Fixtures can request other fixtures:**
```python
@pytest.fixture
def populated_db(database):  # requests the "database" fixture
    database.insert(User("alice"))
    database.insert(User("bob"))
    return database
```

**Teardown with yield:**
```python
@pytest.fixture
def database():
    db = create_test_database()
    yield db              # test runs here
    db.drop_all_tables()  # teardown — runs after the test
```

### Parametrize

Run the same test with multiple inputs:

```python
@pytest.mark.parametrize("a, b, expected", [
    (2, 3, 5),
    (-1, 1, 0),
    (0, 0, 0),
])
def test_add(a, b, expected):
    assert Calculator().add(a, b) == pytest.approx(expected)
```

pytest generates three separate test cases, names them clearly in output, and reports each failure independently. This is the Python equivalent of table-driven tests in Go or data-driven tests in JUnit.

### Built-in Fixtures

| Fixture | What it provides |
|---------|-----------------|
| `tmp_path` | `pathlib.Path` to a temporary directory, cleaned up after the test |
| `tmp_path_factory` | For session-scoped temp directories |
| `capsys` | Capture `sys.stdout` and `sys.stderr` |
| `caplog` | Capture log output |
| `monkeypatch` | Temporarily replace attributes, env vars, or functions |
| `request` | Information about the current test |

```python
def test_print_output(capsys):
    print("hello")
    captured = capsys.readouterr()
    assert captured.out == "hello\n"

def test_env_variable(monkeypatch):
    monkeypatch.setenv("API_KEY", "test-key-123")
    assert os.environ["API_KEY"] == "test-key-123"
```

### setup_method and teardown_method

For class-based tests, `setup_method` runs before each test method:

```python
class TestCalculator:
    def setup_method(self):
        self.calc = Calculator()  # fresh Calculator for every test

    def test_add(self):
        assert self.calc.add(1, 2) == 3
    # No need to create self.calc in every test — setup_method handles it
```

---

## Try It

1. Run the tests: `pytest test_main.py -v`
2. Run with coverage: `pytest test_main.py --cov=main --cov-report=term-missing`
3. Implement the `xfail` test: fix `power()` to handle negative exponents, then remove the `@pytest.mark.xfail` marker.
4. Add a `Calculator.modulo()` method, remove the `@pytest.mark.skip` marker, and make the skipped test pass.
5. Write three more parametrized test cases for `is_palindrome` — try to find edge cases.
6. Add a fixture that creates two accounts with a transfer between them. Write a test that uses this fixture.

---

## Summary

- **pytest** discovers and runs tests automatically — no boilerplate registration needed
- **AAA pattern** (Arrange-Act-Assert) gives every test the same clear structure
- **Fixtures** provide reusable, composable test setup via dependency injection
- **Parametrize** generates multiple test cases from a table — reduces duplication
- **`pytest.approx`** handles floating-point comparisons correctly
- **`pytest.raises`** asserts that exceptions are raised with the right type and message
- **Built-in fixtures** (`tmp_path`, `capsys`, `monkeypatch`) handle common testing needs
