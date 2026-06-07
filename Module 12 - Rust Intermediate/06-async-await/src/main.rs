// async-await: demonstrates asynchronous programming with tokio
//
// async/await is for I/O-bound concurrency: network requests, file I/O, timers.
// An async function returns a Future — it doesn't execute until .await'd.
// tokio is the async runtime: it schedules futures onto a thread pool.
//
// Key mental model:
//   Threads  → OS-managed, ~8MB stack each, good for CPU-bound work
//   async    → tokio-managed, lightweight tasks, good for I/O-bound work

use tokio::time::{sleep, Duration};
use tokio::sync::mpsc; // tokio's async-aware channel

// #[tokio::main] transforms main() into an async entry point
// It starts the tokio runtime and runs the async main future
#[tokio::main]
async fn main() {
    example_basic_async().await;
    example_concurrent_tasks().await;
    example_channels().await;
    example_select().await;
    example_http_fetch().await;
}

// ── 1. Basic async fn and .await ─────────────────────────────────────────────
// `async fn` always returns a Future<Output = T>
// Calling an async fn does NOT execute it — it returns a Future
// `.await` suspends the current task until the Future completes
async fn example_basic_async() {
    println!("=== Basic async/await ===");

    // greet is an async fn — calling it returns a Future
    // .await drives it to completion
    greet("alice").await;
    greet("bob").await; // these run SEQUENTIALLY — each .await waits

    println!();
}

async fn greet(name: &str) {
    // sleep suspends this task without blocking the thread
    // The runtime can run other tasks while we're sleeping
    sleep(Duration::from_millis(50)).await;
    println!("  Hello, {name}!");
}

// ── 2. Concurrent tasks with tokio::spawn ────────────────────────────────────
// tokio::spawn schedules a future to run concurrently on the runtime
// It's like thread::spawn but for async tasks (much cheaper)
async fn example_concurrent_tasks() {
    println!("=== Concurrent Tasks (tokio::spawn) ===");

    let start = std::time::Instant::now();

    // Spawn three tasks — all run concurrently
    let task1 = tokio::spawn(simulate_work("fetch-users",    100));
    let task2 = tokio::spawn(simulate_work("fetch-messages", 150));
    let task3 = tokio::spawn(simulate_work("fetch-servers",  80));

    // Join all — wait for all to complete
    // tokio::join! waits for all futures concurrently (NOT sequentially)
    let (r1, r2, r3) = tokio::join!(task1, task2, task3);

    // Each spawn returns JoinHandle<T>; .unwrap() gets the inner Result
    println!("  {}", r1.unwrap());
    println!("  {}", r2.unwrap());
    println!("  {}", r3.unwrap());

    // Should be ~150ms (the longest task), NOT 100+150+80=330ms
    println!("  Total elapsed: {:?} (concurrent, not sequential)\n", start.elapsed());
}

async fn simulate_work(task_name: &str, millis: u64) -> String {
    sleep(Duration::from_millis(millis)).await;
    format!("{task_name} completed in {millis}ms")
}

// ── 3. Async channels ────────────────────────────────────────────────────────
// tokio's mpsc channel is async-aware — send/recv are .await-able
async fn example_channels() {
    println!("=== Async Channels ===");

    // Bounded channel — buffer of 32; sender .awaits when buffer is full
    let (tx, mut rx) = mpsc::channel::<String>(32);

    // Spawn a producer task
    let producer = tokio::spawn(async move {
        for i in 0..5 {
            let msg = format!("message-{i}");
            println!("  [producer] sending: {msg}");
            tx.send(msg).await.expect("receiver dropped");
            sleep(Duration::from_millis(20)).await;
        }
        // tx dropped here — signals receiver that channel is closed
    });

    // Consumer in the current task
    while let Some(msg) = rx.recv().await {
        println!("  [consumer] received: {msg}");
    }

    producer.await.expect("producer task panicked");
    println!();
}

// ── 4. tokio::select! — wait on multiple futures, take the first ─────────────
// select! is like a race: whichever branch completes first wins
// All other branches are dropped (cancelled)
async fn example_select() {
    println!("=== tokio::select! ===");

    // Simulate two operations — we only care about whichever finishes first
    let fast_op = sleep(Duration::from_millis(50));
    let slow_op = sleep(Duration::from_millis(200));

    tokio::select! {
        _ = fast_op => {
            println!("  Fast operation completed first!");
        }
        _ = slow_op => {
            println!("  Slow operation completed first (shouldn't happen)");
        }
    }

    // select! with a timeout pattern
    let long_running = simulate_work("database-query", 300);
    let timeout = sleep(Duration::from_millis(100));

    tokio::select! {
        result = long_running => {
            println!("  Query finished: {result}");
        }
        _ = timeout => {
            println!("  Timed out waiting for database query!");
        }
    }

    println!();
}

// ── 5. HTTP fetch with reqwest ───────────────────────────────────────────────
// reqwest is an async HTTP client built on top of tokio
async fn example_http_fetch() {
    println!("=== HTTP Fetch with reqwest ===");

    // reqwest::get returns a Future — .await drives the HTTP request
    match reqwest::get("https://httpbin.org/json").await {
        Ok(response) => {
            println!("  Status: {}", response.status());

            // .json::<T>() deserialises the response body into T
            // serde_json handles the parsing
            match response.json::<serde_json::Value>().await {
                Ok(body) => {
                    println!("  Body (truncated): {:.100}", body.to_string());
                }
                Err(e) => println!("  Failed to parse JSON: {e}"),
            }
        }
        Err(e) => {
            // Network errors, DNS failures, etc.
            println!("  HTTP request failed: {e}");
            println!("  (This is expected if running without internet access)");
        }
    }

    // Fetch multiple URLs concurrently
    println!("\n  Fetching two URLs concurrently...");
    let urls = [
        "https://httpbin.org/get",
        "https://httpbin.org/uuid",
    ];

    let futures: Vec<_> = urls.iter()
        .map(|url| fetch_status(url))
        .collect();

    // futures::future::join_all would work too; tokio::join! requires known count
    let results = futures::future::join_all(futures).await;
    for result in results {
        println!("  {result}");
    }
}

async fn fetch_status(url: &str) -> String {
    match reqwest::get(url).await {
        Ok(r)  => format!("{url} → {}", r.status()),
        Err(e) => format!("{url} → error: {e}"),
    }
}

// Exercise: Write an async function `fetch_all_users(ids: &[u32]) -> Vec<String>`
// that fetches https://jsonplaceholder.typicode.com/users/{id} for each id concurrently.
// Use tokio::spawn or futures::future::join_all.
// Add a 2-second timeout to the entire operation using tokio::time::timeout().
