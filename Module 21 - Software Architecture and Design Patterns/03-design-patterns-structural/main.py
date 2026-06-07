# =====================================================
# STRUCTURAL DESIGN PATTERNS
# =====================================================
# Structural patterns are about composing classes and objects
# into larger structures. They answer: how do these classes
# fit together?
# =====================================================

# =====================================================
# ADAPTER — make incompatible interfaces work together
# =====================================================
# Use case: integrating a third-party or legacy API with your
# modern interface without modifying the legacy code.
#
# Real-world analogy: a travel adapter lets a US plug (old API)
# fit into a European socket (your interface). You don't rewire
# either — you add an adapter between them.

# Old API — a library you cannot modify (maybe it's a third-party package)
class LegacyCSVExporter:
    """Provided by an old library. We cannot change this."""

    def export_csv(self, rows: list[list]) -> str:
        """Accepts a list of rows (each row is a list of values)."""
        return "\n".join(",".join(str(c) for c in row) for row in rows)


# New interface — what YOUR code expects (defined by you)
class DataExporter:
    """Modern interface that works with list-of-dicts."""

    def export(self, data: list[dict]) -> str:
        raise NotImplementedError


# Concrete modern implementation (e.g., a JSON exporter)
class JSONExporter(DataExporter):
    def export(self, data: list[dict]) -> str:
        import json
        return json.dumps(data, indent=2)


# Adapter — bridges LegacyCSVExporter to the DataExporter interface
class CSVAdapter(DataExporter):
    """Wraps LegacyCSVExporter so it works like a DataExporter.
    The caller sees DataExporter; internally we delegate to the legacy class."""

    def __init__(self, legacy: LegacyCSVExporter):
        self._legacy = legacy

    def export(self, data: list[dict]) -> str:
        if not data:
            return ""
        headers = list(data[0].keys())
        # Build rows: first row = headers, then values in the same order
        rows = [headers] + [[row[h] for h in headers] for row in data]
        return self._legacy.export_csv(rows)


# Usage — the application code works with DataExporter, not LegacyCSVExporter
def generate_report(exporter: DataExporter, data: list[dict]) -> None:
    """This function doesn't know or care whether it's CSV, JSON, or anything else."""
    output = exporter.export(data)
    print(output)


sample_data = [
    {"id": 1, "name": "Alice", "score": 95},
    {"id": 2, "name": "Bob",   "score": 87},
]

print("=== CSV (via Adapter) ===")
generate_report(CSVAdapter(LegacyCSVExporter()), sample_data)

print("\n=== JSON ===")
generate_report(JSONExporter(), sample_data)


# =====================================================
# DECORATOR — add behaviour without subclassing
# =====================================================
# Use case: logging, caching, rate limiting, authentication checks,
# retry logic — any cross-cutting concern you want to add to
# a function or class without modifying it.
#
# Python's @decorator syntax is built around this pattern.

import functools
import time
from typing import Callable


def logged(func: Callable) -> Callable:
    """Decorator that logs calls and timing."""

    @functools.wraps(func)  # preserves __name__, __doc__, etc.
    def wrapper(*args, **kwargs):
        print(f"→ Calling {func.__name__!r}")
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"← {func.__name__!r} returned in {elapsed:.3f}s")
        return result

    return wrapper


def cached(func: Callable) -> Callable:
    """Simple memoisation decorator — caches results by args."""
    _cache: dict = {}

    @functools.wraps(func)
    def wrapper(*args):
        if args not in _cache:
            print(f"  Cache MISS for {func.__name__}{args}")
            _cache[args] = func(*args)
        else:
            print(f"  Cache HIT  for {func.__name__}{args}")
        return _cache[args]

    return wrapper


def retry(max_attempts: int = 3, delay: float = 0.1) -> Callable:
    """Parameterised decorator — retries on exception."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exc = exc
                    print(f"  Attempt {attempt} failed: {exc}")
                    if attempt < max_attempts:
                        time.sleep(delay)
            raise last_exc  # re-raise after all attempts exhausted

        return wrapper

    return decorator


# Stack decorators — they compose! Applied bottom-up:
# fetch_user is first cached, then that cached version is logged.
@logged
@cached
def fetch_user(user_id: str) -> dict:
    time.sleep(0.05)  # simulate DB query latency
    return {"id": user_id, "name": "Alice", "email": "alice@example.com"}


print("\n=== DECORATOR ===")
result = fetch_user("user-123")  # cache miss
result = fetch_user("user-123")  # cache hit — no sleep
result = fetch_user("user-456")  # different key — cache miss


# Class-based Decorator (for stateful decorators)
class RateLimiter:
    """Class-based decorator that limits calls per second."""

    def __init__(self, max_calls_per_second: int):
        self._max_calls = max_calls_per_second
        self._calls: list[float] = []

    def __call__(self, func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            # Remove calls older than 1 second
            self._calls = [t for t in self._calls if now - t < 1.0]
            if len(self._calls) >= self._max_calls:
                raise RuntimeError("Rate limit exceeded — slow down!")
            self._calls.append(now)
            return func(*args, **kwargs)

        return wrapper


@RateLimiter(max_calls_per_second=2)
def send_message(content: str) -> None:
    print(f"Message sent: {content}")


# =====================================================
# PROXY — control access to another object
# =====================================================
# Use cases:
#   Virtual Proxy:    lazy loading (don't create until needed)
#   Protection Proxy: access control (check permissions before delegating)
#   Caching Proxy:    cache results of expensive operations
#   Remote Proxy:     hide the fact that the object lives on another machine

class RealDatabase:
    """The real database — expensive to connect to."""

    def __init__(self, connection_string: str):
        print(f"Connecting to {connection_string}... (expensive!)")
        self._conn_str = connection_string

    def query(self, sql: str) -> list[dict]:
        print(f"Executing: {sql}")
        return [{"id": 1, "name": "Alice"}]  # mock result


class DatabaseProxy:
    """Virtual Proxy — delays the expensive connection until first use.
    From the outside, it looks exactly like RealDatabase."""

    def __init__(self, connection_string: str):
        self._conn_str = connection_string
        self._db: RealDatabase | None = None  # not connected yet!

    def _ensure_connected(self) -> RealDatabase:
        if self._db is None:
            self._db = RealDatabase(self._conn_str)  # lazy connection
        return self._db

    def query(self, sql: str) -> list[dict]:
        return self._ensure_connected().query(sql)


print("\n=== PROXY (Virtual / Lazy) ===")
# Connection not made yet — creating the proxy is cheap
proxy = DatabaseProxy("postgresql://localhost/mydb")
print("Proxy created — no connection yet")

# Connection happens here, on first use
results = proxy.query("SELECT * FROM users")
print(f"Got {len(results)} results")

# Second call reuses the existing connection
results = proxy.query("SELECT * FROM orders")


class ProtectionProxy:
    """Protection Proxy — checks permissions before delegating."""

    def __init__(self, real_db: RealDatabase, allowed_user: str):
        self._db = real_db
        self._allowed_user = allowed_user

    def query(self, sql: str, requesting_user: str) -> list[dict]:
        if requesting_user != self._allowed_user:
            raise PermissionError(
                f"User {requesting_user!r} is not authorised to query the database"
            )
        return self._db.query(sql)


# =====================================================
# Exercise:
# =====================================================
# 1. Write an XMLAdapter that adapts LegacyCSVExporter to output XML.
#    The export() method should return:
#      <rows><row><id>1</id><name>Alice</name></row></rows>
#
# 2. Write a `timed(threshold_ms: float)` decorator that only prints a
#    warning if a function takes longer than threshold_ms milliseconds.
#    Use it on a function that sleeps a random amount.
#
# 3. Write a CachingProxy that wraps RealDatabase. The first call to
#    query(sql) hits the real database and caches the result. Subsequent
#    calls with the same SQL return the cached result without hitting the DB.
#
# 4. Stack the @logged, @cached, and @retry(max_attempts=3) decorators
#    on a function that randomly raises an exception. Observe the order
#    in which they fire.
