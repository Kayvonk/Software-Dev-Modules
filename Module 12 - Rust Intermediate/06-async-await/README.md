# Async/Await in Rust

## What You'll Learn
- What `async fn` and `.await` do
- Why async exists: I/O-bound vs CPU-bound concurrency
- The tokio runtime and `#[tokio::main]`
- `tokio::spawn` for concurrent task scheduling
- `tokio::time::sleep` and timeouts
- `tokio::select!` for racing futures
- Async HTTP with reqwest
- Async channels (`tokio::sync::mpsc`)

## Explanation

Async/await is Rust's solution for high-concurrency I/O-bound workloads. It lets you write code that *looks* sequential but runs concurrently.

The key insight: when you wait for the network, disk, or a timer, your CPU is idle. With regular threads, that idle thread still consumes ~8MB of stack memory. With async tasks, the memory overhead is kilobytes, and the runtime can run thousands of tasks on a handful of threads.

**Async is NOT faster for CPU-bound work.** Use `std::thread` (or `rayon`) for heavy computation. Use `async/await` for anything that spends most of its time waiting for I/O.

## Key Concepts

### async fn — returns a Future

```rust
// This does NOT execute immediately
async fn fetch_data(url: &str) -> String {
    // .await suspends this task; runtime runs other tasks in the meantime
    let response = reqwest::get(url).await.unwrap();
    response.text().await.unwrap()
}

// Calling fetch_data returns a Future<Output = String>
let future = fetch_data("https://example.com"); // nothing happens yet
let result = future.await;                      // NOW it executes
```

### #[tokio::main] — the runtime

Rust async needs a runtime to drive futures. Tokio is the dominant choice.

```rust
#[tokio::main]
async fn main() {
    // tokio starts a thread pool and runs this future
    do_stuff().await;
}

// For tests:
#[tokio::test]
async fn test_something() {
    assert_eq!(2 + 2, 4);
}
```

Tokio features in `Cargo.toml`:
```toml
tokio = { version = "1", features = ["full"] }
# Or pick only what you need:
tokio = { version = "1", features = ["rt-multi-thread", "time", "sync", "macros"] }
```

### Sequential vs concurrent

```rust
// SEQUENTIAL — greet("alice") finishes before greet("bob") starts
greet("alice").await;
greet("bob").await;
// Total time: 100ms + 100ms = 200ms

// CONCURRENT — both start immediately, run side-by-side
tokio::join!(greet("alice"), greet("bob"));
// Total time: ~100ms (the longer of the two)

// CONCURRENT with spawn — fully independent tasks
let h1 = tokio::spawn(greet("alice"));
let h2 = tokio::spawn(greet("bob"));
h1.await.unwrap();
h2.await.unwrap();
```

### tokio::time

```rust
use tokio::time::{sleep, timeout, Duration, Instant};

// Non-blocking sleep
sleep(Duration::from_secs(1)).await;

// Timeout — wraps any Future
match timeout(Duration::from_secs(5), slow_operation()).await {
    Ok(result) => println!("Completed: {result:?}"),
    Err(_)     => println!("Timed out!"),
}

// Interval — fire repeatedly
let mut interval = tokio::time::interval(Duration::from_millis(100));
loop {
    interval.tick().await;
    println!("tick");
}
```

### tokio::select! — race futures

```rust
tokio::select! {
    result = database_query() => {
        println!("Query finished: {result:?}");
    }
    _ = sleep(Duration::from_secs(5)) => {
        println!("Query timed out");
    }
}
// Whichever branch completes first wins; others are dropped (cancelled)
```

### Async HTTP with reqwest

```rust
// GET request
let body = reqwest::get("https://api.example.com/users")
    .await?
    .json::<Vec<User>>()
    .await?;

// POST with JSON
let client = reqwest::Client::new();
let response = client
    .post("https://api.example.com/users")
    .json(&new_user)
    .send()
    .await?;
```

### Async channels

```rust
use tokio::sync::mpsc;

let (tx, mut rx) = mpsc::channel::<String>(32); // bounded buffer

tokio::spawn(async move {
    tx.send("hello".to_string()).await.unwrap();
});

while let Some(msg) = rx.recv().await {
    println!("{msg}");
}
```

For a one-shot value (single producer, single receiver, one message):
```rust
let (tx, rx) = tokio::sync::oneshot::channel::<String>();
tokio::spawn(async move { tx.send("done".to_string()).unwrap(); });
let result = rx.await.unwrap();
```

### Async vs threads trade-offs

| | std::thread | async/await |
|---|---|---|
| Best for | CPU-bound (compute) | I/O-bound (network, disk) |
| Memory per task | ~8MB stack | ~kilobytes |
| Scheduling | OS kernel | tokio runtime (user-space) |
| Scalability | Thousands of threads | Millions of tasks |
| Complexity | Simple | Requires async throughout |
| Blocking calls | Safe | Must use `tokio::task::spawn_blocking` |

### The async contagion rule

If you call an async fn, you must `.await` it. If you `.await`, you must be in an async context. This means async "spreads" up your call stack — plan accordingly.

For blocking code inside async (CPU-heavy computation, blocking I/O):
```rust
// spawn_blocking runs on a dedicated thread pool — doesn't block the async runtime
let result = tokio::task::spawn_blocking(|| {
    expensive_cpu_computation() // blocking is OK here
}).await.unwrap();
```

## Common Mistakes

**1. Calling a blocking function inside async**
```rust
async fn bad() {
    std::thread::sleep(Duration::from_secs(1)); // BLOCKS the entire thread!
    tokio::time::sleep(Duration::from_secs(1)).await; // correct
}
```

**2. Forgetting .await**
```rust
let result = fetch_data(url); // returns a Future, does nothing
let result = fetch_data(url).await; // actually runs it
```

**3. Holding a std::sync::Mutex across an await**
Use `tokio::sync::Mutex` in async code, or restructure to not hold the lock across await points.

**4. Sequential .await when you want concurrency**
```rust
// Slow — sequential
let a = fetch(url1).await;
let b = fetch(url2).await;

// Fast — concurrent
let (a, b) = tokio::join!(fetch(url1), fetch(url2));
```

## Try It

1. Write an async function that fetches `https://jsonplaceholder.typicode.com/posts/1` and prints the title field. Add a 3-second timeout.
2. Fetch five different post IDs concurrently using `futures::future::join_all`. Measure how long it takes versus fetching them sequentially.
3. Build a simple async task queue: the main task sends work items through a `tokio::sync::mpsc` channel. A worker task processes each item (simulate with `sleep`). Print when each item is processed.
4. Use `tokio::select!` to implement a countdown timer that can be cancelled: race a 5-second sleep against a channel receive. Send a cancellation signal after 2 seconds.

## Summary

Async/await enables high-concurrency I/O-bound programs without the memory cost of OS threads. An `async fn` returns a `Future` that does nothing until `.await`-ed. Tokio is the runtime that drives futures on a thread pool. Use `tokio::join!` or `tokio::spawn` to run futures concurrently. `tokio::select!` races futures and picks the winner. For CPU-heavy work, stick with regular threads — async is not the right tool. The rule: if it compiles and you've avoided blocking calls, your async code is correct.
