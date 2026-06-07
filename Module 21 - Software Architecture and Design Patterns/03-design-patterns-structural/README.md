# Structural Design Patterns

## What You'll Learn
- How the Adapter pattern bridges incompatible interfaces
- How the Decorator pattern adds behaviour without modifying existing code
- How the Proxy pattern controls access to an object
- When to use structural patterns vs inheritance

---

## Explanation

Structural patterns answer: **how do classes and objects fit together to form larger structures?** They let you compose simple pieces into complex functionality while keeping each piece independent.

The core insight: **composition over inheritance**. Instead of building deep class hierarchies, structural patterns let you snap simple objects together at runtime.

---

## Key Concepts

### Adapter

**Intent:** Convert the interface of a class into another interface that clients expect. Lets classes work together that could not otherwise because of incompatible interfaces.

```
Your code                    Adapter                   Legacy/third-party
─────────────                ───────────               ─────────────────
DataExporter  ──calls──▶  CSVAdapter.export()  ──▶  LegacyCSVExporter.export_csv()
```

**The three participants:**
1. **Target** — the interface your code expects (`DataExporter`)
2. **Adaptee** — the existing class with a different interface (`LegacyCSVExporter`)
3. **Adapter** — wraps the Adaptee, implements the Target (`CSVAdapter`)

**When to use Adapter:**
- Integrating a third-party library into your system when you can't modify the library
- Connecting a legacy system to a new interface without a full rewrite
- Making two independently developed systems work together

**Object Adapter vs Class Adapter:**
- Object Adapter (shown in examples): wraps an *instance*. Works in any language.
- Class Adapter: inherits from both Target and Adaptee. Only possible in languages with multiple inheritance (C++).

Object Adapter is almost always preferred — it's more flexible (you can adapt any subclass of Adaptee).

---

### Decorator

**Intent:** Attach additional responsibilities to an object dynamically. Decorators provide a flexible alternative to subclassing for extending functionality.

**Why not subclass?**
If you have a `Notifier` class and you want to add logging, caching, and rate limiting, subclassing produces a combinatorial explosion:

```
NotifierWithLogging
NotifierWithCaching
NotifierWithRateLimit
NotifierWithLoggingAndCaching
NotifierWithLoggingAndRateLimit
NotifierWithCachingAndRateLimit
NotifierWithLoggingAndCachingAndRateLimit
```

With decorators, you compose exactly what you need at runtime:
```python
notifier = RateLimited(Cached(Logged(BaseNotifier())))
```

**Python's `@decorator` syntax** is syntactic sugar for exactly this pattern:
```python
@logged
@cached
def fetch_user(user_id):
    ...
# is exactly equivalent to:
fetch_user = logged(cached(fetch_user))
```

Decorators apply from bottom to top. `@cached` wraps the original function first; then `@logged` wraps that cached version.

**The `@functools.wraps` rule:** always apply `@functools.wraps(func)` inside a decorator. Without it, the decorated function loses its `__name__`, `__doc__`, and other metadata — which breaks introspection, debugging, and documentation tools.

**When to use Decorator:**
- Cross-cutting concerns: logging, caching, authentication, timing, retry logic
- When you need to add behaviour to individual objects, not all instances of a class
- When subclassing would create too many combinations

---

### Proxy

**Intent:** Provide a surrogate or placeholder for another object to control access to it.

**Three common types:**

```
Type                Use case                    Example
────────────────────────────────────────────────────────────────
Virtual Proxy       Lazy initialisation          Connect to DB on first query, not on creation
Protection Proxy    Access control               Check user role before delegating the call
Caching Proxy       Cache expensive operations   Cache DB results in memory, serve from cache
Remote Proxy        Hide network location        gRPC stub — looks local, is actually remote
```

**Virtual Proxy — lazy loading:**
```python
class DatabaseProxy:
    def __init__(self, conn_str):
        self._conn_str = conn_str
        self._db = None                    # not connected yet

    def query(self, sql):
        if self._db is None:
            self._db = RealDatabase(self._conn_str)  # connect on first use
        return self._db.query(sql)
```

This is valuable when the resource is expensive to create and may not always be needed. The application starts faster because it only connects when it actually runs a query.

**Proxy vs Decorator — what is the difference?**

| | Proxy | Decorator |
|--|-------|-----------|
| **Purpose** | Control *access* to an object | *Add behaviour* to an object |
| **Creation** | Proxy often creates the real object itself | Decorator receives the object from outside |
| **Interface** | Same as the real object | Same as the component |
| **Example** | `CachingProxy(RemoteService())` | `@cached` on a function |

In practice the line blurs. A caching proxy and a caching decorator are often the same thing with different names.

---

### Structural Patterns Summary

```
Pattern     Question it answers
─────────────────────────────────────────────────────
Adapter     "How do I make this incompatible thing fit?"
Decorator   "How do I add behaviour without touching existing code?"
Proxy       "How do I control access to this object?"
Facade      "How do I simplify a complex subsystem?" (not shown — see below)
Composite   "How do I treat individual objects and groups uniformly?"
```

**Facade** (not in the code examples but worth knowing): wraps a complex subsystem behind a simple interface. Example: a `VideoEncoder` facade that hides the complexity of reading file headers, selecting codec, managing threads, and writing output.

---

## Try It

1. Run `main.py`. The same `generate_report()` function produces CSV or JSON depending on which exporter it receives. Add an `XMLExporter` that does not use `LegacyCSVExporter` at all.
2. Stack three decorators on a function: `@logged`, `@retry(max_attempts=3)`, and your own `@validated` decorator that raises `ValueError` if the argument is empty.
3. Implement a `ProtectionProxy` in Python around a `RealDatabase` that only allows queries starting with `SELECT` (block everything else).
4. Compile `main.cpp` and add a `WordCountDecorator` to the text processing pipeline.

---

## Summary

- **Adapter** bridges incompatible interfaces — invaluable when integrating third-party or legacy code you cannot modify.
- **Decorator** adds responsibilities at runtime by wrapping objects. It is the compositional alternative to inheritance.
- **Proxy** interposes between the caller and the real object — for lazy loading, access control, or caching.

All three patterns share the same structural idea: **an object that holds a reference to another object and delegates to it**, adding some behaviour in the process.
