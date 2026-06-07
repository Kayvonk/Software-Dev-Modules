# File and System Access in C#

## What You'll Learn
- Reading and writing files with `System.IO.File`
- Working with directories via `System.IO.Directory`
- Building paths safely with `System.IO.Path`
- Launching processes and opening URLs with `System.Diagnostics.Process`
- Accessing special folders and environment variables via `Environment`
- Watching for live file changes with `FileSystemWatcher`

## Explanation

Desktop applications interact with the file system constantly — reading configuration files, persisting user data, logging, watching for external changes. The `System.IO` namespace provides a complete, cross-platform API for all of this.

.NET's file API works identically on Windows, macOS, and Linux (with `Path.Combine` handling the separator differences). This matters for MAUI apps targeting multiple platforms and for backend services running on Linux servers.

## Key Concepts

### System.IO.File — reading and writing files

```csharp
// Write (creates or overwrites)
File.WriteAllText("notes.txt", "Hello, world!");
File.WriteAllLines("notes.txt", new[] { "line1", "line2", "line3" });
await File.WriteAllTextAsync("notes.txt", content); // async version

// Append (adds to end)
File.AppendAllText("notes.txt", "\nNew line");

// Read
string content  = File.ReadAllText("notes.txt");
string[] lines  = File.ReadAllLines("notes.txt");
byte[] bytes    = File.ReadAllBytes("image.png");
string text     = await File.ReadAllTextAsync("notes.txt"); // async

// Check existence
if (File.Exists("config.json")) { ... }

// Copy, Move, Delete
File.Copy("src.txt", "dst.txt", overwrite: true);
File.Move("old.txt", "new.txt", overwrite: true);
File.Delete("temp.txt");

// FileInfo — object-oriented with metadata
var info = new FileInfo("notes.txt");
Console.WriteLine($"{info.Name}: {info.Length} bytes, modified {info.LastWriteTime}");

// Stream-based — for large files (don't load all into memory)
using var reader = new StreamReader("large.log");
string? line;
while ((line = reader.ReadLine()) != null) { ... }

using var writer = new StreamWriter("output.txt", append: true);
writer.WriteLine("Logged at: " + DateTime.Now);
```

### System.IO.Directory — working with directories

```csharp
// Create (creates full path; no error if exists)
Directory.CreateDirectory(@"C:\Users\alice\AppData\Local\ChatApp\logs");

// List contents
string[] files   = Directory.GetFiles("logs");
string[] txts    = Directory.GetFiles("logs", "*.txt", SearchOption.AllDirectories);
string[] subDirs = Directory.GetDirectories("logs");

// Lazy enumeration (better for large directories)
foreach (var file in Directory.EnumerateFiles(".", "*.json", SearchOption.AllDirectories))
{
    Console.WriteLine(file);
}

// Exists and Delete
if (Directory.Exists("temp")) Directory.Delete("temp", recursive: true);

// DirectoryInfo — with metadata
var dirInfo = new DirectoryInfo("logs");
Console.WriteLine($"Created: {dirInfo.CreationTime}");
```

### System.IO.Path — building paths safely

```csharp
// Combine — handles slashes for current OS
string path = Path.Combine("users", "alice", "config.json");
// Windows: users\alice\config.json
// Linux:   users/alice/config.json

Path.GetExtension("notes.txt")               // ".txt"
Path.GetFileName("users/alice/notes.txt")    // "notes.txt"
Path.GetFileNameWithoutExtension("notes.txt")// "notes"
Path.GetDirectoryName("users/alice/notes.txt")// "users/alice"
Path.GetFullPath("relative/path.txt")        // absolute path
Path.ChangeExtension("notes.txt", ".md")     // "notes.md"
Path.GetTempPath()                           // system temp dir
Path.GetRandomFileName()                     // random temp filename (not created)
```

### Environment — special folders and variables

```csharp
// Cross-platform special folders
string docs    = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
string appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
string desktop = Environment.GetFolderPath(Environment.SpecialFolder.Desktop);
string home    = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);

// For app config/data — prefer these over hardcoded paths
string configPath = Path.Combine(appData, "ChatApp", "config.json");

// Environment variables
string? apiKey = Environment.GetEnvironmentVariable("CHATAPP_API_KEY");
Environment.SetEnvironmentVariable("CHATAPP_ENV", "production"); // process-scoped

// System info
Console.WriteLine(Environment.OSVersion);
Console.WriteLine(Environment.MachineName);
Console.WriteLine(Environment.UserName);
Console.WriteLine(Environment.ProcessorCount);
```

### System.Diagnostics.Process — launching external programs

```csharp
// Open URL in default browser (cross-platform)
Process.Start(new ProcessStartInfo
{
    FileName        = "https://docs.microsoft.com",
    UseShellExecute = true  // must be true to let the OS handle it
});

// Open a file with its default application
Process.Start(new ProcessStartInfo
{
    FileName        = @"C:\Users\alice\notes.txt",
    UseShellExecute = true
});

// Run a command and capture output
var psi = new ProcessStartInfo
{
    FileName               = "git",
    Arguments              = "log --oneline -5",
    RedirectStandardOutput = true,
    UseShellExecute        = false,
    WorkingDirectory       = projectPath
};
using var proc = Process.Start(psi)!;
string output = proc.StandardOutput.ReadToEnd();
proc.WaitForExit();
Console.WriteLine(output);
```

### FileSystemWatcher — live file change detection

```csharp
using var watcher = new FileSystemWatcher(@"C:\logs")
{
    NotifyFilter          = NotifyFilters.LastWrite | NotifyFilters.FileName,
    Filter                = "*.log",
    IncludeSubdirectories = false,
    EnableRaisingEvents   = true
};

watcher.Changed += (_, e) => Console.WriteLine($"Changed: {e.FullPath}");
watcher.Created += (_, e) => Console.WriteLine($"Created: {e.FullPath}");
watcher.Deleted += (_, e) => Console.WriteLine($"Deleted: {e.FullPath}");
watcher.Renamed += (_, e) => Console.WriteLine($"Renamed: {e.OldFullPath} → {e.FullPath}");

// Keep the program alive while watching
Console.ReadKey();
```

Use cases: auto-reload config files, hot-reload templates, live log tailing, detecting external changes to user files.

## Common Mistakes

**1. Hardcoding path separators**
```csharp
// Wrong on Linux/macOS
string path = "data\\users\\alice.json";

// Correct
string path = Path.Combine("data", "users", "alice.json");
```

**2. Not checking if a file exists before reading**
`File.ReadAllText` throws `FileNotFoundException`. Always check first or use try/catch.

**3. Missing `using` on streams**
`StreamReader`, `StreamWriter`, `FileStream` implement `IDisposable`. Always `using`.

**4. FileSystemWatcher events firing multiple times**
Many editors write files in multiple steps (save → rename → delete old). Debounce events with a short timer.

**5. Storing app data in the application directory**
On Windows, `Program Files` is read-only. Store user data in `ApplicationData` or `LocalApplicationData`.

## Try It

1. Write a function `SaveUserProfile(User user, string folderPath)` that serialises a `User` record to JSON (`System.Text.Json`) and saves it to `{folderPath}/{user.Username}.json`. Add a matching `LoadUserProfile` function.
2. List all `.json` files in `Environment.SpecialFolder.ApplicationData` recursively and print their paths and sizes.
3. Use `FileSystemWatcher` to monitor a folder. When any `.txt` file changes, read its new content and print the word count.
4. Write a helper that opens the user's Documents folder in the file explorer: `Process.Start(new ProcessStartInfo { FileName = docs, UseShellExecute = true })`.

## Summary

`System.IO.File` handles reading, writing, copying, and deleting files. `System.IO.Directory` manages directories. `System.IO.Path` builds platform-correct paths without hardcoded separators. `Environment` provides special folder paths and environment variables. `Process.Start` with `UseShellExecute = true` opens files and URLs in their default applications. `FileSystemWatcher` enables reactive, event-driven responses to live file changes — essential for hot-reload, config watching, and log tailing.
