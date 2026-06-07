// =============================================================================
// Module 13 - Lesson 05: Methods and Parameters
// Covers method syntax, optional/named parameters, ref/out/in,
// overloading, params, expression-bodied members, and local functions
// =============================================================================

// =============================================================================
// SECTION 1: Basic method syntax
// =============================================================================

Console.WriteLine("=== Basic Methods ===");

// Calling static methods defined in this file (top-level functions)
int sum = Add(3, 4);
Console.WriteLine($"Add(3, 4) = {sum}");

string greeting = Greet("Alice");
Console.WriteLine(greeting);

// Methods that return nothing use 'void'
PrintSeparator('-', 30);

// --- Method definitions ---

// Return type, name, parameter list
static int Add(int a, int b)
{
    return a + b;
}

static string Greet(string name)
{
    return $"Hello, {name}!";
}

static void PrintSeparator(char ch, int length)
{
    Console.WriteLine(new string(ch, length));
}

// =============================================================================
// SECTION 2: Optional parameters and named arguments
// Optional parameters must come AFTER required parameters.
// =============================================================================

Console.WriteLine("\n=== Optional Parameters & Named Arguments ===");

// Optional parameters have a default value
static string FormatName(string first, string last, string title = "")
{
    string prefix = string.IsNullOrEmpty(title) ? "" : title + " ";
    return $"{prefix}{first} {last}";
}

Console.WriteLine(FormatName("Alice", "Smith"));            // Alice Smith
Console.WriteLine(FormatName("Bob",   "Jones", "Dr."));    // Dr. Bob Jones

// Named arguments — pass by name rather than position
// This makes call sites self-documenting and allows any order
static void CreateUser(string username, string email, int age = 0, bool isAdmin = false)
{
    Console.WriteLine($"User: {username}, Email: {email}, Age: {age}, Admin: {isAdmin}");
}

CreateUser("alice", "alice@example.com");                         // all defaults
CreateUser("bob", "bob@example.com", age: 30);                    // skip isAdmin
CreateUser("charlie", "c@example.com", isAdmin: true, age: 25);  // named, any order

// =============================================================================
// SECTION 3: ref, out, and in parameters
// By default, C# passes value types by value (a copy).
// ref / out / in change this behavior.
// =============================================================================

Console.WriteLine("\n=== ref / out / in Parameters ===");

// --- ref: pass by reference (read AND write access) ---
// The caller must initialize the variable before passing it.
static void DoubleIt(ref int value)
{
    value *= 2;  // modifies the caller's variable
}

int x = 10;
DoubleIt(ref x);          // must use 'ref' at the call site too
Console.WriteLine($"After DoubleIt: {x}");  // 20

// --- out: output parameter (write-only from the method's perspective) ---
// The method MUST assign the variable before returning.
// The caller does NOT need to initialize it before passing.
static bool TryDivide(int dividend, int divisor, out int result)
{
    if (divisor == 0)
    {
        result = 0;    // must be assigned even in the failure path
        return false;
    }
    result = dividend / divisor;
    return true;
}

if (TryDivide(10, 3, out int quotient))
    Console.WriteLine($"10 / 3 = {quotient}");

if (!TryDivide(10, 0, out int _))   // discard output with _
    Console.WriteLine("Division by zero!");

// out with inline declaration (C# 7+) — declare the variable in the call
if (int.TryParse("42", out int parsed))
    Console.WriteLine($"Parsed: {parsed}");

// --- in: read-only reference (performance optimization for large structs) ---
// Passes by reference (no copy), but the method cannot modify it.
// Mainly useful for large structs (16+ bytes) to avoid expensive copies.
static double ComputeLength(in System.Numerics.Vector3 v)
{
    // v.X = 0;  // COMPILE ERROR — cannot modify 'in' parameter
    return Math.Sqrt(v.X * v.X + v.Y * v.Y + v.Z * v.Z);
}

var vec = new System.Numerics.Vector3(3, 4, 0);
Console.WriteLine($"Length: {ComputeLength(in vec):F2}");  // 5.00

// =============================================================================
// SECTION 4: Method overloading
// Multiple methods with the same name but different parameter signatures.
// The compiler chooses the right one based on argument types.
// =============================================================================

Console.WriteLine("\n=== Method Overloading ===");

static string Describe(int value)    => $"Integer: {value}";
static string Describe(double value) => $"Double:  {value:F2}";
static string Describe(string value) => $"String:  \"{value}\"";
static string Describe(int a, int b) => $"Two ints: {a} and {b}";

Console.WriteLine(Describe(42));
Console.WriteLine(Describe(3.14));
Console.WriteLine(Describe("hello"));
Console.WriteLine(Describe(1, 2));

// Overloading rules:
// - Return type alone does NOT differentiate overloads
// - Parameter COUNT or TYPES must differ
// - Optional parameters can cause ambiguity — be careful

// =============================================================================
// SECTION 5: params keyword
// Allows a method to accept a variable number of arguments.
// The caller can pass individual values or an array.
// =============================================================================

Console.WriteLine("\n=== params ===");

static int Sum(params int[] numbers)
{
    int total = 0;
    foreach (int n in numbers)
        total += n;
    return total;
}

Console.WriteLine(Sum(1, 2, 3));               // 6
Console.WriteLine(Sum(10, 20, 30, 40, 50));    // 150
Console.WriteLine(Sum());                       // 0 — empty array

int[] myNums = { 7, 8, 9 };
Console.WriteLine(Sum(myNums));                // 24 — array works too

// params must be the LAST parameter
static void Log(string level, params object?[] messages)
{
    Console.Write($"[{level}] ");
    Console.WriteLine(string.Join(", ", messages));
}

Log("INFO", "Server started", "Port:", 8080);
Log("ERROR", "Connection failed");

// =============================================================================
// SECTION 6: Expression-bodied methods (=>)
// When a method body is a single expression, you can use => for brevity.
// =============================================================================

Console.WriteLine("\n=== Expression-Bodied Members ===");

// Expression-bodied method
static double Square(double n) => n * n;
static bool IsEven(int n)      => n % 2 == 0;
static string Hello(string name) => $"Hello, {name}!";

Console.WriteLine(Square(5));       // 25
Console.WriteLine(IsEven(4));       // True
Console.WriteLine(Hello("World"));  // Hello, World!

// Expression-bodied property (in a class — shown inline for completeness)
// public string FullName => $"{FirstName} {LastName}";

// Expression-bodied works on constructors, finalizers, indexers too.

// =============================================================================
// SECTION 7: Local functions
// Functions defined inside another method. They can capture local variables
// (closures), making them perfect for helper logic that is only relevant
// to the containing method.
// =============================================================================

Console.WriteLine("\n=== Local Functions ===");

// Local function defined inside the top-level scope
// (here at top-level, all functions are technically local to the file)
static int Fibonacci(int n)
{
    // Validate input first (guard clause)
    if (n < 0) throw new ArgumentOutOfRangeException(nameof(n));

    // Local function — only visible inside Fibonacci
    static int Fib(int k) => k <= 1 ? k : Fib(k - 1) + Fib(k - 2);

    return Fib(n);
}

for (int i = 0; i <= 10; i++)
    Console.Write($"{Fibonacci(i)} ");
Console.WriteLine();

// Local function capturing outer variables (closure)
static void PrintFactorials(int max)
{
    long runningProduct = 1;

    for (int i = 1; i <= max; i++)
    {
        runningProduct = Multiply(runningProduct, i);
        Console.WriteLine($"{i}! = {runningProduct}");
    }

    // Local function captures 'runningProduct' from enclosing scope
    // (here it just takes parameters, but it could reference outer vars)
    static long Multiply(long a, long b) => a * b;
}

PrintFactorials(7);

// Static local functions (C# 8+) — cannot capture outer variables
// This avoids accidental closures and is slightly more efficient.
// Add 'static' to enforce this at compile time:
static string ToHex(int value)
{
    return Format(value);

    static string Format(int v) => $"0x{v:X8}";  // cannot access 'value' here
}

Console.WriteLine(ToHex(255));   // 0x000000FF
Console.WriteLine(ToHex(4096));  // 0x00001000

// =============================================================================
// Exercise:
// 1. Write an overloaded method called Area that calculates the area of:
//    - A circle (double radius)
//    - A rectangle (double width, double height)
//    - A triangle (double base, double height)
//    Each overload should return a double.
//
// 2. Write a method TryParseDate(string input, out DateTime date) that parses
//    a date string safely. Return true on success, false on failure.
//
// 3. Write a params method called Max that takes any number of ints and
//    returns the largest one. Handle the empty case.
//
// 4. Convert three of the above methods to expression-bodied style (=>).
//
// 5. Challenge: write a local function inside a Countdown method that
//    recursively counts down from n to 1, printing each number.
//    The local function should be declared static.
// =============================================================================
