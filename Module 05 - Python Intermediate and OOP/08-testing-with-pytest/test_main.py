"""
test_main.py — pytest test suite for Lesson 08
Module 05 — Python Intermediate and OOP

Run with:   pytest test_main.py -v
Run all:    pytest
Coverage:   pytest --cov=main test_main.py

Key pytest concepts demonstrated here:
  - assert statements (pytest rewrites them for detailed failure messages)
  - pytest.raises() context manager for exception testing
  - @pytest.fixture for reusable setup/teardown
  - @pytest.mark.parametrize for data-driven tests
  - tmp_path fixture (built-in) for temporary files
  - Grouping related tests in classes
"""

import pytest
from main import Calculator, StringProcessor, BankAccount, InsufficientFundsError


# ─────────────────────────────────────────────────────────────────────────────
# FIXTURES
# A fixture is a function decorated with @pytest.fixture. pytest automatically
# calls it and passes its return value to any test that names it as a parameter.
# This avoids duplicating setup code across many tests.
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def calc():
    """Return a fresh Calculator for each test."""
    return Calculator()

@pytest.fixture
def processor():
    """Return a fresh StringProcessor for each test."""
    return StringProcessor()

@pytest.fixture
def alice():
    """Return a BankAccount for Alice with $100."""
    return BankAccount("Alice", 100.0)

@pytest.fixture
def bob():
    """Return a BankAccount for Bob with $50."""
    return BankAccount("Bob", 50.0)


# ─────────────────────────────────────────────────────────────────────────────
# Calculator tests
# ─────────────────────────────────────────────────────────────────────────────

class TestCalculator:
    """Group all Calculator-related tests in one class.
    pytest discovers test classes that start with 'Test'.
    No __init__ needed — pytest handles instantiation.
    """

    def test_add(self, calc):
        assert calc.add(3, 4) == 7

    def test_add_floats(self, calc):
        # Use pytest.approx for floating-point comparisons
        # Never use == for floats: 0.1 + 0.2 != 0.3 in IEEE 754
        assert calc.add(0.1, 0.2) == pytest.approx(0.3)

    def test_add_negative(self, calc):
        assert calc.add(-1, -1) == -2

    def test_subtract(self, calc):
        assert calc.subtract(10, 4) == 6

    def test_subtract_negative_result(self, calc):
        assert calc.subtract(3, 10) == -7

    def test_multiply(self, calc):
        assert calc.multiply(6, 7) == 42

    def test_multiply_by_zero(self, calc):
        assert calc.multiply(999, 0) == 0

    def test_divide(self, calc):
        assert calc.divide(10, 2) == 5.0

    def test_divide_returns_float(self, calc):
        result = calc.divide(7, 2)
        assert isinstance(result, float)
        assert result == pytest.approx(3.5)

    def test_divide_by_zero_raises(self, calc):
        """pytest.raises works like a context manager.
        The test PASSES if the exception IS raised; FAILS if it is not."""
        with pytest.raises(ZeroDivisionError):
            calc.divide(5, 0)

    def test_divide_by_zero_message(self, calc):
        """You can inspect the exception with `as exc_info`."""
        with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
            calc.divide(5, 0)

    def test_power(self, calc):
        assert calc.power(2, 10) == 1024

    def test_square_root(self, calc):
        assert calc.square_root(9) == pytest.approx(3.0)
        assert calc.square_root(2) == pytest.approx(1.41421356, rel=1e-5)

    def test_square_root_zero(self, calc):
        assert calc.square_root(0) == 0.0

    def test_square_root_negative_raises(self, calc):
        with pytest.raises(ValueError, match="negative"):
            calc.square_root(-1)

    # ── Parametrize — run the same test with multiple inputs ─────────────────
    # Each tuple becomes a separate test case with its own name in the output.
    @pytest.mark.parametrize("a, b, expected", [
        (0, 0, 0),
        (1, 1, 2),
        (-5, 5, 0),
        (100, -100, 0),
        (1_000_000, 1, 1_000_001),
    ])
    def test_add_parametrize(self, calc, a, b, expected):
        assert calc.add(a, b) == expected

    @pytest.mark.parametrize("a, b, expected", [
        (10, 2, 5.0),
        (9, 3, 3.0),
        (-10, 2, -5.0),
        (1, 4, 0.25),
    ])
    def test_divide_parametrize(self, calc, a, b, expected):
        assert calc.divide(a, b) == pytest.approx(expected)


# ─────────────────────────────────────────────────────────────────────────────
# StringProcessor tests
# ─────────────────────────────────────────────────────────────────────────────

class TestStringProcessor:

    def test_reverse_simple(self, processor):
        assert processor.reverse("hello") == "olleh"

    def test_reverse_empty(self, processor):
        assert processor.reverse("") == ""

    def test_reverse_single_char(self, processor):
        assert processor.reverse("a") == "a"

    def test_reverse_palindrome(self, processor):
        # Reversing a palindrome should give the same string
        word = "racecar"
        assert processor.reverse(word) == word

    @pytest.mark.parametrize("text, expected", [
        ("racecar", True),
        ("level", True),
        ("A man a plan a canal Panama", True),
        ("Was it a car or a cat I saw", True),
        ("hello", False),
        ("world", False),
        ("", True),          # empty string is trivially a palindrome
        ("a", True),
    ])
    def test_is_palindrome(self, processor, text, expected):
        assert processor.is_palindrome(text) == expected

    @pytest.mark.parametrize("text, expected", [
        ("hello world", 2),
        ("one", 1),
        ("", 0),
        ("   ", 0),          # whitespace only → 0 words
        ("  leading and trailing  ", 3),
        ("one two three four five", 5),
    ])
    def test_word_count(self, processor, text, expected):
        assert processor.word_count(text) == expected

    def test_title_case(self, processor):
        assert processor.title_case("hello world") == "Hello World"

    def test_truncate_no_cut(self, processor):
        assert processor.truncate("hello", 10) == "hello"

    def test_truncate_exact_length(self, processor):
        assert processor.truncate("hello", 5) == "hello"

    def test_truncate_cuts(self, processor):
        result = processor.truncate("hello world", 8)
        assert result == "hello..."
        assert len(result) == 8

    def test_truncate_custom_suffix(self, processor):
        result = processor.truncate("hello world", 7, suffix="--")
        assert result.endswith("--")
        assert len(result) == 7

    def test_truncate_negative_raises(self, processor):
        with pytest.raises(ValueError, match="non-negative"):
            processor.truncate("hello", -1)


# ─────────────────────────────────────────────────────────────────────────────
# BankAccount tests
# ─────────────────────────────────────────────────────────────────────────────

class TestBankAccount:

    def test_initial_balance(self, alice):
        assert alice.balance == 100.0

    def test_owner(self, alice):
        assert alice.owner == "Alice"

    def test_negative_initial_balance_raises(self):
        """Sometimes you don't need a fixture — create the object inline."""
        with pytest.raises(ValueError):
            BankAccount("Bob", -10)

    # ── Deposit ──────────────────────────────────────────────────────────────

    def test_deposit_increases_balance(self, alice):
        alice.deposit(50)
        assert alice.balance == 150.0

    def test_deposit_returns_new_balance(self, alice):
        new_balance = alice.deposit(25)
        assert new_balance == 125.0

    def test_deposit_zero_raises(self, alice):
        with pytest.raises(ValueError, match="positive"):
            alice.deposit(0)

    def test_deposit_negative_raises(self, alice):
        with pytest.raises(ValueError, match="positive"):
            alice.deposit(-10)

    def test_multiple_deposits(self, alice):
        alice.deposit(10)
        alice.deposit(20)
        alice.deposit(30)
        assert alice.balance == pytest.approx(160.0)
        assert alice.transaction_count == 3

    # ── Withdrawal ───────────────────────────────────────────────────────────

    def test_withdraw_decreases_balance(self, alice):
        alice.withdraw(40)
        assert alice.balance == 60.0

    def test_withdraw_returns_new_balance(self, alice):
        new_balance = alice.withdraw(100)
        assert new_balance == 0.0

    def test_withdraw_entire_balance(self, alice):
        alice.withdraw(100)
        assert alice.balance == 0.0

    def test_withdraw_zero_raises(self, alice):
        with pytest.raises(ValueError):
            alice.withdraw(0)

    def test_withdraw_negative_raises(self, alice):
        with pytest.raises(ValueError):
            alice.withdraw(-5)

    def test_withdraw_insufficient_funds_raises(self, alice):
        with pytest.raises(InsufficientFundsError):
            alice.withdraw(200)   # only has 100

    def test_insufficient_funds_error_details(self, alice):
        """Check that InsufficientFundsError carries the right numbers."""
        with pytest.raises(InsufficientFundsError) as exc_info:
            alice.withdraw(250)
        err = exc_info.value
        assert err.requested == 250
        assert err.available == 100.0

    def test_balance_unchanged_after_failed_withdrawal(self, alice):
        """A failed operation must not change state — atomicity."""
        try:
            alice.withdraw(999)
        except InsufficientFundsError:
            pass
        assert alice.balance == 100.0   # unchanged

    # ── Transfer ─────────────────────────────────────────────────────────────

    def test_transfer(self, alice, bob):
        alice.transfer(30, bob)
        assert alice.balance == 70.0
        assert bob.balance   == 80.0

    def test_transfer_insufficient_funds(self, alice, bob):
        with pytest.raises(InsufficientFundsError):
            alice.transfer(500, bob)
        # Both accounts must be unchanged
        assert alice.balance == 100.0
        assert bob.balance   == 50.0

    # ── Transaction count ────────────────────────────────────────────────────

    @pytest.mark.parametrize("operations, expected_count", [
        ([], 0),
        (["deposit"], 1),
        (["deposit", "withdraw"], 2),
        (["deposit", "deposit", "withdraw"], 3),
    ])
    def test_transaction_count(self, alice, operations, expected_count):
        for op in operations:
            if op == "deposit":
                alice.deposit(1)
            elif op == "withdraw":
                alice.withdraw(1)
        assert alice.transaction_count == expected_count

    # ── repr ─────────────────────────────────────────────────────────────────

    def test_repr(self, alice):
        r = repr(alice)
        assert "Alice" in r
        assert "100.00" in r


# ─────────────────────────────────────────────────────────────────────────────
# tmp_path fixture — testing file I/O
# tmp_path is a built-in pytest fixture that provides a temporary directory
# unique to each test invocation. It's cleaned up automatically after the test.
# ─────────────────────────────────────────────────────────────────────────────

class TestFileOperations:
    """Example of using the built-in tmp_path fixture."""

    def test_write_and_read_file(self, tmp_path):
        """tmp_path is a pathlib.Path pointing to a temporary directory."""
        file = tmp_path / "output.txt"
        file.write_text("Hello, pytest!")
        assert file.read_text() == "Hello, pytest!"

    def test_multiple_files(self, tmp_path):
        (tmp_path / "a.txt").write_text("aaa")
        (tmp_path / "b.txt").write_text("bbb")
        files = list(tmp_path.iterdir())
        assert len(files) == 2

    def test_processor_with_file_content(self, tmp_path, processor):
        """Combine a custom fixture with the built-in tmp_path fixture."""
        content_file = tmp_path / "content.txt"
        content_file.write_text("hello world from a file")
        text = content_file.read_text()
        assert processor.word_count(text) == 5
        assert processor.is_palindrome("racecar")


# ─────────────────────────────────────────────────────────────────────────────
# Setup and teardown at the class level
# ─────────────────────────────────────────────────────────────────────────────

class TestWithSetupTeardown:
    """Demonstrates pytest's setup_method / teardown_method.
    Called before/after EACH test method in the class.
    Use fixtures instead when possible — they're more explicit.
    """

    def setup_method(self):
        """Runs before each test in this class."""
        self.calc    = Calculator()
        self.account = BankAccount("Test", 1000.0)

    def teardown_method(self):
        """Runs after each test — good for cleanup (closing files, DBs, etc.)."""
        # Nothing to clean up here, but the hook is demonstrated
        pass

    def test_using_setup(self):
        assert self.calc.add(1, 1) == 2

    def test_account_using_setup(self):
        self.account.deposit(500)
        assert self.account.balance == 1500.0
