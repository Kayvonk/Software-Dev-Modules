# Concurrency — Threading, Multiprocessing, and asyncio

## What You'll Learn

- The three Python concurrency models and when to use each
- What the GIL is and why it matters
- `threading.Thread` for concurrent I/O-bound work
- `threading.Lock` to protect shared state from race conditions
- `multiprocessing.Pool` for CPU-bound parallel computation
- `async def`, `await`, `asyncio.gather`, and `asyncio.create_task`

## Explanation

Concurrency means doing more than one thing at a time. Python gives you three
distinct tools with different trade-offs:

| Model | Best for | GIL? | Overhead |
|---|---|---|---|
| `threading` | I/O-bound (network, disk) | Yes — only 1 thread runs Python at a time | Low |
| `multiprocessing` | CPU-bound (computation) | No — each process has its own | High (separate memory) |
| `asyncio` | I/O-bound with many connections | Yes — single thread | Very low |

**The GIL (Global Interpreter Lock):** CPython's internal lock means only one thread
executes Python bytecode at a time. This makes CPU-bound threading useless for speedups.
However, threads *do* release the GIL when blocked on I/O (network, file), so you get
true concurrency for those workloads.

## Key Concepts

**`threading.Thread` — spawn and join:**

```python
import threading, time

def download(url, results, index):
    time.sleep(0.5)               # GIL released while sleeping/doing I/O
    results[index] = f"<html from {url}>"

results = [None] * 3
threads = [
    threading.Thread(target=download, args=(url, results, i))
    for i, url in enumerate(["a.com", "b.com", "c.com"])
]
for t in threads: t.start()    # all three start immediately
for t in threads: t.join()     # wait for all to finish
print(results)
```

**`threading.Lock` — prevent race conditions:**

```python
counter = 0
lock = threading.Lock()

def safe_increment():
    global counter
    for _ in range(100_000):
        with lock:          # only one thread at a time
            counter += 1   # read-modify-write is now atomic
```

Without the lock, `counter += 1` (read, add, write) can be interrupted between
steps by another thread — producing a wrong final count.

**`multiprocessing.Pool.map` — parallel CPU work:**

```python
import multiprocessing

def heavy_compute(n):
    return sum(i*i for i in range(n))

with multiprocessing.Pool(processes=4) as pool:
    results = pool.map(heavy_compute, [100_000, 200_000, 300_000, 400_000])
    # Each call runs in a separate process on a separate CPU core
```

Note: on Windows, multiprocessing code must be inside `if __name__ == "__main__":`.

**`async def` and `await`:**

```python
import asyncio

async def fetch(url: str) -> str:
    await asyncio.sleep(0.3)     # yields control to the event loop
    return f"<html from {url}>"

async def main():
    # gather runs all coroutines concurrently on a single thread
    results = await asyncio.gather(
        fetch("a.com"),
        fetch("b.com"),
        fetch("c.com"),
    )
    print(results)    # all three finish in ~0.3s, not 0.9s

asyncio.run(main())
```

**`asyncio.create_task` — fire and forget (with handle):**

```python
async def main():
    task1 = asyncio.create_task(fetch("a.com"))  # starts immediately
    task2 = asyncio.create_task(fetch("b.com"))  # starts immediately

    # Do other work here while both run...

    r1 = await task1   # wait for task1's result
    r2 = await task2   # wait for task2's result
```

**`ThreadPoolExecutor` — clean thread pool API:**

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    pages = list(executor.map(fetch_page, urls))
    # results are in the same order as urls
```

## Try It

```
python main.py
```

Watch the timing numbers:
- Sequential downloads add up (0.2 + 0.5 + ...).
- Threaded downloads finish in roughly the time of the *slowest* one.
- The multiprocessing section shows how CPU count affects speedup.
- asyncio section shows all five "fetches" starting before any finishes.

## Summary

```
I/O bound (files, network, databases)
    → a few tasks:  threading.Thread or ThreadPoolExecutor
    → many tasks:   asyncio (lower overhead, scales to thousands)

CPU bound (math, parsing, compression)
    → multiprocessing.Pool (bypasses the GIL with separate processes)
```

The GIL is not a bug — it simplifies CPython's implementation and makes
single-threaded Python faster. It just means threads don't help CPU-bound work.
For that, use processes. For everything else (most real programs), threading and
asyncio work great.
