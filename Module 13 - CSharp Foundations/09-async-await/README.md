# Async / Await

## What You'll Learn
- How C#'s `async`/`await` model works under the hood
- When to use `async Task` vs `async void`
- `Task.Run` for CPU-bound work
- `Task.WhenAll` and `Task.WhenAny` for concurrent operations
- `CancellationToken` for cooperative cancellation
- Using `HttpClient` asynchronously to download multiple URLs
- `ConfigureAwait(false)` and when to use it
- The deadlock trap: synchronous over async

---

## Explanation

C# introduced `async`/`await` in C# 5 (2012) and it has been the standard model for asynchronous programming ever since. It solves the fundamental problem of I/O-bound operations: without async, a thread sits idle waiting for a network response or disk read. With async/await, the thread is freed during the wait and can service other requests.

**Key insight:** `await` does NOT block a thread. It suspends the current method and returns control to the caller. When the awaited operation completes, the method resumes — usually on the same context it left.

---

## Key Concepts

### async Task — The Basic Pattern
```csharp
// Any method that uses await must be marked async.
// Return Task (not void) so callers can await it and handle exceptions.
async Task<string> GetUserAsync(int userId)
{
    // await suspends this method — no thread is blocked during the delay
    await Task.Delay(100);  // simulates network latency

    // This line resumes after the delay
    return $"User {userId}";
}

// Await it
string user = await GetUserAsync(42);
```

### async void — Almost Always Wrong
```csharp
// BAD — exceptions are unhandlable, cannot be awaited
async void LoadData()
{
    await Task.Delay(100);
    throw new Exception("This kills the process.");
}

// GOOD — always return Task
async Task LoadDataAsync()
{
    await Task.Delay(100);
    throw new Exception("Caller can catch this.");
}

// The ONLY valid use of async void is event handlers:
private async void Button_Click(object sender, EventArgs e)
{
    // Event signature requires void — unavoidable
    // But wrap the body in try/catch and await Task-returning methods
    try
    {
        await LoadDataAsync();
    }
    catch (Exception ex)
    {
        MessageBox.Show(ex.Message);
    }
}
```

### Task.Run — CPU-Bound Work
```csharp
// Use Task.Run to run synchronous, CPU-heavy work on a thread pool thread.
// This keeps the calling thread (e.g. UI thread) responsive.
long result = await Task.Run(() =>
{
    // This runs on a background thread
    return Enumerable.Range(1, 100_000_000).Sum(n => (long)n);
});

// When NOT to use Task.Run:
// - I/O-bound work — use the truly async method (File.ReadAllTextAsync, etc.)
// - ASP.NET Core — Task.Run wastes thread pool resources on the server
```

### Task.WhenAll
```csharp
// Start all tasks, then await all of them together.
// Total time ≈ the longest single task, not the sum of all tasks.
async Task<string> FetchAsync(string url) { ... }

string[] urls = { "https://a.com", "https://b.com", "https://c.com" };

Task<string>[] tasks = urls.Select(FetchAsync).ToArray();
string[] results = await Task.WhenAll(tasks);

// If any task fails, Task.WhenAll still waits for all,
// then throws an AggregateException with all failures.
```

### Task.WhenAny
```csharp
// Returns a Task<Task> that completes when the first inner task finishes.
Task<string> primary = FetchAsync("https://primary.com");
Task<string> backup  = FetchAsync("https://backup.com");

Task<string> first = await Task.WhenAny(primary, backup);
string result = await first;  // await the winner to get its value or rethrow its exception

// Timeout pattern
async Task<T> WithTimeoutAsync<T>(Task<T> task, TimeSpan timeout)
{
    if (await Task.WhenAny(task, Task.Delay(timeout)) == task)
        return await task;  // completed in time
    throw new TimeoutException();
}
```

### CancellationToken
```csharp
// CancellationTokenSource creates and controls the token.
// Pass the token to async methods; they check it and throw OperationCanceledException.
using var cts = new CancellationTokenSource();
cts.CancelAfter(TimeSpan.FromSeconds(5)); // auto-cancel after 5s

try
{
    string data = await FetchDataAsync(url, cts.Token);
}
catch (OperationCanceledException)
{
    Console.WriteLine("Request was cancelled.");
}

// Inside an async method:
async Task<string> FetchDataAsync(string url, CancellationToken ct = default)
{
    // Pass ct to every awaitable that accepts it
    HttpResponseMessage response = await _client.GetAsync(url, ct);

    // Manual check for CPU work:
    ct.ThrowIfCancellationRequested();

    return await response.Content.ReadAsStringAsync(ct);
}
```

### HttpClient — Multiple Concurrent Downloads
```csharp
// HttpClient is thread-safe and should be reused (singleton or IHttpClientFactory).
// Never create a new HttpClient per request — it exhausts socket connections.
using var client = new HttpClient();

string[] urls =
{
    "https://api.example.com/users",
    "https://api.example.com/orders",
    "https://api.example.com/products",
};

// All requests start concurrently
Task<string>[] tasks = urls
    .Select(url => client.GetStringAsync(url))
    .ToArray();

string[] responses = await Task.WhenAll(tasks);
```

### ConfigureAwait
```csharp
// By default, await resumes on the captured SynchronizationContext.
// In WPF/WinForms, this is the UI thread.
// In library code, this causes unnecessary context switches (and potential deadlocks).

// Library code — always use ConfigureAwait(false):
public async Task<Data> GetDataAsync()
{
    var response = await _client.GetAsync(url).ConfigureAwait(false);
    var json     = await response.Content.ReadAsStringAsync().ConfigureAwait(false);
    return JsonSerializer.Deserialize<Data>(json)!;
}

// Application code (WPF event handler) — omit ConfigureAwait:
private async void Button_Click(object sender, EventArgs e)
{
    // After await, we need to be back on the UI thread to update controls:
    var data = await GetDataAsync();
    myLabel.Text = data.Name;  // this must run on the UI thread
}
```

### Deadlock: Synchronous Over Async
```csharp
// This deadlock happens in WPF/ASP.NET (with SynchronizationContext):
// The UI thread calls .Result, which blocks the UI thread.
// The async method tries to resume on the UI thread — but it's blocked.
// Neither can proceed.

// BAD — DO NOT DO THIS:
string data = GetDataAsync().Result;         // deadlocks in WPF
string data2 = GetDataAsync().GetAwaiter().GetResult(); // also deadlocks

// FIX: await all the way up
string data3 = await GetDataAsync();         // correct

// If you MUST call async from sync (rare), use Task.Run:
string data4 = Task.Run(() => GetDataAsync()).GetAwaiter().GetResult(); // safe but ugly
```

---

## Common Mistakes

- **`async void` for non-event-handler methods.** Exceptions from `async void` are unhandlable and crash the process. Always use `async Task`.
- **Blocking with `.Result` or `.Wait()`.** This causes deadlocks in UI frameworks and wastes threads in ASP.NET. Always `await`.
- **Creating a new `HttpClient` per request.** Exhausts sockets. Use a singleton or `IHttpClientFactory`.
- **Using `Task.Run` in ASP.NET Core.** It moves work to a thread pool thread, but ASP.NET is already thread-pool-based — you're not freeing anything, just adding overhead.
- **Forgetting to pass `CancellationToken` down the chain.** A token that is never checked cannot cancel anything.
- **Not awaiting `Task.WhenAll` — just awaiting tasks individually.** If you `await task1; await task2;`, they run sequentially. Use `await Task.WhenAll(task1, task2)` for concurrency.
- **Catching `Exception` instead of `OperationCanceledException` separately.** Catch cancellation explicitly and handle it differently from failures.

---

## Try It

1. Write `async Task<string> ReadFileAsync(string path, CancellationToken ct)` using `File.ReadAllTextAsync`. Handle `FileNotFoundException` and `OperationCanceledException`.
2. Write a method that fetches 5 simulated URLs with `Task.WhenAll`. Time it. Confirm the total time is close to the single longest delay.
3. Implement `WithTimeoutAsync<T>(Task<T> task, TimeSpan timeout)` using `Task.WhenAny`.
4. Write a retry loop: if a task fails, wait 500ms and try again, up to 3 times. Make it generic.
5. Challenge: implement a rate-limited batch processor — given 100 tasks, process them in batches of 10 concurrently using `Task.WhenAll` per batch.

---

## Summary

`async`/`await` makes asynchronous code look synchronous. `async Task` (never `async void`) is the correct return type for all async methods except event handlers. `Task.WhenAll` runs tasks concurrently and awaits all of them. `Task.WhenAny` returns as soon as the first task completes — useful for timeouts and racing. `CancellationToken` is the standard cooperative cancellation mechanism — always pass it down the call chain. Use `ConfigureAwait(false)` in library code to avoid resuming on the caller's context. Never block on async code with `.Result` or `.Wait()` — it will deadlock in UI and ASP.NET applications.
