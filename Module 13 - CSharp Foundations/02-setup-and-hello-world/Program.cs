// =============================================================================
// Module 13 - Lesson 02: Setup and Hello World
// Demonstrates modern C# top-level statements (.NET 6+)
// No need for: namespace, class Program, or static void Main()
// =============================================================================

// --- Basic Output ---
Console.WriteLine("Hello, World!");

// --- Variables and Types ---
// C# is statically typed — every variable has a compile-time type.
string name = "Alice";   // string is an alias for System.String (reference type)
int    age  = 25;        // int is an alias for System.Int32 (value type)

Console.WriteLine($"Name: {name}, Age: {age}");

// --- String Interpolation ---
// Prefix a string with $ to embed expressions directly.
// The expression inside {} can be any valid C# expression.
double height = 5.7;
Console.WriteLine($"{name} is {age} years old and {height:F1} feet tall.");
// :F1 is a format specifier — F = fixed-point, 1 = one decimal place

// --- Type Inference with var ---
// The compiler infers the type from the right-hand side.
// var does NOT mean "dynamic" — the type is fixed at compile time.
var city       = "Seattle";          // inferred as string
var population = 750_000;            // inferred as int  (underscores aid readability)
var temperature = 72.5;              // inferred as double

Console.WriteLine($"City: {city}, Pop: {population:N0}, Temp: {temperature}°F");

// --- Verbatim Strings ---
// Prefix with @ to treat backslashes literally (useful for file paths).
string regularPath  = "C:\\Users\\Alice\\Documents";  // escape each backslash
string verbatimPath = @"C:\Users\Alice\Documents";    // same result, cleaner

Console.WriteLine(regularPath);
Console.WriteLine(verbatimPath);

// Verbatim strings can also span multiple lines.
string multiLine = @"Line one
Line two
Line three";
Console.WriteLine(multiLine);

// --- Raw String Literals (C# 11) ---
// Triple-quoted strings — no need to escape anything.
string json = """
    {
        "name": "Alice",
        "age": 25
    }
    """;
Console.WriteLine(json);

// --- Reading Input from the Console ---
Console.Write("Enter your name: ");          // Write (no newline) vs WriteLine (with newline)
string? input = Console.ReadLine();          // returns string? because it can return null

// Use the null-coalescing operator ?? to provide a fallback
string userName = input ?? "Anonymous";
Console.WriteLine($"Hello, {userName}!");

// --- String Methods ---
string greeting = "  Hello, World!  ";
Console.WriteLine(greeting.Trim());           // "Hello, World!"
Console.WriteLine(greeting.ToUpper());        // "  HELLO, WORLD!  "
Console.WriteLine(greeting.Replace("World", "C#")); // "  Hello, C#!  "
Console.WriteLine(greeting.Contains("World"));      // True
Console.WriteLine(greeting.StartsWith("  Hello"));  // True
Console.WriteLine(greeting.Length);                 // 17 (includes spaces)

// --- Number Formatting ---
int    largeNumber = 1_234_567;
double pi          = Math.PI;
decimal price      = 9.99m;    // m suffix = decimal literal

Console.WriteLine($"Large: {largeNumber:N0}");  // 1,234,567
Console.WriteLine($"Pi: {pi:F4}");              // 3.1416
Console.WriteLine($"Price: {price:C}");         // $9.99 (currency, locale-aware)

// --- Constants ---
// const values are evaluated at compile time and cannot change.
const double GravityMs2  = 9.81;
const string AppVersion  = "1.0.0";
Console.WriteLine($"Gravity: {GravityMs2} m/s², App version: {AppVersion}");

// =============================================================================
// Exercise:
// 1. Declare a variable for your favorite programming language using var.
//    Print: "My favorite language is [language]."
// 2. Ask the user for their birth year. Calculate and print their approximate age.
//    Hint: int.Parse(Console.ReadLine()!) converts a string to int.
// 3. Create a verbatim string containing a Windows file path and print it.
// 4. Use string interpolation with a format specifier to print a decimal
//    number rounded to exactly 2 decimal places.
// 5. Challenge: use a raw string literal to embed a multi-line SQL query.
// =============================================================================
