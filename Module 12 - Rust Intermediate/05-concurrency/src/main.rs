// concurrency: demonstrates safe concurrent programming in Rust
//
// Rust's ownership system makes data races IMPOSSIBLE at compile time.
// The Send and Sync marker traits are the compile-time guarantees:
//   Send  — safe to transfer ownership to another thread
//   Sync  — safe to share a reference between threads (&T is Send if T: Sync)
//
// If it compiles, it's thread-safe.

use std::sync::{Arc, Mutex};
use std::sync::mpsc; // multi-producer, single-consumer channel
use std::thread;
use std::time::Duration;

fn main() {
    example_spawn_and_join();
    example_shared_counter();
    example_channels_producer_consumer();
    example_multiple_producers();
}

// ── 1. Basic thread spawn + join ─────────────────────────────────────────────
fn example_spawn_and_join() {
    println!("=== Thread Spawn & Join ===");

    // thread::spawn takes a closure and runs it on a new OS thread
    // The closure must be 'static (no references to stack data)
    // `move` moves captured variables into the closure — transfers ownership
    let handle = thread::spawn(move || {
        for i in 0..5 {
            println!("  [worker thread] iteration {i}");
            thread::sleep(Duration::from_millis(10));
        }
        // Return value from thread — becomes the Ok() in handle.join()
        "thread finished"
    });

    // Main thread continues here concurrently
    println!("  [main thread] spawned worker");

    // join() blocks until the thread finishes; returns Result<T, Box<dyn Any>>
    let result = handle.join().expect("Thread panicked");
    println!("  [main thread] worker returned: {result}\n");
}

// ── 2. Shared state with Arc<Mutex<T>> ───────────────────────────────────────
//
// Arc  = Atomically Reference Counted — shared ownership across threads
// Mutex = Mutual Exclusion — only one thread can hold the lock at a time
//
// Arc<T>       is Sync if T: Send + Sync
// Mutex<T>     is Send + Sync if T: Send
// Arc<Mutex<T>> is the standard pattern for shared mutable state
fn example_shared_counter() {
    println!("=== Shared Counter with Arc<Mutex<T>> ===");

    // Arc::new wraps the Mutex — clone the Arc to share it (not the Mutex)
    let counter = Arc::new(Mutex::new(0u32));

    let mut handles = vec![];

    for thread_id in 0..4 {
        // Clone the Arc — increments the reference count, does NOT copy the data
        let counter_clone = Arc::clone(&counter);

        let handle = thread::spawn(move || {
            for _ in 0..25 {
                // lock() blocks until the mutex is available, returns MutexGuard
                // MutexGuard implements Drop — lock is released when guard goes out of scope
                let mut count = counter_clone.lock().expect("Mutex poisoned");
                *count += 1; // dereference the guard to access the u32
            } // <-- MutexGuard dropped here; lock released automatically
            println!("  Thread {thread_id} finished its increments");
        });
        handles.push(handle);
    }

    // Wait for all threads
    for h in handles {
        h.join().expect("Thread panicked");
    }

    let final_count = *counter.lock().unwrap();
    // 4 threads * 25 increments = 100 — guaranteed, no race condition
    println!("  Final counter: {final_count} (expected 100)\n");
}

// ── 3. Channels — producer/consumer ─────────────────────────────────────────
//
// mpsc = multi-producer, single-consumer
// Channels transfer OWNERSHIP of data — no shared memory needed
// This is Rust's "share memory by communicating" model (borrowed from Go)
fn example_channels_producer_consumer() {
    println!("=== Channels: Producer / Consumer ===");

    // tx = transmitter (sender), rx = receiver
    // The generic type is inferred from what we send
    let (tx, rx) = mpsc::channel::<String>();

    // Producer thread — moves tx into the closure
    let producer = thread::spawn(move || {
        let messages = vec![
            "Hello from thread!".to_string(),
            "Message 2".to_string(),
            "Message 3".to_string(),
        ];

        for msg in messages {
            println!("  [producer] sending: {msg}");
            // send() returns Err if receiver has been dropped
            tx.send(msg).expect("Receiver dropped");
            thread::sleep(Duration::from_millis(20));
        }
        // tx dropped here — signals to receiver that no more messages are coming
    });

    // Consumer (main thread) — recv() blocks until a message arrives
    // Returns Err when the channel is disconnected (all senders dropped)
    for received in rx {
        // rx implements Iterator — iterates until channel disconnects
        println!("  [consumer] received: {received}");
    }

    producer.join().expect("Producer panicked");
    println!("  Channel closed — all messages processed\n");
}

// ── 4. Multiple producers sharing one sender ─────────────────────────────────
fn example_multiple_producers() {
    println!("=== Multiple Producers, Single Consumer ===");

    let (tx, rx) = mpsc::channel::<String>();
    let mut handles = vec![];

    for producer_id in 0..3 {
        // Clone the sender — all clones send to the same receiver
        let tx_clone = tx.clone();

        let handle = thread::spawn(move || {
            for msg_id in 0..3 {
                let message = format!("producer-{producer_id} msg-{msg_id}");
                tx_clone.send(message).expect("Receiver dropped");
                thread::sleep(Duration::from_millis(10));
            }
        });
        handles.push(handle);
    }

    // Drop the original tx — only the clones remain
    // When all clones are dropped, rx will stop blocking
    drop(tx);

    // Collect all messages — order is not guaranteed across threads
    let mut messages: Vec<String> = rx.iter().collect();
    messages.sort(); // sort for deterministic output
    for msg in &messages {
        println!("  Received: {msg}");
    }
    println!("  Total messages: {} (expected 9)", messages.len());

    for h in handles {
        h.join().expect("Thread panicked");
    }

    println!("\n=== Send + Sync Trait Summary ===");
    println!("  Arc<T>          — shared ownership, thread-safe reference counting");
    println!("  Mutex<T>        — mutual exclusion lock, interior mutability");
    println!("  Arc<Mutex<T>>   — shared mutable state across threads");
    println!("  mpsc::channel   — ownership-transferring message passing");
    println!("  thread::spawn   — requires 'static + Send closure");

    // Exercise: Spawn 8 threads. Each thread generates 10 random-ish numbers
    // (use thread ID * iteration as a stand-in). Send them through a channel.
    // In the receiver, compute the sum of all 80 numbers.
}
