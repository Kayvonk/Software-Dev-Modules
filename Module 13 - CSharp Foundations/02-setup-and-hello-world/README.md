# Setup and Hello World

## What You'll Learn
- How to install the .NET 8 SDK
- How to create, build, and run a C# console application
- Modern top-level statements syntax
- String interpolation, verbatim strings, and raw string literals
- Reading input with `Console.ReadLine`
- What a `.csproj` file does and how solution files work

---

## Explanation

### Installing the .NET SDK

Download the .NET 8 SDK from the official site:
```
https://dotnet.microsoft.com/download/dotnet/8.0
```

After installation, verify it worked:
```bash
dotnet --version
# Expected output: 8.0.x
```

To see all installed SDKs and runtimes:
```bash
dotnet --info
```

The SDK includes:
- The **compiler** (`csc` / Roslyn)
- The **runtime** (CoreCLR)
- The **CLI** (`dotnet` command)
- Project templates

### Creating a Project

```bash
# Create a new console app in the current directory
dotnet new console

# Create a new console app in a named subdirectory
dotnet new console -n HelloWorld

# See all available project templates
dotnet new list
```

`dotnet new console` generates two files:
- `Program.cs` — your entry-point source file
- `HelloWorld.csproj` — the project configuration file

### Running and Building

```bash
# Compile and run in one step (development workflow)
dotnet run

# Just compile (produces output in bin/Debug/net8.0/)
dotnet build

# Compile in Release mode (optimized, no debug symbols)
dotnet build -c Release

# Run with specific arguments passed to your program
dotnet run -- arg1 arg2
```

### The .csproj File

The `.csproj` file is an XML configuration file that tells the .NET SDK how to build your project:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
```

Key properties:
| Property | Purpose |
|----------|---------|
| `OutputType` | `Exe` for executables, `Library` for class libraries |
| `TargetFramework` | Which .NET version to target (`net8.0`, `net8.0-windows`, etc.) |
| `ImplicitUsings` | Auto-includes common namespaces (`System`, `System.Linq`, etc.) |
| `Nullable` | Enables nullable reference type analysis |

### Solution Files

A **solution file** (`.sln`) groups multiple projects. This is standard for anything beyond a single project.

```bash
# Create a blank solution
dotnet new sln -n MyApp

# Create two projects
dotnet new console -n MyApp.CLI
dotnet new classlib -n MyApp.Core

# Add projects to the solution
dotnet sln add MyApp.CLI/MyApp.CLI.csproj
dotnet sln add MyApp.Core/MyApp.Core.csproj

# Build the entire solution
dotnet build MyApp.sln
```

---

## Key Concepts

### Top-Level Statements
```csharp
// Before .NET 6 — required boilerplate:
using System;
namespace HelloWorld
{
    class Program
    {
        static void Main(string[] args)
        {
            Console.WriteLine("Hello, World!");
        }
    }
}

// .NET 6+ — the file IS the entry point:
Console.WriteLine("Hello, World!");
// args is still available implicitly as string[]
```

### String Interpolation
```csharp
string name = "Alice";
int age = 25;

// Prefix string with $ to embed expressions
Console.WriteLine($"Name: {name}, Age: {age}");

// Format specifiers inside {}
double pi = Math.PI;
Console.WriteLine($"Pi to 4 places: {pi:F4}");   // 3.1416
Console.WriteLine($"As currency: {9.99m:C}");      // $9.99
Console.WriteLine($"With commas: {1234567:N0}");   // 1,234,567
```

### Verbatim and Raw Strings
```csharp
// Verbatim string — backslashes are literal
string path = @"C:\Users\Alice\Documents\file.txt";

// Raw string literal (C# 11) — no escaping needed at all
string sql = """
    SELECT *
    FROM users
    WHERE name = 'Alice'
    """;
```

### Reading Console Input
```csharp
Console.Write("Enter your name: ");
string? input = Console.ReadLine();  // returns null if stream ends
string name = input ?? "Anonymous"; // fallback with ?? operator

// Converting input to numbers
Console.Write("Enter your age: ");
string? ageInput = Console.ReadLine();
if (int.TryParse(ageInput, out int age))
{
    Console.WriteLine($"You are {age} years old.");
}
else
{
    Console.WriteLine("That is not a valid number.");
}
```

---

## Common Mistakes

- **Forgetting the `$` prefix on interpolated strings.** `"Hello, {name}"` prints literally `Hello, {name}`, not the variable's value.
- **Using `Console.ReadLine()` without handling null.** The return type is `string?`. Always use `??` or a null check.
- **Using `int.Parse` instead of `int.TryParse`.** `Parse` throws an exception on invalid input. `TryParse` returns `false` — much safer for user input.
- **Targeting the wrong framework.** Make sure `<TargetFramework>net8.0</TargetFramework>` is in your `.csproj`, not `net6.0` or `netcoreapp3.1`.
- **Running `dotnet run` from the wrong directory.** You must be in the directory that contains the `.csproj` file (or pass `-p path/to/project.csproj`).

---

## Try It

1. Install the .NET 8 SDK and confirm with `dotnet --version`.
2. Run `dotnet new console -n MyFirst` and open `Program.cs`.
3. Replace the contents with a program that asks for the user's name and age, then prints a greeting.
4. Add a verbatim string containing a file path and print it.
5. Use `dotnet build -c Release` and find the compiled executable in `bin/Release/net8.0/`.
6. Create a solution file and add your project to it using `dotnet sln add`.

---

## Summary

The `dotnet` CLI is your primary tool — `dotnet new` creates projects, `dotnet run` compiles and executes, and `dotnet build` produces binaries. The `.csproj` file controls how your project is built. Modern C# uses top-level statements — no boilerplate `Main` method required. String interpolation (`$"..."`) and verbatim strings (`@"..."`) are two of C#'s most practical everyday features.
