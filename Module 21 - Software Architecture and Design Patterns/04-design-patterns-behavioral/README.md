# Behavioral Design Patterns

## What You'll Learn
- Observer for event-driven communication between objects
- Strategy for swapping algorithms at runtime
- Command for encapsulating operations with undo/redo support
- Chain of Responsibility for processing pipelines

---

## Explanation

Behavioral patterns define **how objects collaborate and distribute responsibilities**. While structural patterns focus on how classes are composed, behavioral patterns focus on communication — who talks to whom, and how.

The common thread: behavioral patterns **reduce coupling between the objects that do work** and **the objects that trigger that work**.

---

## Key Concepts

### Observer

**Intent:** Define a one-to-many dependency so that when one object changes state, all its dependents are notified automatically.

**The participants:**
- **Subject (EventEmitter):** maintains a list of observers, notifies them on state changes
- **Observer:** the interface or callable that gets notified
- **Concrete Observer:** the actual listener that handles the notification

```
EventEmitter
    │
    ├── emit("MESSAGE_CREATE", data)
    │        │
    │        ├── calls MessageLogger.on_event()
    │        ├── calls SearchIndexer.on_event()
    │        └── calls NotificationService.on_event()
    │
    └── (each listener is independent — they don't know about each other)
```

**Why it reduces coupling:** the EventEmitter does not know what its listeners do. New listeners can be added without modifying the emitter. Listeners can be removed at runtime. This is how Discord's gateway works — the gateway emits `MESSAGE_CREATE`, and any number of services subscribe: the notification service, the search indexer, the message logger, the push notification service. Each runs independently.

**Observer vs Callback:** a single callback is a degenerate case of Observer — one listener. Observer is the pattern when multiple independent objects all need to react to the same event.

**Memory management warning (C++):** if an observer is destroyed while still subscribed, calling it will crash. Always unsubscribe in the observer's destructor.

**Python's event ecosystem:** Python libraries that implement Observer:
- `pyee` — Node.js-style EventEmitter for Python
- `asyncio` events and callbacks
- Django's signal system (`post_save`, `pre_delete`)
- PyQt/PySide signals and slots

---

### Strategy

**Intent:** Define a family of algorithms, encapsulate each one, and make them interchangeable. Strategy lets the algorithm vary independently from the clients that use it.

**The pattern solves the "if/elif algorithm smell":**
```python
# Bad — context must know about every algorithm
def sort_data(data, algorithm):
    if algorithm == "bubble":
        # 20 lines of bubble sort
    elif algorithm == "quick":
        # 20 lines of quicksort
    elif algorithm == "merge":
        # 20 lines of mergesort
    # Adding a new sort means editing this function

# Good — context delegates to a strategy object
def sort_data(data, strategy: SortStrategy):
    return strategy.sort(data)
    # New sort algorithm? Add a class, no changes here.
```

**When to use Strategy:**
- Multiple variants of the same algorithm (sort, compress, authenticate, route)
- Swapping algorithms at runtime based on input, config, or context
- Replacing a large switch/if-elif chain
- Payment methods (`StripePayment`, `PayPalPayment`, `CryptoPayment`)
- Authentication (`JWTAuth`, `SessionAuth`, `OAuth`)

**Strategy vs Factory:** Factory is about *creating* objects; Strategy is about *using* interchangeable algorithms. They are often combined — a factory creates the right strategy based on config.

---

### Command

**Intent:** Encapsulate a request as an object, allowing you to queue requests, log them, and support undoable operations.

**The key insight:** by packaging an operation as an object, you can:
1. Store it (in a history queue)
2. Pass it around (to a scheduler, a queue, a remote machine)
3. Reverse it (undo — if you implement `undo()`)

```
TextEditor (Invoker)
    │
    ├── execute(InsertCommand) → runs execute(), saves to history
    │
    ├── execute(DeleteCommand) → runs execute(), saves to history
    │
    └── undo() → pops history, runs undo() on last command

InsertCommand
    ├── execute(): inserts text at position
    └── undo(): removes text at position
```

**Undo/redo stack:**
```python
history   = deque()  # undo stack
redo_stack = deque() # redo stack

def execute(cmd):
    cmd.execute()
    history.append(cmd)
    redo_stack.clear()   # executing a new command clears redo

def undo():
    cmd = history.pop()
    cmd.undo()
    redo_stack.append(cmd)

def redo():
    cmd = redo_stack.pop()
    cmd.execute()
    history.append(cmd)
```

**Real-world uses:** every text editor (Ctrl+Z), Photoshop history, database transaction logs, job queues (`Celery` tasks are commands), Git commits (a commit is a recorded command).

---

### Chain of Responsibility

**Intent:** Avoid coupling the sender of a request to its receiver. Chain the receiving objects, passing the request until one handles it (or the chain ends).

```
Request → AuthHandler → RateLimitHandler → ContentFilter → AcceptHandler
               │               │                  │               │
         "user banned"   "msg too long"    "spam detected"   "accepted"
          (returns here)  (returns here)   (returns here)   (returns here)
```

**Real-world uses:**
- HTTP middleware pipelines (Django middleware, FastAPI middleware)
- Event bubbling in browsers
- Unix signal handling
- Logging handlers (Python's `logging` module uses this)
- Discord's message processing pipeline (auth → rate limit → content check → deliver)

---

## Try It

1. Run `main.py`. Observe how emitting `"MESSAGE_CREATE"` calls three independent handlers. Add a fourth handler that counts messages.
2. The `choose_sort_strategy()` function selects an algorithm based on input size. Run it with arrays of size 5, 500, and 5000. Profile the results with `time.perf_counter()`.
3. Build a mini text editor: use the REPL to accept commands like `insert hello 0`, `delete 0 3`, `undo`. Print the buffer after each command.
4. Compile `main.cpp` and add a `MergeSort` strategy. Verify all strategies produce the same result.

---

## Summary

| Pattern | When to use it |
|---------|----------------|
| **Observer** | One event, many independent reactions; event-driven systems |
| **Strategy** | Same operation, different algorithms; swap at runtime |
| **Command** | Record operations as objects; enable undo, queuing, logging |
| **Chain of Responsibility** | Process a request through a pipeline of handlers |

Behavioral patterns are especially relevant in event-driven and asynchronous systems — which is most modern software. Discord's architecture is essentially Observer (gateway events) + Chain of Responsibility (message processing) + Command (audit log).
