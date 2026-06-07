// file-and-system-access: demonstrates System.IO and system integration in C#
// Topics: File, Directory, Path, Process, Environment, FileSystemWatcher

using System.Diagnostics;

Console.WriteLine("=== File and System Access in C# ===\n");

DemoFileOperations();
DemoDirectoryOperations();
DemoPathHelpers();
DemoEnvironment();
DemoProcessStart();
DemoFileSystemWatcher();

// ── System.IO.File ────────────────────────────────────────────────────────────
static void DemoFileOperations()
{
    Console.WriteLine("--- System.IO.File ---");

    string filePath = Path.Combine(Path.GetTempPath(), "chatapp-demo.txt");

    // WriteAllText — creates or overwrites
    File.WriteAllText(filePath, "Hello, ChatApp!\nLine two.\n");
    Console.WriteLine($"Written: {filePath}");

    // ReadAllText — reads entire file as string
    string content = File.ReadAllText(filePath);
    Console.WriteLine($"Read back:\n{content}");

    // AppendAllText — adds to end without overwriting
    File.AppendAllText(filePath, "Appended line.\n");

    // ReadAllLines — returns string[]
    string[] lines = File.ReadAllLines(filePath);
    Console.WriteLine($"Line count after append: {lines.Length}");

    // Exists — check before operating
    if (File.Exists(filePath))
    {
        Console.WriteLine("File exists: true");
    }

    // Copy — third argument = overwrite if destination exists
    string copyPath = filePath.Replace(".txt", "-copy.txt");
    File.Copy(filePath, copyPath, overwrite: true);
    Console.WriteLine($"Copied to: {copyPath}");

    // Move — rename or relocate
    string movedPath = filePath.Replace(".txt", "-moved.txt");
    File.Move(copyPath, movedPath, overwrite: true);
    Console.WriteLine($"Moved to: {movedPath}");

    // FileInfo — object-oriented alternative with metadata
    var info = new FileInfo(filePath);
    Console.WriteLine($"Size: {info.Length} bytes, LastWrite: {info.LastWriteTime:g}");

    // Delete
    File.Delete(movedPath);
    Console.WriteLine($"Deleted: {movedPath}\n");
}

// ── System.IO.Directory ───────────────────────────────────────────────────────
static void DemoDirectoryOperations()
{
    Console.WriteLine("--- System.IO.Directory ---");

    string baseDir = Path.Combine(Path.GetTempPath(), "chatapp-demo-dir");

    // CreateDirectory — creates the full path, no error if it already exists
    Directory.CreateDirectory(baseDir);
    Directory.CreateDirectory(Path.Combine(baseDir, "servers"));
    Directory.CreateDirectory(Path.Combine(baseDir, "channels"));
    Console.WriteLine($"Created directory tree: {baseDir}");

    // Write some test files
    File.WriteAllText(Path.Combine(baseDir, "servers", "general.txt"), "data");
    File.WriteAllText(Path.Combine(baseDir, "servers", "gaming.txt"),  "data");
    File.WriteAllText(Path.Combine(baseDir, "channels", "lobby.txt"),  "data");

    // GetFiles — files in a directory
    string[] files = Directory.GetFiles(Path.Combine(baseDir, "servers"));
    Console.WriteLine($"Files in servers/: {string.Join(", ", files.Select(Path.GetFileName)!)}");

    // GetFiles with pattern
    string[] txtFiles = Directory.GetFiles(baseDir, "*.txt", SearchOption.AllDirectories);
    Console.WriteLine($"All .txt files (recursive): {txtFiles.Length}");

    // GetDirectories
    string[] subDirs = Directory.GetDirectories(baseDir);
    Console.WriteLine($"Sub-directories: {string.Join(", ", subDirs.Select(Path.GetFileName)!)}");

    // DirectoryInfo — object-oriented, with EnumerateFiles for lazy evaluation
    var dirInfo = new DirectoryInfo(baseDir);
    foreach (var file in dirInfo.EnumerateFiles("*", SearchOption.AllDirectories))
    {
        Console.WriteLine($"  {file.FullName} ({file.Length} bytes)");
    }

    // Exists
    Console.WriteLine($"Directory exists: {Directory.Exists(baseDir)}");

    // Delete — second argument = recursive (required if directory is non-empty)
    Directory.Delete(baseDir, recursive: true);
    Console.WriteLine($"Deleted directory tree\n");
}

// ── System.IO.Path ────────────────────────────────────────────────────────────
static void DemoPathHelpers()
{
    Console.WriteLine("--- System.IO.Path ---");

    // Combine — builds platform-correct paths (forward/backslash handled for you)
    string path = Path.Combine("users", "alice", "documents", "notes.txt");
    Console.WriteLine($"Combine:                   {path}");

    // GetExtension
    Console.WriteLine($"GetExtension:              {Path.GetExtension(path)}");

    // GetFileName — last segment including extension
    Console.WriteLine($"GetFileName:               {Path.GetFileName(path)}");

    // GetFileNameWithoutExtension
    Console.WriteLine($"GetFileNameWithoutExt:     {Path.GetFileNameWithoutExtension(path)}");

    // GetDirectoryName
    Console.WriteLine($"GetDirectoryName:          {Path.GetDirectoryName(path)}");

    // GetFullPath — resolves relative paths against current directory
    Console.WriteLine($"GetFullPath:               {Path.GetFullPath("relative/path.txt")}");

    // GetTempPath / GetTempFileName
    Console.WriteLine($"GetTempPath:               {Path.GetTempPath()}");

    // ChangeExtension
    Console.WriteLine($"ChangeExtension to .json:  {Path.ChangeExtension(path, ".json")}");

    // GetRandomFileName — useful for temp files without creating them
    Console.WriteLine($"GetRandomFileName:         {Path.GetRandomFileName()}");

    // HasExtension
    Console.WriteLine($"HasExtension:              {Path.HasExtension(path)}");

    Console.WriteLine();
}

// ── Environment ───────────────────────────────────────────────────────────────
static void DemoEnvironment()
{
    Console.WriteLine("--- Environment ---");

    // Special folders — cross-platform
    string docs    = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
    string desktop = Environment.GetFolderPath(Environment.SpecialFolder.Desktop);
    string appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
    string home    = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);

    Console.WriteLine($"Documents:    {docs}");
    Console.WriteLine($"Desktop:      {desktop}");
    Console.WriteLine($"AppData:      {appData}");
    Console.WriteLine($"Home:         {home}");

    // Environment variables
    string? path   = Environment.GetEnvironmentVariable("PATH");
    string? editor = Environment.GetEnvironmentVariable("EDITOR");
    Console.WriteLine($"EDITOR env:   {editor ?? "(not set)"}");

    // Set an environment variable (process-scoped by default)
    Environment.SetEnvironmentVariable("CHATAPP_ENV", "development");
    Console.WriteLine($"CHATAPP_ENV:  {Environment.GetEnvironmentVariable("CHATAPP_ENV")}");

    // System info
    Console.WriteLine($"OS Version:   {Environment.OSVersion}");
    Console.WriteLine($"CPU Count:    {Environment.ProcessorCount}");
    Console.WriteLine($"Machine Name: {Environment.MachineName}");
    Console.WriteLine($"Username:     {Environment.UserName}");
    Console.WriteLine($"Is 64-bit OS: {Environment.Is64BitOperatingSystem}");
    Console.WriteLine();
}

// ── System.Diagnostics.Process ───────────────────────────────────────────────
static void DemoProcessStart()
{
    Console.WriteLine("--- Process.Start ---");

    // Open a URL in the default browser
    // UseShellExecute = true tells the OS to handle it (open with default app)
    var psi = new ProcessStartInfo
    {
        FileName        = "https://crates.io",
        UseShellExecute = true
    };

    Console.WriteLine("Opening https://crates.io in default browser...");
    try
    {
        Process.Start(psi);
        Console.WriteLine("Browser launched (or would be launched on a display system)");
    }
    catch (Exception ex)
    {
        // May fail in headless CI environments
        Console.WriteLine($"Could not open browser: {ex.Message}");
    }

    // Open a file with its default application
    // Process.Start(new ProcessStartInfo { FileName = "notes.txt", UseShellExecute = true });

    // Run a shell command and capture output
    var cmd = new ProcessStartInfo
    {
        FileName               = OperatingSystem.IsWindows() ? "cmd" : "sh",
        Arguments              = OperatingSystem.IsWindows() ? "/c echo hello from shell" : "-c \"echo hello from shell\"",
        RedirectStandardOutput = true,
        UseShellExecute        = false,
        CreateNoWindow         = true
    };

    using var process = Process.Start(cmd)!;
    string output = process.StandardOutput.ReadToEnd();
    process.WaitForExit();
    Console.WriteLine($"Shell output: {output.Trim()}");
    Console.WriteLine();
}

// ── FileSystemWatcher — watch for file changes ────────────────────────────────
static void DemoFileSystemWatcher()
{
    Console.WriteLine("--- FileSystemWatcher ---");

    string watchDir = Path.Combine(Path.GetTempPath(), "chatapp-watch-demo");
    Directory.CreateDirectory(watchDir);

    using var watcher = new FileSystemWatcher(watchDir)
    {
        // What to watch for
        NotifyFilter = NotifyFilters.FileName
                     | NotifyFilters.LastWrite
                     | NotifyFilters.Size,

        Filter              = "*.txt",     // only .txt files
        IncludeSubdirectories = false,
        EnableRaisingEvents = true         // start watching
    };

    // Wire up event handlers
    watcher.Created += (_, e) => Console.WriteLine($"  [watcher] Created: {e.Name}");
    watcher.Changed += (_, e) => Console.WriteLine($"  [watcher] Changed: {e.Name}");
    watcher.Deleted += (_, e) => Console.WriteLine($"  [watcher] Deleted: {e.Name}");
    watcher.Renamed += (_, e) => Console.WriteLine($"  [watcher] Renamed: {e.OldName} → {e.Name}");

    // Trigger some events
    string testFile = Path.Combine(watchDir, "test.txt");
    Console.WriteLine("Creating, modifying, and deleting a file — watch the events:");

    File.WriteAllText(testFile, "initial content");
    Thread.Sleep(100); // give watcher time to raise event
    File.AppendAllText(testFile, " — appended");
    Thread.Sleep(100);
    File.Move(testFile, Path.Combine(watchDir, "renamed.txt"));
    Thread.Sleep(100);
    File.Delete(Path.Combine(watchDir, "renamed.txt"));
    Thread.Sleep(200); // allow final events to fire

    watcher.EnableRaisingEvents = false;
    Directory.Delete(watchDir);
    Console.WriteLine("Watcher stopped.\n");
}

// Exercise: Build a simple log-tail utility. Use FileSystemWatcher to detect
// when a log file changes. On each change, read the new lines appended since
// the last read (track file position with a long variable) and print them.
// Test it by having another thread write to the file every 500ms.
