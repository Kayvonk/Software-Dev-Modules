# Creational Design Patterns

## What You'll Learn
- The Singleton pattern and why to use it carefully
- The Factory Method for decoupling object creation from usage
- The Builder pattern for constructing complex objects step by step
- How to choose between them

---

## Explanation

Creational patterns answer one question: **how should objects be created?** Raw `ClassName()` calls scattered everywhere make your code rigid — every call site must know the exact class to instantiate. Creational patterns centralise that knowledge.

---

## Key Concepts

### Singleton

**Intent:** Ensure a class has exactly one instance and provide global access to it.

**The double-checked locking pattern (Python):**
```python
import threading

class Config:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:           # first check (no lock — fast path)
            with cls._lock:                 # acquire lock
                if cls._instance is None:   # second check (inside lock — safe)
                    cls._instance = super().__new__(cls)
        return cls._instance
```

The two checks are both necessary:
- The outer check avoids acquiring the lock on every call after the first (performance).
- The inner check prevents two threads that both passed the outer check from both creating an instance.

**When to use Singleton:**
- Configuration loaded once from environment variables
- Logger that writes to a single file
- Connection pool shared across the application

**Warning — Singleton hidden costs:**
| Problem | Why it matters |
|---------|---------------|
| Global state | Any code anywhere can modify the singleton — hard to reason about |
| Hidden dependency | `Config.instance()` inside a function hides the fact that the function depends on Config |
| Hard to test | Tests cannot easily substitute a fake singleton |
| Thread safety | Requires careful locking; easy to get wrong |

**The alternative:** dependency injection. Instead of `Config.instance()` inside every function, pass `config` as a constructor parameter. This makes the dependency visible and testable.

```python
# Singleton (hidden dependency)
class UserService:
    def get_timeout(self):
        return Config.instance().timeout  # hidden dependency on Config

# Dependency injection (explicit)
class UserService:
    def __init__(self, config: Config):
        self._config = config  # dependency is visible

    def get_timeout(self):
        return self._config.timeout
```

Use Singleton sparingly. Prefer DI when you can.

---

### Factory Method

**Intent:** Define an interface for creating an object, but let subclasses (or a factory class) decide which class to instantiate.

**The pattern solves this problem:**
```python
# Without factory — creation logic scattered everywhere
def notify_user(user, event_type):
    if event_type == "order":
        notif = EmailNotification(user.email)       # hard-coded class
    elif event_type == "alert":
        notif = SMSNotification(user.phone)         # hard-coded class
    notif.send(...)

# With factory — creation centralised
def notify_user(user, channel, event_type):
    notif = NotificationFactory.create(channel, user.contact)  # one place to change
    notif.send(...)
```

**When to use Factory:**
- When the exact class to create is determined at runtime (based on config, user input, or feature flags)
- When object creation involves complex logic that should not live in the caller
- When you need to support multiple implementations of an interface

**When NOT to use Factory:**
- When you always create the same concrete class — a factory adds indirection with no benefit
- When the creation logic is trivial — `User(name, email)` does not need a factory

---

### Builder

**Intent:** Separate the construction of a complex object from its representation, allowing the same construction process to create different representations.

**The pattern solves this problem:**
```python
# Constructor hell — which argument is which?
query = Query("messages", ["id", "content"], [("channel_id", "=", "abc")],
              50, "created_at", "DESC", None, False, True)
# You can't tell from the call site what those positional args mean

# Builder — reads like prose
query = (QueryBuilder("messages")
    .select("id", "content")
    .where("channel_id = 'abc'")
    .limit(50)
    .order_by("created_at", "DESC")
    .build())
```

**The fluent interface:** each method returns `self` (Python) or `*this` (C++), enabling chaining. The final `.build()` call validates and assembles the result.

**Real-world uses:**
- SQL query builders (`SQLAlchemy`, `Knex.js`)
- HTTP request builders (`requests.Request`, `HttpClient` in C#)
- Test data builders (constructing complex domain objects in tests)
- Configuration builders

**When to use Builder:**
- When a constructor has more than ~4 parameters, especially optional ones
- When the order of operations matters during construction
- When you want to create different representations using the same steps

---

### Choosing Between Creational Patterns

```
You want to...                          Use...
─────────────────────────────────────────────────────────────
Guarantee exactly one instance          Singleton (carefully!)
Centralise creation of one type         Factory Method
Create families of related objects      Abstract Factory
Construct complex objects step-by-step  Builder
Clone an existing object                Prototype
```

---

## Try It

1. Run `main.py` and observe: "DatabasePool created" prints exactly once no matter how many times you call `DatabasePool()`.
2. Add a `WebhookNotification` class and add it to `NotificationFactory`. Notice you only touch two places.
3. Extend `QueryBuilder` with a `.group_by(column)` method and use it in a query.
4. Compile `main.cpp` with `g++ main.cpp -std=c++20 -o creational` and run it. Try adding a fourth notification type.

---

## Summary

- **Singleton** gives you one shared instance. Use it for truly global resources; prefer dependency injection otherwise.
- **Factory** centralises object creation logic. When the "what to create" decision changes, you change it in one place.
- **Builder** replaces telescoping constructors with a readable fluent API. Each method configures one aspect of the object; `.build()` assembles it.

These patterns all reduce the coupling between the code that *uses* objects and the code that *creates* them.
