# Context Managers

## What You'll Learn

- What the `with` statement does and why it exists
- How `__enter__` and `__exit__` work
- How to write a context manager with `@contextlib.contextmanager`
- Practical patterns: file handling, timing, database connections
- How to nest context managers

## Explanation

Any time you acquire a resource (open a file, connect to a database, acquire a lock,
start a timer) you need to release it afterwards — even if an exception occurs in
between. The traditional `try/finally` pattern guarantees this but is verbose.

Context managers wrap that pattern in a clean `with` statement. Python calls
`__enter__` on entry and `__exit__` on exit, **always**, whether the block exited
normally, via `return`, via `break`, or via an exception.

The built-in `open()` function is a context manager. So is `threading.Lock()`, 
`unittest.mock.patch`, and `decimal.localcontext`.

## Key Concepts

**The protocol:**

```python
class MyContextManager:
    def __enter__(self):
        # Acquire resource, set up state
        return self          # the value assigned to the `as` variable

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        # Release resource — ALWAYS called
        # exc_type/exc_val/exc_tb are None if no exception occurred
        # Return True to suppress the exception
        # Return False (or None) to let it propagate
        return False

with MyContextManager() as obj:
    use(obj)
# __exit__ is guaranteed to run here
```

**Class-based — a file manager:**

```python
class ManagedFile:
    def __init__(self, path, mode="r"):
        self.path = path
        self.mode = mode

    def __enter__(self):
        self._file = open(self.path, self.mode)
        return self._file

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._file.close()
        return False    # propagate exceptions

with ManagedFile("data.txt") as f:
    content = f.read()
# f is closed here, even if f.read() raised an exception
```

**Generator-based with `@contextlib.contextmanager`:**

```python
from contextlib import contextmanager

@contextmanager
def managed_temp_dir():
    import tempfile, shutil, pathlib
    path = pathlib.Path(tempfile.mkdtemp())
    try:
        yield path          # everything before yield = __enter__
    finally:
        shutil.rmtree(path) # everything after yield = __exit__ (always runs)

with managed_temp_dir() as tmpdir:
    (tmpdir / "output.txt").write_text("results")
# directory deleted here
```

**Timing code blocks:**

```python
class Timer:
    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.elapsed = time.perf_counter() - self._start
        print(f"Elapsed: {self.elapsed*1000:.1f} ms")

with Timer() as t:
    result = expensive_computation()

print(t.elapsed)   # accessible after the block
```

**Selectively suppressing exceptions:**

```python
def __exit__(self, exc_type, exc_val, exc_tb):
    if exc_type is ValueError:
        log(f"Handled: {exc_val}")
        return True    # suppress — code after `with` continues
    return False       # propagate everything else

# Or use contextlib.suppress:
from contextlib import suppress
with suppress(FileNotFoundError):
    os.remove("maybe_exists.txt")
```

**Nested context managers (Python 3.10+ single `with`):**

```python
with (
    open("input.txt")  as src,
    open("output.txt", "w") as dst,
    Timer("copy"),
):
    dst.write(src.read())
```

**The `__exit__` signature explained:**

| Parameter | Value when exception occurred | Value when no exception |
|---|---|---|
| `exc_type` | The exception class (e.g. `ValueError`) | `None` |
| `exc_val` | The exception instance | `None` |
| `exc_tb` | The traceback object | `None` |

## Try It

```
python main.py
```

Observe the output carefully:
- When does "Closing" print relative to exception messages?
- What happens when `__exit__` returns `True` vs `False`?

## Summary

Context managers guarantee cleanup through the `__enter__`/`__exit__` protocol.
Use a class when you need fine-grained control over exception handling.
Use `@contextlib.contextmanager` when a `try/finally` generator is sufficient.
The golden rule: **if you acquire it, wrap it in a context manager**.
