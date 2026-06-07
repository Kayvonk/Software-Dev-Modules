// =============================================================================
// Module 13 - Lesson 09: Async / Await
// Covers async Task, await, Task.Run, Task.WhenAll, Task.WhenAny,
// CancellationToken, async HttpClient, ConfigureAwait
// =============================================================================

using System.Diagnostics;

// Note: top-level statements support async automatically in .NET 6+
// The implicit Main method is declared as async Task Main().

// =============================================================================
// SECTION 1: Why async? — The problem with blocking
// =============================================================================

Console.WriteLine("=== Why Async? ===");

// SYNCHRONOUS (blocking) — the thread sits idle waiting for I/O:
// Thread: ──────[waiting for network]──────────[waiting for disk]──────
//
// ASYNCHRONOUS — the thread is freed during I/O, can do other work:
// Thread: ──[start request]──[work]──[work]──[result ready, resume]──
//
// async/await is syntactic sugar over the Task-based Asynchronous Pattern (TAP).
// It makes async code look and read like synchronous code.

Console.WriteLine("Starting two simulated I/O operations concurrently...");

var sw = Stopwatch.StartNew();

// Run both at the same time — total time ≈ max(delay1, delay2)
Task<string> task1 = SimulateNetworkCallAsync("API endpoint 1", delayMs: 1200);
Task<string> task2 = SimulateNetworkCallAsync("API endpoint 2", delayMs: 800);

string[] results = await Task.WhenAll(task1, task2);
sw.Stop();

Console.WriteLine($"Both complete in {sw.ElapsedMilliseconds}ms (not {1200 + 800}ms)");
Console.WriteLine($"  Result 1: {results[0]}");
Console.WriteLine($"  Result 2: {results[1]}");

// =============================================================================
// SECTION 2: async and await fundamentals
// =============================================================================

Console.WriteLine("\n=== async / await Basics ===");

// await suspends the current method and returns control to the caller.
// The current thread is NOT blocked — it can service other work.
// When the awaited Task completes, the method resumes after the await.

string data = await FetchDataAsync("https://example.com/data");
Console.WriteLine($"Fetched: {data}");

// Await in a try/catch — exceptions from async methods propagate normally
try
{
    await SimulateFailureAsync();
}
catch (InvalidOperationException ex)
{
    Console.WriteLine($"Caught async exception: {ex.Message}");
}

// =============================================================================
// SECTION 3: Task.Run — offloading CPU-bound work to a thread pool thread
// Use Task.Run for CPU-heavy work (not I/O) to keep the UI thread responsive.
// Do NOT use Task.Run inside ASP.NET Core — it wastes thread pool threads.
// =============================================================================

Console.WriteLine("\n=== Task.Run (CPU-bound work) ===");

sw.Restart();
// Run a CPU-bound calculation on a background thread
long fibResult = await Task.Run(() => ComputeFibonacci(40));
sw.Stop();

Console.WriteLine($"Fibonacci(40) = {fibResult} computed in {sw.ElapsedMilliseconds}ms");

// =============================================================================
// SECTION 4: Task.WhenAll — await multiple tasks concurrently
// =============================================================================

Console.WriteLine("\n=== Task.WhenAll ===");

sw.Restart();
string[] urls =
{
    "https://api.example.com/users",
    "https://api.example.com/orders",
    "https://api.example.com/products",
    "https://api.example.com/inventory",
};

// Start all tasks — they run concurrently
Task<string>[] downloadTasks = urls
    .Select(url => SimulateNetworkCallAsync(url, delayMs: 500))
    .ToArray();

string[] allResults = await Task.WhenAll(downloadTasks);
sw.Stop();

Console.WriteLine($"Downloaded {allResults.Length} endpoints in {sw.ElapsedMilliseconds}ms");
foreach (string r in allResults)
    Console.WriteLine($"  {r}");

// When one task fails, Task.WhenAll still awaits ALL tasks, then throws
// an AggregateException containing all failures.
try
{
    Task<int>[] mixed =
    {
        Task.FromResult(1),
        Task.FromException<int>(new Exception("Task 2 failed")),
        Task.FromResult(3),
    };
    int[] values = await Task.WhenAll(mixed);
}
catch (Exception ex)
{
    Console.WriteLine($"Task.WhenAll failure: {ex.Message}");
}

// =============================================================================
// SECTION 5: Task.WhenAny — await the FIRST task to complete
// Useful for: timeouts, racing multiple sources, circuit breakers
// =============================================================================

Console.WriteLine("\n=== Task.WhenAny ===");

sw.Restart();
Task<string> fastTask = SimulateNetworkCallAsync("Fast CDN",   delayMs: 200);
Task<string> slowTask = SimulateNetworkCallAsync("Slow origin", delayMs: 2000);

// Return as soon as the first one finishes
Task<string> winner = await Task.WhenAny(fastTask, slowTask);
sw.Stop();

Console.WriteLine($"First to finish ({sw.ElapsedMilliseconds}ms): {await winner}");

// Implementing a timeout with Task.WhenAny
async Task<string> WithTimeoutAsync(Task<string> task, int timeoutMs)
{
    var timeout = Task.Delay(timeoutMs);
    Task completed = await Task.WhenAny(task, timeout);
    if (completed == timeout)
        throw new TimeoutException($"Operation timed out after {timeoutMs}ms");
    return await task;
}

try
{
    string timedResult = await WithTimeoutAsync(
        SimulateNetworkCallAsync("Slow endpoint", delayMs: 3000),
        timeoutMs: 1000);
}
catch (TimeoutException ex)
{
    Console.WriteLine($"Timeout: {ex.Message}");
}

// =============================================================================
// SECTION 6: CancellationToken — cooperative cancellation
// CancellationToken is the standard way to cancel async operations.
// The cancellation is COOPERATIVE — the operation must check the token.
// =============================================================================

Console.WriteLine("\n=== CancellationToken ===");

using var cts = new CancellationTokenSource();

// Automatically cancel after 500ms
cts.CancelAfter(TimeSpan.FromMilliseconds(500));

try
{
    await LongRunningOperationAsync(cts.Token);
}
catch (OperationCanceledException)
{
    Console.WriteLine("Operation was cancelled (OperationCanceledException caught).");
}

// Manual cancellation
using var cts2 = new CancellationTokenSource();
Task longTask = LongRunningOperationAsync(cts2.Token);

// Cancel from another "thread" (simulated here with a short delay)
await Task.Delay(300);
cts2.Cancel();  // signal cancellation

try { await longTask; }
catch (OperationCanceledException) { Console.WriteLine("Manual cancellation succeeded."); }

// Passing CancellationToken through the call chain
async Task ProcessOrdersAsync(CancellationToken ct)
{
    // Always pass ct down to child operations
    await Task.Delay(100, ct);  // Task.Delay respects cancellation natively
    ct.ThrowIfCancellationRequested(); // manual check
    await SimulateNetworkCallAsync("order service", 200);
}

// =============================================================================
// SECTION 7: async HttpClient — downloading multiple URLs concurrently
// =============================================================================

Console.WriteLine("\n=== HttpClient (simulated) ===");

// In real code:
// using var httpClient = new HttpClient();
// httpClient.DefaultRequestHeaders.Add("Accept", "application/json");
//
// string[] urls = { "https://api.github.com/repos/dotnet/runtime",
//                   "https://api.github.com/repos/dotnet/aspnetcore" };
//
// Task<string>[] tasks = urls
//     .Select(url => httpClient.GetStringAsync(url))
//     .ToArray();
//
// string[] jsons = await Task.WhenAll(tasks);

// Simulated here to avoid network dependency in the demo:
await SimulateHttpClientDemoAsync();

// =============================================================================
// SECTION 8: ConfigureAwait
// =============================================================================

Console.WriteLine("\n=== ConfigureAwait ===");

// await captures the current SynchronizationContext and resumes on it.
// In WPF/WinForms this is the UI thread. In ASP.NET Core there is no context.
//
// ConfigureAwait(false) tells the awaiter NOT to resume on the original context.
// This avoids deadlocks in library code and is a small perf improvement.
//
// Rule of thumb:
//   - Library code: ALWAYS use ConfigureAwait(false)
//   - Application code (WPF event handlers, etc.): omit ConfigureAwait (defaults to true)
//   - ASP.NET Core: ConfigureAwait(false) is recommended but no deadlock risk

async Task<int> LibraryMethodAsync()
{
    await Task.Delay(10).ConfigureAwait(false);  // do NOT resume on UI thread
    return 42;
}

int libResult = await LibraryMethodAsync();
Console.WriteLine($"Library result: {libResult}");

// =============================================================================
// SECTION 9: async void — almost always wrong
// =============================================================================

Console.WriteLine("\n=== async void — avoid ===");

// async void CANNOT be awaited.
// Exceptions thrown inside async void crash the process with no way to catch them.
// Use async void ONLY for event handlers (required by the event signature).

// BAD:
// async void DoSomethingBad()
// {
//     await Task.Delay(100);
//     throw new Exception("This crashes the process!");
// }

// GOOD: always return Task
async Task DoSomethingGoodAsync()
{
    await Task.Delay(100);
    Console.WriteLine("Async Task completed safely.");
}

// Event handler is the one legitimate exception:
// private async void Button_Click(object sender, EventArgs e)
// {
//     await DoSomethingGoodAsync();  // await a Task-returning method inside the void handler
// }

await DoSomethingGoodAsync();

// =============================================================================
// HELPER METHODS
// =============================================================================

// Simulates an I/O-bound async operation (network call, file read, etc.)
static async Task<string> SimulateNetworkCallAsync(string name, int delayMs)
{
    await Task.Delay(delayMs);
    return $"Response from {name} (after {delayMs}ms)";
}

// Simulates fetching data — would use HttpClient.GetStringAsync in real code
static async Task<string> FetchDataAsync(string url)
{
    await Task.Delay(100); // simulated latency
    return $"[data from {url}]";
}

// Simulates an async operation that fails
static async Task SimulateFailureAsync()
{
    await Task.Delay(50);
    throw new InvalidOperationException("Simulated async failure");
}

// CPU-bound work — does NOT use async/await internally (no I/O)
static long ComputeFibonacci(int n)
{
    if (n <= 1) return n;
    long a = 0, b = 1;
    for (int i = 2; i <= n; i++)
    {
        long c = a + b;
        a = b;
        b = c;
    }
    return b;
}

// Long-running operation that supports cancellation
static async Task LongRunningOperationAsync(CancellationToken ct)
{
    Console.WriteLine("  Long operation started...");
    for (int i = 0; i < 10; i++)
    {
        ct.ThrowIfCancellationRequested(); // check before each unit of work
        await Task.Delay(200, ct);         // Task.Delay also respects the token
        Console.WriteLine($"  Step {i + 1} complete");
    }
    Console.WriteLine("  Long operation finished.");
}

// Simulated HttpClient demo
static async Task SimulateHttpClientDemoAsync()
{
    var endpoints = new[]
    {
        "/api/users",
        "/api/products",
        "/api/orders"
    };

    Console.WriteLine("Fetching multiple API endpoints concurrently...");
    var sw = Stopwatch.StartNew();

    // In production, reuse a single HttpClient (registered as a singleton or via IHttpClientFactory)
    Task<string>[] tasks = endpoints
        .Select(ep => SimulateNetworkCallAsync(ep, delayMs: 400))
        .ToArray();

    string[] responses = await Task.WhenAll(tasks);
    sw.Stop();

    Console.WriteLine($"All {responses.Length} endpoints fetched in {sw.ElapsedMilliseconds}ms");
}

// =============================================================================
// Exercise:
// 1. Write an async method ReadFileAsync(string path) that reads a text file
//    and returns its content. Use File.ReadAllTextAsync(). Handle FileNotFoundException.
// 2. Use Task.WhenAll to download 5 simulated URLs concurrently, measure
//    total time, and verify it is close to the longest single delay.
// 3. Add a CancellationToken parameter to ReadFileAsync and pass it to
//    File.ReadAllTextAsync. Test cancellation by cancelling after 100ms.
// 4. Refactor a synchronous method that makes 3 sequential database calls
//    into an async method using Task.WhenAll for concurrency.
// 5. Challenge: implement a retry helper:
//    async Task<T> RetryAsync<T>(Func<Task<T>> operation, int maxRetries, int delayMs)
//    that retries a failing async operation up to maxRetries times.
// =============================================================================
