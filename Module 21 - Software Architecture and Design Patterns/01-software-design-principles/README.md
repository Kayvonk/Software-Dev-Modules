# Software Design Principles

## What You'll Learn
- The five SOLID principles with concrete before/after examples
- DRY, KISS, and YAGNI — and when NOT to apply them
- The relationship between coupling and cohesion
- How these principles produce code that is easier to change, test, and understand

---

## Explanation

Good software design is not about clever tricks — it is about making code easier to change. Every principle below is really just one idea in disguise: **write code so that the next change is cheap**.

---

## Key Concepts

### SOLID

#### S — Single Responsibility Principle
> A class should have one, and only one, reason to change.

If a class does three things, it has three reasons to change. That means three unrelated features can break each other.

**Bad — one class doing everything:**
```python
class UserService:
    """Handles auth, sends emails, AND talks to the database.
    Any change to email templates forces you to touch user auth logic."""

    def login(self, username: str, password: str) -> bool:
        # auth logic — hashes password, checks DB
        import hashlib
        hashed = hashlib.sha256(password.encode()).hexdigest()
        row = self._raw_sql(f"SELECT * FROM users WHERE username='{username}'")
        return row and row["password_hash"] == hashed

    def send_welcome_email(self, email: str) -> None:
        # email logic — SMTP details buried inside a "user service"
        import smtplib
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.sendmail("no-reply@app.com", email, "Welcome!")

    def _raw_sql(self, query: str):
        # database logic — hardcoded SQL inside a service class
        import sqlite3
        conn = sqlite3.connect("users.db")
        return conn.execute(query).fetchone()
```

**Good — each class has one responsibility:**
```python
import hashlib
from dataclasses import dataclass

@dataclass
class User:
    id: str
    username: str
    email: str
    password_hash: str

# Responsibility 1: database access only
class UserRepository:
    def get_by_username(self, username: str) -> User | None:
        # all SQL lives here and only here
        ...

    def save(self, user: User) -> None:
        ...

# Responsibility 2: authentication logic only
class AuthService:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    def login(self, username: str, password: str) -> bool:
        user = self._repo.get_by_username(username)
        if user is None:
            return False
        hashed = hashlib.sha256(password.encode()).hexdigest()
        return user.password_hash == hashed

# Responsibility 3: email delivery only
class EmailService:
    def send_welcome_email(self, email: str, username: str) -> None:
        # SMTP details live here and only here
        print(f"Sending welcome email to {email}")
```

Now if you change your email provider, you only touch `EmailService`. Auth and DB are untouched.

---

#### O — Open/Closed Principle
> Classes should be open for extension, closed for modification.

Once a class works, you should be able to add new behaviour without editing it — because editing working code risks breaking it.

**Bad — you must edit the function every time you add a shape:**
```python
import math

def compute_area(shape: dict) -> float:
    # Every new shape requires editing this function — risky!
    if shape["type"] == "circle":
        return math.pi * shape["radius"] ** 2
    elif shape["type"] == "rectangle":
        return shape["width"] * shape["height"]
    elif shape["type"] == "triangle":
        return 0.5 * shape["base"] * shape["height"]
    # Adding a hexagon means touching this function again...
    else:
        raise ValueError(f"Unknown shape: {shape['type']}")
```

**Good — each shape knows its own area, new shapes require zero changes to existing code:**
```python
import math
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        """Each shape implements this — no central if/elif needed."""
        ...

class Circle(Shape):
    def __init__(self, radius: float):
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2

class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

class Triangle(Shape):
    def __init__(self, base: float, height: float):
        self.base = base
        self.height = height

    def area(self) -> float:
        return 0.5 * self.base * self.height

# Adding Hexagon requires ZERO changes to Circle, Rectangle, or Triangle
class Hexagon(Shape):
    def __init__(self, side: float):
        self.side = side

    def area(self) -> float:
        return (3 * math.sqrt(3) / 2) * self.side ** 2

# This function never changes no matter how many shapes you add
def total_area(shapes: list[Shape]) -> float:
    return sum(s.area() for s in shapes)
```

---

#### L — Liskov Substitution Principle
> If S is a subtype of T, then objects of type T may be replaced with objects of type S without breaking the program.

In plain English: subclasses must honour the contracts of their parents. If you pass a subclass where a parent is expected, nothing should break.

**Bad — `Square` breaks `Rectangle`'s invariant:**
```python
class Rectangle:
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def set_width(self, w: float) -> None:
        self.width = w

    def set_height(self, h: float) -> None:
        self.height = h

    def area(self) -> float:
        return self.width * self.height

class Square(Rectangle):
    """A square IS-A rectangle mathematically, but not behaviourally."""

    def set_width(self, w: float) -> None:
        self.width = w
        self.height = w  # breaks the Rectangle contract!

    def set_height(self, h: float) -> None:
        self.width = h   # breaks the Rectangle contract!
        self.height = h

def test_rectangle_invariant(rect: Rectangle) -> None:
    rect.set_width(5)
    rect.set_height(4)
    # For a Rectangle this should always be 20
    assert rect.area() == 20, f"Expected 20, got {rect.area()}"

r = Rectangle(1, 1)
test_rectangle_invariant(r)   # passes

s = Square(1)
test_rectangle_invariant(s)   # FAILS — area is 16, not 20
# LSP is violated: Square cannot substitute for Rectangle
```

**Good — don't force an inheritance relationship that does not fit:**
```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self._width = width
        self._height = height

    def area(self) -> float:
        return self._width * self._height

class Square(Shape):
    """Square inherits from Shape, not from Rectangle."""

    def __init__(self, side: float):
        self._side = side

    def area(self) -> float:
        return self._side ** 2

# Both satisfy the Shape contract — LSP is respected
```

---

#### I — Interface Segregation Principle
> Clients should not be forced to depend on interfaces they do not use.

One fat interface forces every implementer to stub out methods that do not apply to them. Split it into focused interfaces instead.

**Bad — every "worker" must implement `eat()` even if it is a robot:**
```python
from abc import ABC, abstractmethod

class Worker(ABC):
    """One huge interface. Robots cannot eat; humans cannot recharge."""

    @abstractmethod
    def work(self) -> None: ...

    @abstractmethod
    def eat(self) -> None: ...

    @abstractmethod
    def sleep(self) -> None: ...

    @abstractmethod
    def recharge_battery(self) -> None: ...

class HumanWorker(Worker):
    def work(self) -> None: print("Human working")
    def eat(self) -> None: print("Human eating")
    def sleep(self) -> None: print("Human sleeping")
    def recharge_battery(self) -> None:
        raise NotImplementedError("Humans don't have batteries!")  # forced stub

class RobotWorker(Worker):
    def work(self) -> None: print("Robot working")
    def eat(self) -> None:
        raise NotImplementedError("Robots don't eat!")             # forced stub
    def sleep(self) -> None:
        raise NotImplementedError("Robots don't sleep!")           # forced stub
    def recharge_battery(self) -> None: print("Robot recharging")
```

**Good — small, focused interfaces that each class only implements what it needs:**
```python
from abc import ABC, abstractmethod

class Workable(ABC):
    @abstractmethod
    def work(self) -> None: ...

class Feedable(ABC):
    @abstractmethod
    def eat(self) -> None: ...

class Sleepable(ABC):
    @abstractmethod
    def sleep(self) -> None: ...

class Rechargeable(ABC):
    @abstractmethod
    def recharge_battery(self) -> None: ...

class HumanWorker(Workable, Feedable, Sleepable):
    def work(self) -> None: print("Human working")
    def eat(self) -> None: print("Human eating")
    def sleep(self) -> None: print("Human sleeping")

class RobotWorker(Workable, Rechargeable):
    def work(self) -> None: print("Robot working")
    def recharge_battery(self) -> None: print("Robot recharging")
```

---

#### D — Dependency Inversion Principle
> High-level modules should not depend on low-level modules. Both should depend on abstractions.

If `UserService` creates its own `PostgresDatabase`, you can never swap it for a test fake or a different database without editing `UserService`.

**Bad — `UserService` is hardwired to PostgreSQL:**
```python
import psycopg2  # concrete implementation detail

class PostgresDatabase:
    def __init__(self):
        self.conn = psycopg2.connect("postgresql://localhost/mydb")

    def find_user(self, user_id: str) -> dict | None:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        return cursor.fetchone()

class UserService:
    def __init__(self):
        # UserService creates its own dependency — completely untestable
        self._db = PostgresDatabase()

    def get_user(self, user_id: str) -> dict | None:
        return self._db.find_user(user_id)

# To test this, you need a real PostgreSQL server running. Ouch.
```

**Good — `UserService` depends on an abstraction, receives it via constructor:**
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class User:
    id: str
    username: str

# The abstraction — both production and test code implement this
class DatabaseInterface(ABC):
    @abstractmethod
    def find_user(self, user_id: str) -> User | None: ...

    @abstractmethod
    def save_user(self, user: User) -> None: ...

# Production implementation
class PostgresDatabase(DatabaseInterface):
    def find_user(self, user_id: str) -> User | None:
        # real PostgreSQL query here
        ...

    def save_user(self, user: User) -> None:
        ...

# Test implementation — fast, no external dependencies
class InMemoryDatabase(DatabaseInterface):
    def __init__(self):
        self._users: dict[str, User] = {}

    def find_user(self, user_id: str) -> User | None:
        return self._users.get(user_id)

    def save_user(self, user: User) -> None:
        self._users[user.id] = user

# UserService receives its dependency — works with any implementation
class UserService:
    def __init__(self, db: DatabaseInterface):
        self._db = db  # dependency injected, not created

    def get_user(self, user_id: str) -> User | None:
        return self._db.find_user(user_id)

# In production:
# service = UserService(PostgresDatabase())

# In tests — fast, no database needed:
# service = UserService(InMemoryDatabase())
```

---

### DRY — Don't Repeat Yourself

> Every piece of knowledge must have a single, unambiguous, authoritative representation within a system.

DRY is not just "don't copy-paste code." It is about not duplicating *knowledge*. If the business rule "a username must be 3–32 alphanumeric characters" lives in five places, changing it means finding all five.

**When to abstract (3+ repetitions of the same logic):**
```python
# Bad — validation duplicated in three places
def register(username: str) -> None:
    if not username.isalnum() or not (3 <= len(username) <= 32):
        raise ValueError("Invalid username")
    ...

def update_profile(username: str) -> None:
    if not username.isalnum() or not (3 <= len(username) <= 32):
        raise ValueError("Invalid username")
    ...

def admin_create_user(username: str) -> None:
    if not username.isalnum() or not (3 <= len(username) <= 32):
        raise ValueError("Invalid username")
    ...

# Good — one place to change
def validate_username(username: str) -> None:
    """The single source of truth for username rules."""
    if not username.isalnum() or not (3 <= len(username) <= 32):
        raise ValueError("Username must be 3–32 alphanumeric characters")

def register(username: str) -> None:
    validate_username(username)
    ...
```

**When NOT to abstract (premature abstraction is worse than duplication):**
```python
# Two functions that look similar but represent different concepts
def calculate_shipping_cost(weight_kg: float) -> float:
    return weight_kg * 2.50

def calculate_tax(amount: float) -> float:
    return amount * 2.50  # coincidentally the same multiplier today

# Do NOT combine these just because the math looks the same!
# The business rules are different. When tax rates change,
# you do not want to accidentally change shipping costs too.
# Rule of thumb: wait for three repetitions before abstracting.
```

---

### KISS — Keep It Simple, Stupid

The simplest solution that works correctly is almost always the best solution. Complexity is a cost you pay forever — in bugs, in onboarding time, in cognitive load.

```python
# Bad — clever, hard to understand at a glance
def is_even(n: int) -> bool:
    return not (n & 1)

# Good — obvious what it does
def is_even(n: int) -> bool:
    return n % 2 == 0

# Bad — overly clever list flattening
from functools import reduce
flatten = lambda lst: reduce(lambda a, b: a + b, lst, [])

# Good — readable
def flatten(lst: list[list]) -> list:
    return [item for sublist in lst for item in sublist]

# Even better for real use — use the standard library
import itertools
flat = list(itertools.chain.from_iterable(nested))
```

---

### YAGNI — You Aren't Gonna Need It

Do not build features you think you might need someday. Build what you need today. Future requirements are always different from what you imagined.

```python
# Bad — over-engineered for requirements that don't exist yet
class UserService:
    def __init__(self, db, cache=None, message_queue=None,
                 analytics=None, feature_flags=None, ab_test_service=None):
        # Building for a hypothetical future scale that may never come
        self._db = db
        self._cache = cache          # not needed yet
        self._mq = message_queue     # not needed yet
        self._analytics = analytics  # not needed yet
        ...

# Good — build what you need, refactor when requirements demand it
class UserService:
    def __init__(self, db):
        self._db = db

    def get_user(self, user_id: str):
        return self._db.find_user(user_id)
    # Add caching when you have a measured performance problem,
    # not before.
```

---

### Coupling vs Cohesion

These two concepts are the underlying forces that SOLID, DRY, and KISS are all trying to balance.

- **Cohesion**: how related are the things inside a module? High cohesion = everything in the module belongs together.
- **Coupling**: how much do modules depend on each other? Low coupling = a change in one module does not ripple through others.

**Goal: high cohesion + low coupling.**

```
High Cohesion                     Low Coupling
─────────────────────────         ─────────────────────────
UserRepository                    UserService ──depends──▶ DatabaseInterface
  ├── find_by_id()                                               ▲
  ├── find_by_email()                                            │
  ├── save()                       PostgresDatabase ─implements─┘
  └── delete()
Everything in here is about       UserService does not know
user database access. Nothing     whether the DB is Postgres,
else belongs here.                SQLite, or an in-memory dict.
```

```python
# High coupling (bad) — UserService knows too much about OrderService internals
class UserService:
    def get_user_orders(self, user_id: str) -> list:
        from order_service import OrderService
        svc = OrderService()
        # Accessing internal implementation details
        return svc._db.execute(f"SELECT * FROM orders WHERE user_id='{user_id}'")

# Low coupling (good) — communicate through a defined interface
class UserService:
    def __init__(self, order_service: "OrderServiceInterface"):
        self._orders = order_service

    def get_user_orders(self, user_id: str) -> list:
        return self._orders.get_orders_for_user(user_id)
        # Does not know or care how orders are stored
```

---

## Try It

1. Take the bad `UserService` from the SRP example and split it into `AuthService`, `EmailService`, and `UserRepository`. Wire them together in a `main()` function.
2. Add a new shape `Pentagon` to the Open/Closed example. Verify that you did not touch any existing code.
3. Write a `DatabaseInterface` with two implementations: `PostgresDatabase` (stub is fine) and `InMemoryDatabase` (actually works). Write a `UserService` that takes either one.
4. Find an example in your own code where you copy-pasted logic in three places. Extract it into a function.

---

## Summary

| Principle | One-line reminder |
|-----------|-------------------|
| **S**ingle Responsibility | One class, one job |
| **O**pen/Closed | Extend via new classes, not by editing old ones |
| **L**iskov Substitution | Subclasses must not break parent promises |
| **I**nterface Segregation | Many small interfaces beat one fat one |
| **D**ependency Inversion | Depend on abstractions; inject concretions |
| **DRY** | One source of truth per piece of knowledge |
| **KISS** | The simplest thing that works is usually right |
| **YAGNI** | Build for now; refactor when tomorrow arrives |
| **Cohesion** | Things that belong together should live together |
| **Coupling** | Modules should know as little as possible about each other |

These principles are not laws — they are trade-offs. Learn when to apply them and when a simpler approach is better.
