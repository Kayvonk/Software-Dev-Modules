"""
Lesson 01: Classes and Objects
Module 05 — Python Intermediate and OOP

Object-Oriented Programming (OOP) is a way of modelling the world.
Instead of a pile of functions operating on separate data, you bundle
related data AND behaviour together into an OBJECT.

OBJECT  = data (attributes) + behaviour (methods)
CLASS   = the template that defines what attributes and methods an object has
INSTANCE = one specific object created from a class

Analogy: Class = cookie cutter; Instance = actual cookie.
"""

# ─────────────────────────────────────────────────────────────────────────────
# A MINIMAL CLASS
# ─────────────────────────────────────────────────────────────────────────────

class Dog:
    """A simple Dog class to introduce class syntax."""

    # Class variable — shared by ALL instances of Dog
    species = "Canis familiaris"

    def __init__(self, name: str, breed: str, age: int) -> None:
        """
        __init__ is called automatically when you create an instance.
        'self' refers to the instance being created.
        self.name, self.breed, self.age are INSTANCE VARIABLES —
        each Dog instance gets its own copy.
        """
        self.name  = name
        self.breed = breed
        self.age   = age

    def bark(self) -> str:
        """Instance method — has access to the instance via 'self'."""
        return f"{self.name} says: Woof!"

    def describe(self) -> str:
        return f"{self.name} is a {self.age}-year-old {self.breed}"

    def __repr__(self) -> str:
        """Official string representation — shown in the REPL and for debugging."""
        return f"Dog(name={self.name!r}, breed={self.breed!r}, age={self.age})"


# Create instances
fido = Dog("Fido", "Labrador", 3)
buddy = Dog("Buddy", "Golden Retriever", 5)

print(fido)              # calls __repr__
print(buddy.bark())
print(fido.describe())

# Class variable accessed via instance AND class
print(f"\nfido.species:  {fido.species}")
print(f"Dog.species:   {Dog.species}")

# Class vs instance variables
fido.tricks = ["sit", "paw"]   # adds an attribute only to this instance
print(f"fido.tricks:  {fido.tricks}")
# buddy.tricks  ← AttributeError: buddy has no 'tricks'


# ─────────────────────────────────────────────────────────────────────────────
# BANK ACCOUNT — a more realistic example
#
# Demonstrates: encapsulation (keeping the balance protected),
# input validation, and multiple interacting methods.
# ─────────────────────────────────────────────────────────────────────────────

class BankAccount:
    """
    A bank account with deposit, withdrawal, and transaction history.

    WHY A CLASS?
    If we used separate variables (name, balance, transactions), every function
    that operates on an account would need to receive all three as arguments —
    fragile and easy to mix up. Bundling them into an object keeps them together
    and lets us add validation and behaviour in one place.
    """

    # Class variable: counts all accounts ever created
    account_count = 0

    def __init__(self, owner: str, initial_balance: float = 0.0) -> None:
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")

        self.owner   = owner
        self._balance = initial_balance   # _balance: convention for "internal"
        self._transactions: list[dict] = []

        BankAccount.account_count += 1
        self.account_id = BankAccount.account_count

    @property
    def balance(self) -> float:
        """Read-only property — callers can read balance but not set it directly."""
        return self._balance

    def deposit(self, amount: float) -> None:
        """Add money to the account."""
        if amount <= 0:
            raise ValueError(f"Deposit amount must be positive, got {amount}")
        self._balance += amount
        self._transactions.append({"type": "deposit", "amount": amount})
        print(f"  Deposited ${amount:.2f}. New balance: ${self._balance:.2f}")

    def withdraw(self, amount: float) -> None:
        """Remove money from the account."""
        if amount <= 0:
            raise ValueError(f"Withdrawal must be positive, got {amount}")
        if amount > self._balance:
            raise ValueError(f"Insufficient funds: balance ${self._balance:.2f}")
        self._balance -= amount
        self._transactions.append({"type": "withdrawal", "amount": amount})
        print(f"  Withdrew ${amount:.2f}. New balance: ${self._balance:.2f}")

    def transfer(self, target: "BankAccount", amount: float) -> None:
        """Transfer money to another account."""
        self.withdraw(amount)
        target.deposit(amount)
        print(f"  Transferred ${amount:.2f} from {self.owner} to {target.owner}")

    def statement(self) -> None:
        """Print a mini bank statement."""
        print(f"\n  Statement for {self.owner} (Account #{self.account_id}):")
        print(f"  {'Type':<12} {'Amount':>10}")
        print(f"  {'-'*24}")
        for tx in self._transactions:
            sign = "+" if tx["type"] == "deposit" else "-"
            print(f"  {tx['type']:<12} {sign}${tx['amount']:.2f}")
        print(f"  {'-'*24}")
        print(f"  {'Balance:':<12} ${self._balance:.2f}")

    def __repr__(self) -> str:
        return f"BankAccount(owner={self.owner!r}, balance=${self._balance:.2f})"

    def __str__(self) -> str:
        """Human-friendly string — used by print() and str()."""
        return f"Account #{self.account_id}: {self.owner} (${self._balance:.2f})"


# ─────────────────────────────────────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 50)
print("BankAccount Demo")
print("=" * 50)

alice = BankAccount("Alice", 1000.0)
bob   = BankAccount("Bob",   500.0)

print(f"\nCreated: {alice}")
print(f"Created: {bob}")
print(f"Total accounts: {BankAccount.account_count}")

print("\nDeposit and withdraw:")
alice.deposit(250)
alice.withdraw(100)

print("\nTransfer:")
alice.transfer(bob, 200)

alice.statement()
bob.statement()

# ─────────────────────────────────────────────────────────────────────────────
# MULTIPLE INSTANCES — each object has its own state
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 50)
print("Multiple Instances")
print("=" * 50)

accounts = [
    BankAccount("Charlie", 100),
    BankAccount("Diana", 750),
    BankAccount("Eve", 2000),
]

for acc in accounts:
    print(acc)

# Find richest
richest = max(accounts, key=lambda a: a.balance)
print(f"\nRichest: {richest.owner} with ${richest.balance:.2f}")

# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a freeze() method to BankAccount that prevents further withdrawals.
#    Add an _is_frozen flag and check it in withdraw().
#
# 2. Create a SavingsAccount class that:
#    - Inherits from BankAccount
#    - Adds an interest_rate attribute
#    - Has an apply_interest() method that increases the balance by the rate
#
# 3. Add __len__ to BankAccount that returns the number of transactions.
#    Then len(alice) should work.
# ─────────────────────────────────────────────────────────────────────────────
