# Concurrency in Rust

## What You'll Learn
- How to spawn OS threads with `std::thread`
- Sharing state safely with `Arc<Mutex<T>>`
- Passing messages between threads with `std::sync::mpsc` channels
- What the `Send` and `Sync` marker traits mean
- Why Rust's ownership rules make data races impossible at compile time

## Explanation

Rust's central promise for concurrency: **if it compiles, it's thread-safe**. This is enforced through the type system — not at runtime.

Other languages guard against data races with documentation ("don't call this from two threads"), conventions, or runtime checks. Rust makes unsafe concurrent access a **compile error**.

The two mechanisms:
1. **Shared state** — `Arc<Mutex<T>>` for data multiple threads read and write
2. **Message passing** — channels transfer ownership of data between threads (no sharing needed)

## Key Concepts

### Spawning threads

```rust
use std::thread;

let handle = thread::spawn(move || {
    // `move` transfers ownership of captured variables into the closure
    // The closure must be 'static — cannot borrow from the calling stack frame
    println!("Hello from thread!");
    42  // return value
});

// join() blocks until thread finishes; returns Result<ReturnType, PanicPayload>
let value = handle.join().expect("thread panicked");
assert_eq!(value, 42);
```

### Arc<Mutex<T>> — shared mutable state

```rust
use std::sync::{Arc, Mutex};

// Arc = Atomically Reference Counted — cheap shared ownership
// Mutex = Mutual Exclusion — only one thread holds the lock at a time
let shared = Arc::new(Mutex::new(Vec::<String>::new()));

let shared_clone = Arc::clone(&shared); // increments ref count; no data copy

let handle = thread::spawn(move || {
    let mut vec = shared_clone.lock().unwrap(); // blocks until lock acquired
    vec.push("from thread".to_string());
    // MutexGuard dropped here — lock released automatically via Drop
});

handle.join().unwrap();
let data = shared.lock().unwrap();
println!("{:?}", *data); // ["from thread"]
```

**Mutex poisoning:** if a thread panics while holding a lock, the mutex becomes "poisoned". `.lock()` returns `Err` in that case. Use `.unwrap_or_else(|e| e.into_inner())` to recover.

### mpsc channels

```rust
use std::sync::mpsc;

let (tx, rx) = mpsc::channel::<i32>(); // tx = sender, rx = receiver

// Clone tx for multiple producers
let tx2 = tx.clone();

thread::spawn(move || { tx.send(1).unwrap(); });
thread::spawn(move || { tx2.send(2).unwrap(); });

drop(tx); drop(tx2); // dropping all senders closes the channel

// rx.iter() yields messages until channel is disconnected
for msg in rx {
    println!("Got: {msg}");
}
```

For synchronous (bounded) channels: `mpsc::sync_channel(capacity)`. The sender blocks if the buffer is full.

### Send and Sync

```rust
// Send: a type T is safe to move to another thread
//        — most types are Send
//        — Rc<T> is NOT Send (non-atomic ref count)

// Sync: &T is safe to share between threads
//        — T: Sync if &T: Send
//        — Cell<T> / RefCell<T> are NOT Sync (unsynchronised interior mutability)

// The compiler automatically derives these traits.
// You cannot manually implement them without unsafe code — a strong signal to rethink.
```

### Rust's ownership rules make data races impossible

A data race requires three conditions:
1. Two or more threads access the same memory location concurrently
2. At least one access is a write
3. There is no synchronisation

Rust's ownership system prevents all three simultaneously:
- Only one owner OR many immutable borrows OR one mutable borrow — never both
- Mutation across threads requires `Mutex` or `RwLock` (synchronisation)
- The `Send`/`Sync` bounds on `thread::spawn` are enforced at compile time

**If the compiler accepts your concurrent code, there are no data races.**

### Choosing between Arc<Mutex<T>> and channels

| Use | When |
|---|---|
| `Arc<Mutex<T>>` | Threads need shared access to a large data structure (cache, database connection pool) |
| `mpsc::channel` | Producer/consumer pipelines; one thread generates work, another processes it |
| `Arc<RwLock<T>>` | Many readers, occasional writers (`RwLock` allows concurrent reads) |
| `Atomic` types | Single integers/bools — lock-free, very fast (`AtomicUsize`, `AtomicBool`) |

## Common Mistakes

**1. Forgetting `move` on the closure**
```rust
let data = String::from("hello");
thread::spawn(|| { println!("{data}"); }); // ERROR: may outlive borrowed value
thread::spawn(move || { println!("{data}"); }); // OK — data is moved in
```

**2. Holding a MutexGuard across an await point (async code)**
In async Rust, don't hold `std::sync::MutexGuard` across `.await`. Use `tokio::sync::Mutex` instead.

**3. Deadlock — two threads each waiting for a lock the other holds**
```rust
// Thread 1: locks A, then tries to lock B
// Thread 2: locks B, then tries to lock A
// → deadlock. Always acquire locks in the same order.
```

**4. Cloning Arc when you should move it**
`Arc::clone(&arc)` is correct. `arc.clone()` works identically but is less explicit.

## Try It

1. Spawn 5 threads. Each thread appends its ID to a `Arc<Mutex<Vec<u32>>>`. After all threads finish, print the sorted vector.
2. Build a work queue: the main thread sends 20 tasks (numbers 0..20) through a channel. A worker thread receives them, squares each number, and sends results back through a second channel. Collect and print results.
3. Replace `Arc<Mutex<u32>>` in the shared counter example with `std::sync::atomic::AtomicU32`. Compare the code complexity.
4. Intentionally create a deadlock: two threads, two mutexes, each thread grabs one then tries to grab the other. Observe the program hang. Then fix it.

## Summary

Rust's ownership rules make data races impossible at compile time — if it compiles, it's thread-safe. `Arc<Mutex<T>>` is the go-to for shared mutable state across threads. `mpsc::channel` enables ownership-transferring message passing for producer/consumer patterns. The `Send` and `Sync` marker traits are the compile-time guarantees — enforced by the type checker, not by you.
