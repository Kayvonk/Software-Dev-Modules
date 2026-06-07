"""
Unit tests for main.py.

Run with:
    pytest test_main.py -v              # verbose output
    pytest test_main.py -v --tb=short   # shorter tracebacks
    pytest test_main.py --cov=main      # with coverage

The AAA pattern structures every test:
    Arrange — set up the inputs and objects
    Act     — call the function under test
    Assert  — verify the result

When tests are short and obvious, Arrange and Act can be on one line.
"""

import pytest

from main import BankAccount, Calculator, InsufficientFundsError, StringProcessor


# ============================================================
# Calculator Tests
# ============================================================

class TestCalculator:
    """Tests for the Calculator class.

    Using a class groups related tests and gives us setup_method
    for shared fixture creation.
    """

    def setup_method(self):
        """Called before each test method — creates a fresh Calculator."""
        self.calc = Calculator()

    # --- add() ---

    def test_add_positive_numbers(self):
        assert self.calc.add(2, 3) == 5

    def test_add_negative_numbers(self):
        assert self.calc.add(-1, -1) == -2

    def test_add_positive_and_negative(self):
        assert self.calc.add(10, -3) == 7

    def test_add_zero(self):
        assert self.calc.add(0, 0) == 0

    def test_add_floats(self):
        # IMPORTANT: never use == for floating-point comparisons!
        # 0.1 + 0.2 in IEEE 754 is 0.30000000000000004
        # pytest.approx handles the precision correctly
        assert self.calc.add(0.1, 0.2) == pytest.approx(0.3)

    def test_add_large_numbers(self):
        assert self.calc.add(1_000_000, 2_000_000) == 3_000_000

    # --- divide() ---

    def test_divide_positive_numbers(self):
        assert self.calc.divide(10, 2) == pytest.approx(5.0)

    def test_divide_returns_float(self):
        result = self.calc.divide(7, 2)
        assert result == pytest.approx(3.5)

    def test_divide_by_zero_raises_zero_division_error(self):
        # pytest.raises is a context manager — the test passes only if the
        # specified exception is raised inside the with block
        with pytest.raises(ZeroDivisionError):
            self.calc.divide(10, 0)

    def test_divide_by_zero_has_descriptive_message(self):
        # match= checks that the exception message contains this pattern
        with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
            self.calc.divide(10, 0)

    def test_divide_negative_result(self):
        assert self.calc.divide(-10, 2) == pytest.approx(-5.0)

    # --- square_root() ---

    def test_square_root_of_perfect_square(self):
        assert self.calc.square_root(9) == pytest.approx(3.0)

    def test_square_root_of_zero(self):
        assert self.calc.square_root(0) == pytest.approx(0.0)

    def test_square_root_of_non_perfect_square(self):
        assert self.calc.square_root(2) == pytest.approx(1.41421356, rel=1e-6)

    def test_square_root_of_negative_raises_value_error(self):
        with pytest.raises(ValueError, match="negative"):
            self.calc.square_root(-1)


# ============================================================
# Parametrize — run the same test with multiple inputs
# ============================================================
# @pytest.mark.parametrize generates one test case per parameter tuple.
# This is equivalent to writing 4 separate test functions, but
# much more concise and easier to extend.

@pytest.mark.parametrize("a, b, expected", [
    (2, 3, 5),           # basic positive
    (-1, 1, 0),          # negative + positive
    (0, 0, 0),           # zeros
    (100, -50, 50),      # large + negative
    (0.5, 0.5, 1.0),     # floats
])
def test_add_parametrized(a, b, expected):
    """Table-driven tests — one row per scenario."""
    result = Calculator().add(a, b)
    assert result == pytest.approx(expected)


@pytest.mark.parametrize("s, expected", [
    ("racecar", True),
    ("hello",   False),
    ("A man a plan a canal Panama", True),  # ignores spaces and case
    ("",        True),   # empty string is a palindrome
    ("a",       True),   # single character
    ("ab",      False),
])
def test_is_palindrome_parametrized(s, expected):
    proc = StringProcessor()
    assert proc.is_palindrome(s) == expected


# ============================================================
# Fixtures — reusable setup
# ============================================================
# @pytest.fixture functions run before each test that requests them.
# They are named parameters in test function signatures.
# pytest finds fixtures by matching parameter names.

@pytest.fixture
def account():
    """A fresh BankAccount with $100.00 for each test."""
    return BankAccount(100.0)


@pytest.fixture
def empty_account():
    """A fresh BankAccount with $0.00 for each test."""
    return BankAccount(0.0)


@pytest.fixture
def rich_account():
    """A BankAccount with $10,000.00."""
    return BankAccount(10_000.0)


# ============================================================
# BankAccount Tests — using fixtures
# ============================================================

class TestBankAccountInit:
    def test_initial_balance_is_stored(self):
        account = BankAccount(500.0)
        assert account.balance == 500.0

    def test_default_balance_is_zero(self):
        account = BankAccount()
        assert account.balance == 0.0

    def test_negative_initial_balance_raises(self):
        with pytest.raises(ValueError):
            BankAccount(-100.0)

    def test_transaction_count_starts_at_zero(self):
        account = BankAccount(100.0)
        assert account.transaction_count == 0


class TestBankAccountDeposit:
    def test_deposit_increases_balance(self, account):
        # Arrange: account fixture has $100
        # Act
        account.deposit(50)
        # Assert
        assert account.balance == 150.0

    def test_deposit_increments_transaction_count(self, account):
        account.deposit(50)
        assert account.transaction_count == 1

    def test_multiple_deposits(self, account):
        account.deposit(10)
        account.deposit(20)
        account.deposit(30)
        assert account.balance == 160.0
        assert account.transaction_count == 3

    def test_deposit_zero_raises(self, account):
        with pytest.raises(ValueError, match="must be positive"):
            account.deposit(0)

    def test_deposit_negative_raises(self, account):
        with pytest.raises(ValueError, match="must be positive"):
            account.deposit(-50)

    def test_deposit_does_not_change_balance_on_error(self, account):
        original = account.balance
        try:
            account.deposit(-10)
        except ValueError:
            pass
        assert account.balance == original  # balance unchanged


class TestBankAccountWithdraw:
    def test_withdraw_decreases_balance(self, account):
        account.withdraw(30)
        assert account.balance == 70.0

    def test_withdraw_full_balance(self, account):
        account.withdraw(100.0)
        assert account.balance == 0.0

    def test_withdraw_insufficient_funds_raises(self, account):
        with pytest.raises(InsufficientFundsError):
            account.withdraw(200)

    def test_withdraw_insufficient_funds_message(self, account):
        with pytest.raises(InsufficientFundsError, match="Insufficient funds"):
            account.withdraw(200)

    def test_withdraw_zero_raises(self, account):
        with pytest.raises(ValueError, match="must be positive"):
            account.withdraw(0)

    def test_withdraw_negative_raises(self, account):
        with pytest.raises(ValueError):
            account.withdraw(-10)


class TestBankAccountTransfer:
    def test_transfer_moves_money(self, account, empty_account):
        account.transfer(empty_account, 30)
        assert account.balance == 70.0
        assert empty_account.balance == 30.0

    def test_transfer_full_balance(self, account, empty_account):
        account.transfer(empty_account, 100.0)
        assert account.balance == 0.0
        assert empty_account.balance == 100.0

    def test_transfer_insufficient_funds_raises(self, account, empty_account):
        with pytest.raises(InsufficientFundsError):
            account.transfer(empty_account, 200)

    def test_transfer_insufficient_funds_does_not_change_target(
        self, account, empty_account
    ):
        """If the withdrawal fails, the target should not receive anything."""
        try:
            account.transfer(empty_account, 200)
        except InsufficientFundsError:
            pass
        # Target balance must be unchanged
        assert empty_account.balance == 0.0

    def test_transfer_between_two_accounts(self, account, rich_account):
        # Transfer from rich to account
        rich_account.transfer(account, 500)
        assert rich_account.balance == 9_500.0
        assert account.balance == 600.0


# ============================================================
# StringProcessor Tests
# ============================================================

class TestStringProcessor:
    def setup_method(self):
        self.proc = StringProcessor()

    def test_reverse_simple_string(self):
        assert self.proc.reverse("hello") == "olleh"

    def test_reverse_empty_string(self):
        assert self.proc.reverse("") == ""

    def test_reverse_single_char(self):
        assert self.proc.reverse("a") == "a"

    def test_word_count_unique_words(self):
        result = self.proc.word_count("hello world")
        assert result == {"hello": 1, "world": 1}

    def test_word_count_repeated_words(self):
        result = self.proc.word_count("the cat sat on the mat")
        assert result["the"] == 2
        assert result["cat"] == 1

    def test_word_count_empty_string(self):
        assert self.proc.word_count("") == {}

    def test_truncate_short_string_unchanged(self):
        assert self.proc.truncate("hello", 10) == "hello"

    def test_truncate_exact_length_unchanged(self):
        assert self.proc.truncate("hello", 5) == "hello"

    def test_truncate_long_string(self):
        result = self.proc.truncate("Hello, World!", 8)
        assert result == "Hello..."
        assert len(result) == 8

    def test_to_snake_case_camel(self):
        assert self.proc.to_snake_case("CamelCase") == "camel_case"

    def test_to_snake_case_already_lower(self):
        assert self.proc.to_snake_case("hello") == "hello"


# ============================================================
# Built-in pytest fixtures
# ============================================================

def test_file_operations(tmp_path):
    """tmp_path is a built-in pytest fixture that provides a temporary
    directory unique to this test invocation. It is cleaned up automatically."""
    # Arrange
    test_file = tmp_path / "test.txt"

    # Act
    test_file.write_text("hello, world")

    # Assert
    assert test_file.exists()
    assert test_file.read_text() == "hello, world"


def test_multiple_files(tmp_path):
    """tmp_path can hold multiple files — useful for testing file processing."""
    (tmp_path / "a.txt").write_text("file a")
    (tmp_path / "b.txt").write_text("file b")
    files = list(tmp_path.glob("*.txt"))
    assert len(files) == 2


# ============================================================
# Markers — skip and xfail
# ============================================================

@pytest.mark.skip(reason="Feature not yet implemented — remove when done")
def test_planned_feature():
    calc = Calculator()
    assert calc.modulo(10, 3) == 1


@pytest.mark.xfail(reason="Known bug: power with negative exp raises TypeError")
def test_power_negative_exponent():
    calc = Calculator()
    # This should return 0.25 for power(2, -2), but currently raises
    result = calc.power(2, -2)
    assert result == pytest.approx(0.25)
