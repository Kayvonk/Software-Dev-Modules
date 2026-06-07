"""
Lesson 06: Context Managers
Module 05 — Python Intermediate and OOP

A context manager guarantees that cleanup code runs — even if an exception
is raised inside the `with` block. The pattern replaces:

    resource = acquire()
    try:
        use(resource)
    finally:
        release(resource)

with the cleaner and safer:

    with acquire() as resource:
        use(resource)

Python calls __enter__ at the start and __exit__ at the end (always).
"""

import time
import contextlib
from typing import Any


# ─────────────────────────────────────────────────────────────────────────────
# 1. CLASS-BASED CONTEXT MANAGER — __enter__ and __exit__
# ─────────────────────────────────────────────────────────────────────────────

class ManagedFile:
    """Opens a file on enter, closes it on exit — even if an exception occurs.
    This is essentially what Python's built-in `open()` already does, but
    written out explicitly so you can see the mechanism."""

    def __init__(self, path: str, mode: str = "r") -> None:
        self.path = path
        self.mode = mode
        self._file = None

    def __enter__(self):
        """Called when the `with` block is entered.
        The return value is what the `as` variable receives."""
        print(f"  [ManagedFile] Opening {self.path!r}")
        self._file = open(self.path, self.mode, encoding="utf-8")
        return self._file    # → the `as f` variable

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        """Called when the `with` block exits — normally OR via exception.

        Parameters:
            exc_type  — exception class, or None if no exception
            exc_val   — exception instance, or None
            exc_tb    — traceback object, or None

        Return True to suppress the exception; return False (or None) to
        let it propagate. Suppress only when you've fully handled it.
        """
        print(f"  [ManagedFile] Closing {self.path!r}")
        if self._file:
            self._file.close()

        if exc_type is not None:
            print(f"  [ManagedFile] Exception occurred: {exc_type.__name__}: {exc_val}")
        return False   # don't suppress exceptions — let them propagate


print("=" * 55)
print("1. ManagedFile — class-based context manager")
print("=" * 55)

# Write a temp file, then read it back through our context manager
import tempfile, os, pathlib

tmp = pathlib.Path(tempfile.mktemp(suffix=".txt"))
tmp.write_text("Hello, context managers!\nLine 2\nLine 3\n", encoding="utf-8")

with ManagedFile(str(tmp)) as f:
    content = f.read()
    print(f"  Read {len(content)} bytes")

# File is closed here — even without the `with`, Python runs __exit__
print(f"  File object closed: {f.closed}")

# Demonstrate exception safety
print("\n  Exception inside the with block:")
try:
    with ManagedFile(str(tmp)) as f:
        line = f.readline()
        raise RuntimeError("Simulated error mid-read")
except RuntimeError as e:
    print(f"  Caught outside: {e}")
# File still gets closed by __exit__ despite the exception

tmp.unlink()  # clean up


# ─────────────────────────────────────────────────────────────────────────────
# 2. TIMER — measure elapsed time with a context manager
# ─────────────────────────────────────────────────────────────────────────────

class Timer:
    """Measures wall-clock time of the `with` block."""

    def __init__(self, label: str = "") -> None:
        self.label   = label
        self.elapsed = 0.0   # seconds; readable after the block

    def __enter__(self) -> "Timer":
        self._start = time.perf_counter()
        return self     # `as t` gets this Timer instance

    def __exit__(self, *args) -> None:
        self.elapsed = time.perf_counter() - self._start
        label = f"[{self.label}] " if self.label else ""
        print(f"  {label}Elapsed: {self.elapsed * 1000:.3f} ms")


print("\n" + "=" * 55)
print("2. Timer context manager")
print("=" * 55)

with Timer("list comprehension") as t:
    result = [x ** 2 for x in range(500_000)]

print(f"  Accessible after block: t.elapsed = {t.elapsed:.6f} s")

with Timer("generator"):
    total = sum(x ** 2 for x in range(500_000))


# ─────────────────────────────────────────────────────────────────────────────
# 3. DatabaseConnection MOCK — setup / teardown pattern
#    Shows the canonical use case: acquire a resource on enter, release on exit.
# ─────────────────────────────────────────────────────────────────────────────

class DatabaseConnection:
    """Simulates connecting to and disconnecting from a database."""

    def __init__(self, host: str, port: int = 5432) -> None:
        self.host   = host
        self.port   = port
        self._conn  = None

    def __enter__(self) -> "DatabaseConnection":
        print(f"  [DB] Connecting to {self.host}:{self.port}...")
        self._conn = f"mock_connection_to_{self.host}"   # pretend we connected
        print(f"  [DB] Connected: {self._conn}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        print(f"  [DB] Closing connection to {self.host}")
        self._conn = None
        if exc_type is ValueError:
            # Selectively suppress only ValueError from this context
            print(f"  [DB] Handled ValueError: {exc_val}")
            return True   # suppress it
        return False

    def query(self, sql: str) -> list[dict]:
        if not self._conn:
            raise RuntimeError("Not connected")
        print(f"  [DB] Executing: {sql!r}")
        return [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]


print("\n" + "=" * 55)
print("3. DatabaseConnection — setup/teardown pattern")
print("=" * 55)

with DatabaseConnection("localhost") as db:
    rows = db.query("SELECT * FROM users")
    print(f"  Got {len(rows)} rows: {[r['name'] for r in rows]}")

print("\n  Testing selective exception suppression:")
with DatabaseConnection("localhost") as db:
    rows = db.query("SELECT * FROM users")
    raise ValueError("Invalid query parameter")   # suppressed by __exit__
print("  Execution continues — ValueError was suppressed")


# ─────────────────────────────────────────────────────────────────────────────
# 4. @contextlib.contextmanager — the generator-based shortcut
#    Instead of a class with __enter__/__exit__, write a generator function
#    with exactly one `yield`. Everything before yield = __enter__.
#    Everything after yield = __exit__.
# ─────────────────────────────────────────────────────────────────────────────

@contextlib.contextmanager
def managed_temp_dir():
    """Create a temporary directory, yield its path, then clean it up."""
    import tempfile, shutil
    path = pathlib.Path(tempfile.mkdtemp())
    print(f"  [tempdir] Created: {path}")
    try:
        yield path          # ← the `as` variable
    finally:
        shutil.rmtree(path)
        print(f"  [tempdir] Cleaned up: {path}")


@contextlib.contextmanager
def suppress_errors(*exception_types):
    """Like contextlib.suppress but prints what was suppressed."""
    try:
        yield
    except exception_types as e:
        print(f"  [suppress] Swallowed {type(e).__name__}: {e}")


print("\n" + "=" * 55)
print("4. @contextlib.contextmanager")
print("=" * 55)

with managed_temp_dir() as tmpdir:
    # Write some files inside the temp directory
    (tmpdir / "a.txt").write_text("hello")
    (tmpdir / "b.txt").write_text("world")
    files = list(tmpdir.iterdir())
    print(f"  Files in tempdir: {[f.name for f in files]}")
# directory is deleted here

with suppress_errors(ZeroDivisionError, ValueError):
    x = 1 / 0   # suppressed


# ─────────────────────────────────────────────────────────────────────────────
# 5. NESTED CONTEXT MANAGERS
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("5. Nested context managers")
print("=" * 55)

tmp_a = pathlib.Path(tempfile.mktemp(suffix=".txt"))
tmp_b = pathlib.Path(tempfile.mktemp(suffix=".txt"))
tmp_a.write_text("line A1\nline A2\n", encoding="utf-8")
tmp_b.write_text("", encoding="utf-8")

# Old style — two indentation levels
with ManagedFile(str(tmp_a), "r") as src:
    with ManagedFile(str(tmp_b), "w") as dst:
        dst.write(src.read())

# Modern style — multiple managers in a single `with` (Python 3.10+)
# (equivalent, less indentation)
tmp_a.write_text("line A1\nline A2\n", encoding="utf-8")
tmp_b.write_text("", encoding="utf-8")

with (
    ManagedFile(str(tmp_a), "r") as src,
    ManagedFile(str(tmp_b), "w") as dst,
    Timer("copy"),
):
    dst.write(src.read())

tmp_a.unlink()
tmp_b.unlink()

print("\nAll cleanup guaranteed, files closed and deleted.")


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Write a `@contextmanager` called `redirected_stdout(filename)` that
#    captures everything printed inside the `with` block and writes it to
#    a file. Restore sys.stdout when the block exits.
#
# 2. Add a `retries` parameter to DatabaseConnection so that if the initial
#    connection fails it automatically tries again up to `retries` times
#    before raising. (You can simulate failure with random.random() < 0.5.)
# ─────────────────────────────────────────────────────────────────────────────
