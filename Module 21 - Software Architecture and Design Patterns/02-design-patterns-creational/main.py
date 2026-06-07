# =====================================================
# CREATIONAL DESIGN PATTERNS
# =====================================================
# Creational patterns deal with object creation.
# They make creation more flexible, controlled, or decoupled
# from the code that uses the objects.
# =====================================================

# =====================================================
# SINGLETON — ensures only one instance exists
# =====================================================
# Use case: database connection pool, config manager, logger
# The problem it solves: you want exactly one shared instance
# across the entire application, no matter how many times
# the class is "created".
import threading


class DatabasePool:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        # Double-checked locking: only acquire the lock if the instance
        # doesn't already exist. This avoids the lock overhead on
        # every subsequent call after the first.
        if cls._instance is None:
            with cls._lock:  # thread-safe: only one thread creates the instance
                if cls._instance is None:  # second check inside the lock
                    cls._instance = super().__new__(cls)
                    cls._instance._connections = []
                    print("DatabasePool created")  # only prints once!
        return cls._instance

    def get_connection(self):
        return f"Connection from pool (pool size: {len(self._connections)})"

    def add_connection(self, conn):
        self._connections.append(conn)


# Demonstrate Singleton behaviour
pool1 = DatabasePool()
pool2 = DatabasePool()
pool3 = DatabasePool()

print(pool1 is pool2)  # True — same object
print(pool2 is pool3)  # True — always the same instance

pool1.add_connection("conn_a")
print(pool2._connections)  # ['conn_a'] — same list, because same object


# =====================================================
# FACTORY METHOD — subclasses decide what to create
# =====================================================
# Use case: creating different types of notifications, documents,
# UI components, database drivers.
# The pattern: define an interface for creating an object, but
# let the factory decide which concrete class to instantiate.
from abc import ABC, abstractmethod


class Notification(ABC):
    @abstractmethod
    def send(self, message: str) -> None: ...

    @abstractmethod
    def format_message(self, message: str) -> str: ...


class EmailNotification(Notification):
    def __init__(self, recipient: str):
        self.recipient = recipient

    def format_message(self, message: str) -> str:
        return f"Subject: Notification\n\nDear user,\n\n{message}"

    def send(self, message: str) -> None:
        formatted = self.format_message(message)
        print(f"Email to {self.recipient}:\n{formatted}")


class SMSNotification(Notification):
    def __init__(self, phone: str):
        self.phone = phone

    def format_message(self, message: str) -> str:
        # SMS has a 160-character limit
        return message[:160]

    def send(self, message: str) -> None:
        print(f"SMS to {self.phone}: {self.format_message(message)}")


class PushNotification(Notification):
    def __init__(self, device_token: str):
        self.device_token = device_token

    def format_message(self, message: str) -> str:
        return message[:100]  # push notifications are short

    def send(self, message: str) -> None:
        print(f"Push to device {self.device_token[:8]}...: {self.format_message(message)}")


class NotificationFactory:
    """The factory — callers ask for a notification by type,
    the factory handles which concrete class to build."""

    @staticmethod
    def create(type_: str, recipient: str) -> Notification:
        match type_:
            case "email": return EmailNotification(recipient)
            case "sms":   return SMSNotification(recipient)
            case "push":  return PushNotification(recipient)
            case _: raise ValueError(f"Unknown notification type: {type_!r}")


# Usage — the caller doesn't know (or care) which class was created
notification = NotificationFactory.create("email", "alice@example.com")
notification.send("Your order has shipped!")

# Send to multiple channels without knowing the concrete types
channels = [
    ("email", "alice@example.com"),
    ("sms", "+1-555-0100"),
    ("push", "device-token-abc123"),
]
for type_, recipient in channels:
    n = NotificationFactory.create(type_, recipient)
    n.send("Server is back online.")


# =====================================================
# BUILDER — construct complex objects step by step
# =====================================================
# Use case: SQL query builder, HTTP request builder, config builder,
# test data builders.
# The problem it solves: constructors with many optional parameters
# become hard to call correctly.
#   Bad:  Query("messages", ["id","content"], conditions, limit, order, joins...)
#   Good: QueryBuilder("messages").select("id").where("x=1").limit(50).build()
class QueryBuilder:
    """Builds a SELECT SQL query incrementally.
    Each method returns self, enabling method chaining (fluent interface)."""

    def __init__(self, table: str):
        self._table = table
        self._conditions: list[str] = []
        self._columns: list[str] = ["*"]
        self._limit: int | None = None
        self._order: str | None = None
        self._joins: list[str] = []

    def select(self, *columns: str) -> "QueryBuilder":
        """Specify which columns to retrieve."""
        self._columns = list(columns)
        return self  # return self for chaining

    def where(self, condition: str) -> "QueryBuilder":
        """Add a WHERE condition. Multiple calls are ANDed together."""
        self._conditions.append(condition)
        return self

    def join(self, clause: str) -> "QueryBuilder":
        """Add a JOIN clause."""
        self._joins.append(clause)
        return self

    def order_by(self, column: str, direction: str = "ASC") -> "QueryBuilder":
        """Specify sort order. direction must be 'ASC' or 'DESC'."""
        if direction not in ("ASC", "DESC"):
            raise ValueError(f"direction must be ASC or DESC, got {direction!r}")
        self._order = f"{column} {direction}"
        return self

    def limit(self, n: int) -> "QueryBuilder":
        """Limit the number of rows returned."""
        if n <= 0:
            raise ValueError("limit must be positive")
        self._limit = n
        return self

    def build(self) -> str:
        """Assemble and return the final SQL string."""
        cols = ", ".join(self._columns)
        sql = f"SELECT {cols} FROM {self._table}"
        for join in self._joins:
            sql += f" {join}"
        if self._conditions:
            sql += f" WHERE {' AND '.join(self._conditions)}"
        if self._order:
            sql += f" ORDER BY {self._order}"
        if self._limit:
            sql += f" LIMIT {self._limit}"
        return sql


# Usage: chaining reads almost like English
query = (
    QueryBuilder("messages")
    .select("id", "content", "created_at", "author_id")
    .join("JOIN users ON messages.author_id = users.id")
    .where("channel_id = 'general'")
    .where("created_at > NOW() - INTERVAL '1 day'")
    .order_by("created_at", "DESC")
    .limit(50)
    .build()
)
print(query)

# The same builder, different configuration:
count_query = (
    QueryBuilder("messages")
    .select("COUNT(*)")
    .where("channel_id = 'general'")
    .build()
)
print(count_query)


# =====================================================
# BONUS: Abstract Factory — factory of factories
# =====================================================
# Use case: creating families of related objects
# (e.g., a UI toolkit that can produce Windows or macOS widgets)

class Button(ABC):
    @abstractmethod
    def render(self) -> str: ...

class Checkbox(ABC):
    @abstractmethod
    def render(self) -> str: ...

class WindowsButton(Button):
    def render(self) -> str: return "[Windows Button]"

class WindowsCheckbox(Checkbox):
    def render(self) -> str: return "[x] Windows Checkbox"

class MacButton(Button):
    def render(self) -> str: return "(● Mac Button)"

class MacCheckbox(Checkbox):
    def render(self) -> str: return "✓ Mac Checkbox"

class UIFactory(ABC):
    """Abstract factory — creates a family of related UI widgets."""
    @abstractmethod
    def create_button(self) -> Button: ...

    @abstractmethod
    def create_checkbox(self) -> Checkbox: ...

class WindowsFactory(UIFactory):
    def create_button(self) -> Button: return WindowsButton()
    def create_checkbox(self) -> Checkbox: return WindowsCheckbox()

class MacFactory(UIFactory):
    def create_button(self) -> Button: return MacButton()
    def create_checkbox(self) -> Checkbox: return MacCheckbox()

def render_ui(factory: UIFactory) -> None:
    """Works with any factory — doesn't know if it's Windows or Mac."""
    btn = factory.create_button()
    chk = factory.create_checkbox()
    print(btn.render(), chk.render())

render_ui(WindowsFactory())
render_ui(MacFactory())


# =====================================================
# Exercise:
# =====================================================
# 1. The Singleton DatabasePool above is not truly thread-safe for the
#    _connections list (two threads could append simultaneously).
#    Add a second lock to protect _connections. Test with threading.Thread.
#
# 2. Add a SlackNotification class that sends to a Slack webhook URL.
#    Update NotificationFactory to support type_ == "slack".
#    Notice: you only changed NotificationFactory and added one new class.
#
# 3. Extend QueryBuilder with a .group_by(column) method.
#    Add it to the build() output as "GROUP BY column".
#    Write two queries that use it.
#
# 4. The Singleton pattern is often considered an anti-pattern.
#    Research why (hint: global state, hidden dependencies, testability).
#    When would you use it anyway? When would you prefer dependency injection?
