"""
Unit Testing in Python — the code under test.

This module contains three classes that we will test thoroughly
in test_main.py. Notice: this file has NO knowledge of pytest —
the business logic is completely separate from the tests.
"""


class Calculator:
    """Performs basic arithmetic operations."""

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b

    def power(self, base: float, exp: int) -> float:
        return base ** exp

    def square_root(self, n: float) -> float:
        if n < 0:
            raise ValueError("Cannot take square root of a negative number")
        return n ** 0.5


class StringProcessor:
    """Performs string analysis and transformation."""

    def reverse(self, s: str) -> str:
        return s[::-1]

    def is_palindrome(self, s: str) -> bool:
        """Check if s is a palindrome, ignoring case and spaces."""
        clean = s.lower().replace(" ", "")
        return clean == clean[::-1]

    def word_count(self, s: str) -> dict[str, int]:
        """Return a mapping of each word to how many times it appears."""
        words = s.lower().split()
        return {word: words.count(word) for word in set(words)}

    def truncate(self, s: str, max_length: int, suffix: str = "...") -> str:
        """Truncate s to max_length characters, adding suffix if truncated."""
        if len(s) <= max_length:
            return s
        return s[:max_length - len(suffix)] + suffix

    def to_snake_case(self, s: str) -> str:
        """Convert 'CamelCase' or 'Title Case' to 'snake_case'."""
        import re
        # Insert underscore before uppercase letters
        result = re.sub(r'(?<!^)(?=[A-Z])', '_', s)
        return result.lower().replace(" ", "_")


class InsufficientFundsError(Exception):
    """Raised when a withdrawal exceeds the available balance."""
    pass


class BankAccount:
    """A simple bank account with deposit, withdraw, and transfer operations."""

    def __init__(self, initial_balance: float = 0):
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        self._balance = initial_balance
        self._transaction_count = 0

    @property
    def balance(self) -> float:
        return self._balance

    @property
    def transaction_count(self) -> int:
        return self._transaction_count

    def deposit(self, amount: float) -> None:
        """Add amount to the balance.

        Args:
            amount: The amount to deposit. Must be positive.

        Raises:
            ValueError: If amount is not positive.
        """
        if amount <= 0:
            raise ValueError(f"Deposit amount must be positive, got {amount}")
        self._balance += amount
        self._transaction_count += 1

    def withdraw(self, amount: float) -> None:
        """Remove amount from the balance.

        Args:
            amount: The amount to withdraw. Must be positive.

        Raises:
            ValueError: If amount is not positive.
            InsufficientFundsError: If amount exceeds the current balance.
        """
        if amount <= 0:
            raise ValueError(f"Withdrawal amount must be positive, got {amount}")
        if amount > self._balance:
            raise InsufficientFundsError(
                f"Insufficient funds: tried to withdraw {amount}, "
                f"but balance is only {self._balance}"
            )
        self._balance -= amount
        self._transaction_count += 1

    def transfer(self, target: "BankAccount", amount: float) -> None:
        """Transfer amount from this account to target.

        This operation is atomic with respect to the balance:
        if the withdrawal fails, the deposit is not performed.

        Args:
            target: The account to transfer to.
            amount: The amount to transfer.

        Raises:
            ValueError: If amount is not positive.
            InsufficientFundsError: If amount exceeds this account's balance.
        """
        self.withdraw(amount)   # raises if insufficient funds — deposit not reached
        target.deposit(amount)


# =====================================================
# Exercise:
# =====================================================
# 1. Add a Calculator.percentage(value, percent) method that returns
#    (value * percent / 100). Write tests for it including edge cases
#    (0%, 100%, 0 value).
#
# 2. Add a BankAccount.apply_interest(rate: float) method that multiplies
#    the balance by (1 + rate). Write a test that verifies the balance
#    after applying 5% interest to a $1000 account.
#
# 3. Add a StringProcessor.count_vowels(s: str) -> int method.
#    Write parametrized tests covering: empty string, all vowels,
#    no vowels, mixed case, and a sentence.
#
# 4. What happens if you transfer from an account to itself?
#    Write a test for this edge case and fix the transfer() method
#    if the result is wrong.
