// =============================================================================
// Module 13 - Lesson 04: Control Flow
// Covers if/else, switch expressions, loops, break/continue, ternary, ??
// =============================================================================

// =============================================================================
// SECTION 1: if / else if / else
// =============================================================================

Console.WriteLine("=== if / else ===");

int score = 78;

if (score >= 90)
    Console.WriteLine("Grade: A");
else if (score >= 80)
    Console.WriteLine("Grade: B");
else if (score >= 70)
    Console.WriteLine("Grade: C");
else if (score >= 60)
    Console.WriteLine("Grade: D");
else
    Console.WriteLine("Grade: F");

// Compound conditions
bool isWeekend = true;
bool isHoliday = false;

if (isWeekend || isHoliday)
    Console.WriteLine("Day off!");
else
    Console.WriteLine("Working day.");

if (score > 60 && !isHoliday)
    Console.WriteLine("Attending class.");

// =============================================================================
// SECTION 2: switch expressions (modern C# 8+ pattern matching)
// Switch expressions are more powerful than classic switch statements.
// They return a value and are expressions, not statements.
// =============================================================================

Console.WriteLine("\n=== switch expressions ===");

// Classic switch statement (still valid but verbose)
string dayName;
int day = 3;
switch (day)
{
    case 1: dayName = "Monday";    break;
    case 2: dayName = "Tuesday";   break;
    case 3: dayName = "Wednesday"; break;
    default: dayName = "Other";    break;
}

// Modern switch expression — concise, returns a value
dayName = day switch
{
    1 => "Monday",
    2 => "Tuesday",
    3 => "Wednesday",
    4 => "Thursday",
    5 => "Friday",
    6 => "Saturday",
    7 => "Sunday",
    _ => throw new ArgumentOutOfRangeException(nameof(day), $"Invalid day: {day}")
};
Console.WriteLine($"Day {day} is {dayName}");

// Switch expression with type patterns
object shape = new Circle(5.0);
double area = shape switch
{
    Circle  c              => Math.PI * c.Radius * c.Radius,
    Rectangle r            => r.Width * r.Height,
    Triangle t             => 0.5 * t.Base * t.Height,
    null                   => throw new ArgumentNullException(nameof(shape)),
    _                      => throw new NotSupportedException($"Shape {shape.GetType().Name} not supported")
};
Console.WriteLine($"Area: {area:F2}");

// Switch expression with when guards
string ScoreLabel(int s) => s switch
{
    >= 90                  => "Excellent",
    >= 75 and < 90         => "Good",
    >= 60 and < 75         => "Satisfactory",
    _                      => "Needs improvement"
};
Console.WriteLine(ScoreLabel(score));

// Property pattern matching
var order = new Order { Status = "Shipped", Total = 150.0 };
string message = order switch
{
    { Status: "Pending",  Total: > 100 } => "Large order pending approval",
    { Status: "Pending"  }               => "Order pending",
    { Status: "Shipped"  }               => "Your order is on the way!",
    { Status: "Delivered"}               => "Order delivered",
    _                                    => "Unknown status"
};
Console.WriteLine(message);

// Tuple patterns
(bool isLoggedIn, bool isAdmin) user = (true, false);
string access = user switch
{
    (true, true)  => "Full access",
    (true, false) => "User access",
    (false, _)    => "No access — please log in"
};
Console.WriteLine(access);

// =============================================================================
// SECTION 3: for loop
// =============================================================================

Console.WriteLine("\n=== for loop ===");

for (int i = 0; i < 5; i++)
    Console.Write($"{i} ");
Console.WriteLine();

// Counting down
for (int i = 10; i >= 0; i -= 2)
    Console.Write($"{i} ");
Console.WriteLine();

// Nested loops
for (int row = 1; row <= 3; row++)
{
    for (int col = 1; col <= 3; col++)
        Console.Write($"{row * col,3}");  // ,3 = right-align in width 3
    Console.WriteLine();
}

// =============================================================================
// SECTION 4: foreach loop
// foreach is preferred over for when iterating a collection.
// =============================================================================

Console.WriteLine("\n=== foreach loop ===");

string[] fruits = { "Apple", "Banana", "Cherry", "Date" };
foreach (string fruit in fruits)
    Console.WriteLine($"  {fruit}");

// foreach with index using LINQ (no classic for loop needed)
foreach ((int index, string fruit) in fruits.Index())
    Console.WriteLine($"  [{index}] {fruit}");

// foreach over a dictionary
var capitals = new Dictionary<string, string>
{
    ["France"]  = "Paris",
    ["Germany"] = "Berlin",
    ["Japan"]   = "Tokyo"
};

foreach (KeyValuePair<string, string> pair in capitals)
    Console.WriteLine($"  {pair.Key} → {pair.Value}");

// Shorthand with var
foreach (var (country, city) in capitals)  // deconstruction
    Console.WriteLine($"  {country}: {city}");

// =============================================================================
// SECTION 5: while and do-while
// =============================================================================

Console.WriteLine("\n=== while / do-while ===");

// while — checks condition BEFORE each iteration
int count = 0;
while (count < 5)
{
    Console.Write($"{count} ");
    count++;
}
Console.WriteLine();

// do-while — checks condition AFTER each iteration (always runs at least once)
int number = 0;
do
{
    Console.Write($"{number} ");
    number++;
} while (number < 5);
Console.WriteLine();

// Common do-while use case: input validation
// (commented out to avoid blocking execution in a demo)
// string input;
// do
// {
//     Console.Write("Enter a positive number: ");
//     input = Console.ReadLine() ?? "";
// } while (!int.TryParse(input, out int n) || n <= 0);

// =============================================================================
// SECTION 6: break and continue
// =============================================================================

Console.WriteLine("\n=== break / continue ===");

// break — exits the loop immediately
for (int i = 0; i < 10; i++)
{
    if (i == 5) break;   // stop at 5
    Console.Write($"{i} ");
}
Console.WriteLine("(stopped at 5)");

// continue — skips the rest of the current iteration
for (int i = 0; i < 10; i++)
{
    if (i % 2 == 0) continue; // skip even numbers
    Console.Write($"{i} ");
}
Console.WriteLine("(odd numbers only)");

// break inside nested loops — only exits the innermost loop
for (int outer = 0; outer < 3; outer++)
{
    for (int inner = 0; inner < 3; inner++)
    {
        if (inner == 1) break;  // exits inner loop, outer continues
        Console.Write($"({outer},{inner}) ");
    }
}
Console.WriteLine();

// =============================================================================
// SECTION 7: goto — and why not to use it
// goto jumps to a labeled statement. It exists in C# mainly for:
//   1. Breaking out of nested loops (use a helper method instead)
//   2. Legacy C code ports
//   3. switch fall-through (rarely needed with switch expressions)
// AVOID goto in new code. It makes control flow impossible to follow.
// =============================================================================

Console.WriteLine("\n=== goto (avoid in production code) ===");

// Acceptable use: exiting nested loops
for (int i = 0; i < 3; i++)
{
    for (int j = 0; j < 3; j++)
    {
        if (i == 1 && j == 1)
            goto DoneSearching;  // exit both loops at once
        Console.Write($"({i},{j}) ");
    }
}
DoneSearching:
Console.WriteLine("\nSearch complete.");

// Better approach: extract to a method and use return
static bool Search(int[,] matrix, int target)
{
    for (int r = 0; r < matrix.GetLength(0); r++)
        for (int c = 0; c < matrix.GetLength(1); c++)
            if (matrix[r, c] == target)
                return true;  // clean exit — no goto needed
    return false;
}

// =============================================================================
// SECTION 8: Ternary operator and null coalescing
// =============================================================================

Console.WriteLine("\n=== Ternary and null coalescing ===");

// Ternary: condition ? valueIfTrue : valueIfFalse
int age = 20;
string status = age >= 18 ? "Adult" : "Minor";
Console.WriteLine(status); // Adult

// Nested ternary (readable only when kept simple)
string tier = score >= 90 ? "Gold" : score >= 70 ? "Silver" : "Bronze";
Console.WriteLine(tier);

// Null-coalescing: a ?? b — returns a if not null, otherwise b
string? userName = null;
string displayName = userName ?? "Anonymous";
Console.WriteLine(displayName); // Anonymous

// Null-coalescing assignment: a ??= b — assigns b to a only if a is null
userName ??= "DefaultUser";   // userName was null, so it becomes "DefaultUser"
Console.WriteLine(userName);  // DefaultUser

userName ??= "WillNotChange"; // userName is no longer null, so this does nothing
Console.WriteLine(userName);  // DefaultUser

// Null-conditional: a?.Property — returns null instead of throwing NullReferenceException
string? possiblyNull = null;
int? len = possiblyNull?.Length;  // null, not an exception
Console.WriteLine(len.HasValue ? len.Value.ToString() : "null");

// Chain them: ?. and ?? together
string result = possiblyNull?.ToUpper() ?? "(empty)";
Console.WriteLine(result); // (empty)

// =============================================================================
// Supporting types used above
// =============================================================================

record Circle(double Radius);
record Rectangle(double Width, double Height);
record Triangle(double Base, double Height);

class Order
{
    public string Status { get; set; } = "Pending";
    public double Total  { get; set; }
}

// =============================================================================
// Exercise:
// 1. Write a switch expression that maps a month number (1-12) to the season.
//    Use tuple patterns or when guards for the ranges.
// 2. Write a for loop that prints the first 10 Fibonacci numbers.
// 3. Write a while loop that counts down from 100 to 1, printing only
//    numbers divisible by both 3 and 5 (FizzBuzz multiples).
// 4. Use the null-coalescing operator to provide a default value for a
//    Dictionary lookup: dict.TryGetValue(key, out var val) ? val : "default".
// 5. Challenge: rewrite the nested-loop goto example using a local function
//    with return instead of goto.
// =============================================================================
