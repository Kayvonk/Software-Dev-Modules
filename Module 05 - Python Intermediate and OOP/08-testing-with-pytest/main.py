"""
Lesson 08: Testing with pytest
Module 05 — Python Intermediate and OOP

This file contains the code-under-test: three classes that the test suite
in test_main.py exercises. Read this file to understand what each class does;
read test_main.py to see how to write good tests for it.
"""


# ─────────────────────────────────────────────────────────────────────────────
# Calculator
# ─────────────────────────────────────────────────────────────────────────────

class Calculator:
    """Stateless arithmetic helper.

    All methods are instance methods for symmetry, but they don't mutate state.
    """

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        """Divide a by b.

        Raises:
            ZeroDivisionError: if b is zero.
        """
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b

    def power(self, base: float, exponent: float) -> float:
        return base ** exponent

    def square_root(self, n: float) -> float:
        """Return the square root of n.

        Raises:
            ValueError: if n is negative.
        """
        if n < 0:
            raise ValueError(f"Cannot take square root of negative number: {n}")
        return n ** 0.5


# ─────────────────────────────────────────────────────────────────────────────
# StringProcessor
# ─────────────────────────────────────────────────────────────────────────────

class StringProcessor:
    """String analysis utilities."""

    @staticmethod
    def reverse(text: str) -> str:
        """Return the string reversed."""
        return text[::-1]

    @staticmethod
    def is_palindrome(text: str) -> bool:
        """Return True if text reads the same forwards and backwards.

        Comparison is case-insensitive and ignores non-alphanumeric characters.
        Examples:
            "racecar" → True
            "A man a plan a canal Panama" → True
            "hello"   → False
        """
        cleaned = "".join(c.lower() for c in text if c.isalnum())
        return cleaned == cleaned[::-1]

    @staticmethod
    def word_count(text: str) -> int:
        """Return the number of words in text (split on whitespace)."""
        return len(text.split()) if text.strip() else 0

    @staticmethod
    def title_case(text: str) -> str:
        """Capitalise the first letter of each word."""
        return " ".join(word.capitalize() for word in text.split())

    @staticmethod
    def truncate(text: str, max_length: int, suffix: str = "...") -> str:
        """Return text truncated to max_length characters, adding suffix if cut.

        Raises:
            ValueError: if max_length is negative.
        """
        if max_length < 0:
            raise ValueError(f"max_length must be non-negative, got {max_length}")
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix


# ─────────────────────────────────────────────────────────────────────────────
# BankAccount
# ─────────────────────────────────────────────────────────────────────────────

class InsufficientFundsError(Exception):
    """Raised when a withdrawal or transfer would exceed the account balance."""

    def __init__(self, requested: float, available: float) -> None:
        self.requested = requested
        self.available = available
        super().__init__(
            f"Requested {requested:.2f} but only {available:.2f} available"
        )


class BankAccount:
    """Simple bank account with deposit, withdrawal, and transfer."""

    def __init__(self, owner: str, initial_balance: float = 0.0) -> None:
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        self.owner   = owner
        self._balance = initial_balance
        self._transactions: list[dict] = []

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> float:
        """Add amount to the balance.

        Args:
            amount: Must be positive.

        Returns:
            New balance.

        Raises:
            ValueError: if amount <= 0.
        """
        if amount <= 0:
            raise ValueError(f"Deposit amount must be positive, got {amount}")
        self._balance += amount
        self._transactions.append({"type": "deposit", "amount": amount})
        return self._balance

    def withdraw(self, amount: float) -> float:
        """Subtract amount from the balance.

        Args:
            amount: Must be positive.

        Returns:
            New balance.

        Raises:
            ValueError: if amount <= 0.
            InsufficientFundsError: if amount > balance.
        """
        if amount <= 0:
            raise ValueError(f"Withdrawal amount must be positive, got {amount}")
        if amount > self._balance:
            raise InsufficientFundsError(amount, self._balance)
        self._balance -= amount
        self._transactions.append({"type": "withdrawal", "amount": amount})
        return self._balance

    def transfer(self, amount: float, target: "BankAccount") -> None:
        """Transfer amount from this account to target.

        Raises:
            ValueError: if amount <= 0.
            InsufficientFundsError: if this account has insufficient funds.
        """
        self.withdraw(amount)     # raises if not enough funds
        target.deposit(amount)

    @property
    def transaction_count(self) -> int:
        return len(self._transactions)

    def __repr__(self) -> str:
        return f"BankAccount(owner={self.owner!r}, balance={self._balance:.2f})"


# ─────────────────────────────────────────────────────────────────────────────
# Quick smoke test — run this file directly to see output
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    calc = Calculator()
    print(f"3 + 4  = {calc.add(3, 4)}")
    print(f"10 / 2 = {calc.divide(10, 2)}")

    sp = StringProcessor()
    print(f"reverse('hello')         = {sp.reverse('hello')!r}")
    print(f"is_palindrome('racecar') = {sp.is_palindrome('racecar')}")
    print(f"word_count('foo bar baz')= {sp.word_count('foo bar baz')}")

    acct = BankAccount("Alice", 100)
    acct.deposit(50)
    acct.withdraw(30)
    print(f"Balance: {acct.balance:.2f}")
    print(f"Transactions: {acct.transaction_count}")


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a `history()` method to BankAccount that returns a list of all
#    transaction strings like "+50.00" and "-30.00". Write tests for it.
#
# 2. Add a `mode(numbers)` method to a new `Statistics` class that returns
#    the most common value in a list. Write parametrize tests for it.
# ─────────────────────────────────────────────────────────────────────────────
