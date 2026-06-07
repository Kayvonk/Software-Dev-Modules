"""
Lesson 07: Concurrency — Threading, Multiprocessing, and asyncio
Module 05 — Python Intermediate and OOP

Python offers three concurrency models. Picking the wrong one is the most
common beginner mistake:

  threading      → I/O-bound work (network requests, file reads, database calls)
                   Threads release the GIL while waiting for I/O, so you get
                   real parallelism for I/O even though only one thread runs
                   Python bytecode at a time.

  multiprocessing → CPU-bound work (number crunching, image processing, ML)
                    Each process has its own GIL, so multiple cores are used.
                    Higher overhead than threads (separate memory space).

  asyncio        → I/O-bound work with many concurrent tasks (thousands of
                    simultaneous connections). Single-threaded cooperative
                    multitasking — no GIL issues, very low overhead.

THE GIL (Global Interpreter Lock):
  CPython (the standard Python interpreter) has a mutex that prevents more
  than one thread from executing Python bytecode at the same time. This means
  threading does NOT speed up CPU-bound Python code. For I/O-bound work it
  doesn't matter because threads release the GIL while blocked on I/O.
"""

import threading
import time
import random
import multiprocessing
import asyncio
from concurrent.futures import ThreadPoolExecutor


# ─────────────────────────────────────────────────────────────────────────────
# 1. threading.Thread — concurrent I/O-bound work
#    Simulate downloading multiple URLs concurrently.
#    Real code would use `requests.get(url)` — the simulated sleep stands in
#    for network latency, which is where threads help the most.
# ─────────────────────────────────────────────────────────────────────────────

URLS = [
    "https://example.com/page1",
    "https://example.com/page2",
    "https://example.com/page3",
    "https://api.example.com/users",
    "https://api.example.com/posts",
]

def simulate_download(url: str, results: list, index: int) -> None:
    """Simulate a network download with random latency."""
    delay = random.uniform(0.2, 0.8)
    time.sleep(delay)                       # GIL is released during sleep → other threads run
    results[index] = f"<html from {url}>"  # store result by index (pre-allocated list is safe)
    print(f"  [Thread-{index}] {url} → {delay:.2f}s")

print("=" * 55)
print("1. threading.Thread — concurrent downloads")
print("=" * 55)

# Sequential — one after another
start = time.perf_counter()
sequential_results = [None] * len(URLS)
for i, url in enumerate(URLS):
    simulate_download(url, sequential_results, i)
sequential_time = time.perf_counter() - start
print(f"  Sequential total: {sequential_time:.2f}s\n")

# Threaded — all at once
results = [None] * len(URLS)
threads = []

start = time.perf_counter()
for i, url in enumerate(URLS):
    t = threading.Thread(
        target=simulate_download,
        args=(url, results, i),
        name=f"DownloadThread-{i}",
    )
    threads.append(t)
    t.start()          # start returns immediately; thread runs concurrently

for t in threads:
    t.join()           # wait for this thread to finish before moving on

threaded_time = time.perf_counter() - start
print(f"\n  Threaded total: {threaded_time:.2f}s")
print(f"  Speedup: {sequential_time / threaded_time:.1f}x")
print(f"  Results: {[r[:20] for r in results]}")


# ─────────────────────────────────────────────────────────────────────────────
# 2. threading.Lock — protecting shared state
#    Without a Lock, multiple threads reading-and-writing the same variable
#    can produce incorrect results (a race condition).
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("2. threading.Lock — shared state")
print("=" * 55)

# BAD — race condition (uncomment to see non-deterministic results)
# counter = 0
# def increment_unsafe():
#     global counter
#     for _ in range(100_000):
#         counter += 1   # read-modify-write: NOT atomic!

# GOOD — lock prevents concurrent modification
counter = 0
lock    = threading.Lock()

def increment_safe() -> None:
    global counter
    for _ in range(100_000):
        with lock:       # acquire on enter, release on exit (even on exception)
            counter += 1

threads = [threading.Thread(target=increment_safe) for _ in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()

expected = 5 * 100_000
print(f"  Expected: {expected:,}")
print(f"  Actual:   {counter:,}")
print(f"  Correct:  {counter == expected}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. ThreadPoolExecutor — higher-level thread management
#    The `concurrent.futures` module gives you a cleaner API for managing
#    a pool of threads (or processes) and collecting their results.
# ─────────────────────────────────────────────────────────────────────────────

def fetch_page(url: str) -> str:
    """Simulate fetching a page; returns content string."""
    time.sleep(random.uniform(0.1, 0.4))
    return f"content:{url.split('/')[-1]}"

print("\n" + "=" * 55)
print("3. ThreadPoolExecutor")
print("=" * 55)

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as executor:
    # map() submits all calls, returns results in order
    pages = list(executor.map(fetch_page, URLS))
elapsed = time.perf_counter() - start

for url, page in zip(URLS, pages):
    print(f"  {url.split('/')[-1]:10s} → {page}")
print(f"  Total: {elapsed:.2f}s")


# ─────────────────────────────────────────────────────────────────────────────
# 4. multiprocessing.Pool.map — CPU-bound work
#    The GIL is NOT shared between processes, so each core can run
#    Python bytecode simultaneously. Use for heavy computation.
# ─────────────────────────────────────────────────────────────────────────────

def is_prime(n: int) -> bool:
    """CPU-bound primality test (trial division)."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n ** 0.5) + 1, 2):
        if n % i == 0:
            return False
    return True

def count_primes_in_range(args: tuple[int, int]) -> int:
    """Count primes in [start, end). Accepts a tuple for Pool.map compatibility."""
    start, end = args
    return sum(1 for n in range(start, end) if is_prime(n))

# multiprocessing code MUST be inside if __name__ == "__main__" on Windows
# because Windows spawns new processes by forking (it reimports the module).
if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("4. multiprocessing.Pool — CPU-bound computation")
    print("=" * 55)

    LIMIT = 500_000
    NUM_WORKERS = multiprocessing.cpu_count()
    chunk_size  = LIMIT // NUM_WORKERS
    ranges = [(i * chunk_size, (i + 1) * chunk_size) for i in range(NUM_WORKERS)]

    # Sequential
    start = time.perf_counter()
    seq_count = count_primes_in_range((2, LIMIT))
    seq_time  = time.perf_counter() - start
    print(f"  Sequential: {seq_count:,} primes in {seq_time:.2f}s")

    # Parallel — each chunk runs in a separate process
    start = time.perf_counter()
    with multiprocessing.Pool(processes=NUM_WORKERS) as pool:
        chunk_counts = pool.map(count_primes_in_range, ranges)
    parallel_count = sum(chunk_counts)
    parallel_time  = time.perf_counter() - start
    print(f"  Parallel ({NUM_WORKERS} workers): {parallel_count:,} primes in {parallel_time:.2f}s")
    print(f"  Speedup: {seq_time / parallel_time:.1f}x  (CPU count: {NUM_WORKERS})")


# ─────────────────────────────────────────────────────────────────────────────
# 5. asyncio — cooperative multitasking for I/O
#    async def defines a coroutine (a pauseable function).
#    await suspends the current coroutine until the awaited thing completes,
#    allowing the event loop to run other coroutines meanwhile.
#    asyncio.gather() runs multiple coroutines concurrently.
# ─────────────────────────────────────────────────────────────────────────────

async def async_fetch(url: str, session_id: int) -> str:
    """Simulate an async HTTP GET. asyncio.sleep yields control to the event
    loop — other coroutines run while we 'wait' for the network."""
    delay = random.uniform(0.1, 0.5)
    print(f"  [async] Starting {url}")
    await asyncio.sleep(delay)          # non-blocking sleep — event loop runs others
    result = f"<html from {url}>"
    print(f"  [async] Done    {url} ({delay:.2f}s)")
    return result

async def main_async() -> None:
    """Run all fetches concurrently using asyncio.gather."""
    print("\n" + "=" * 55)
    print("5. asyncio — async/await")
    print("=" * 55)

    start = time.perf_counter()

    # gather() starts all coroutines concurrently and waits for all to finish.
    # Unlike threads, there's only ONE thread — context switches happen at `await`.
    results = await asyncio.gather(
        *[async_fetch(url, i) for i, url in enumerate(URLS)]
    )

    elapsed = time.perf_counter() - start
    print(f"\n  All done in {elapsed:.2f}s")
    print(f"  Results: {len(results)} pages fetched")

    # asyncio.create_task — schedule a coroutine without waiting immediately
    print("\n  Using create_task:")
    task1 = asyncio.create_task(async_fetch("https://a.com", 0))
    task2 = asyncio.create_task(async_fetch("https://b.com", 1))
    # Do other work here while tasks run...
    r1 = await task1
    r2 = await task2
    print(f"  task1: {r1[:30]}")
    print(f"  task2: {r2[:30]}")

# Run the async entry point
# asyncio.run() creates an event loop, runs the coroutine, then closes the loop.
if __name__ == "__main__":
    asyncio.run(main_async())

    # ─────────────────────────────────────────────────────────────────────────
    # SUMMARY — when to use what
    # ─────────────────────────────────────────────────────────────────────────
    print("\n" + "=" * 55)
    print("When to use which model")
    print("=" * 55)
    print("""
  threading         → I/O-bound, existing synchronous code, simple
  ThreadPoolExecutor→ I/O-bound, cleaner API with futures
  asyncio           → I/O-bound, many concurrent connections, modern code
  multiprocessing   → CPU-bound, needs multiple cores
  """)


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Rewrite the threaded download simulation using asyncio.gather instead.
#    Compare the code style — how much simpler is the async version?
#
# 2. Add a threading.Semaphore(3) to the download simulation so that at most
#    3 downloads run at the same time regardless of how many URLs you have.
# ─────────────────────────────────────────────────────────────────────────────
