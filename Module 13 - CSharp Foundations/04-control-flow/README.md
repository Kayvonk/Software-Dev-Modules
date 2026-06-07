# Control Flow

## What You'll Learn
- `if`/`else if`/`else` and compound boolean conditions
- Modern C# switch expressions with pattern matching
- `for`, `foreach`, `while`, and `do-while` loops
- `break` and `continue`
- `goto` and why to avoid it
- Ternary operator (`?:`) and null-coalescing operators (`??`, `??=`)

---

## Explanation

Control flow determines the order in which statements execute. C# provides the standard set of branching and looping constructs found in most languages, but adds powerful modern features — particularly **switch expressions** with pattern matching — that make branching code dramatically more readable and less error-prone.

---

## Key Concepts

### if / else if / else
```csharp
int score = 78;

if (score >= 90)
    Console.WriteLine("A");
else if (score >= 80)
    Console.WriteLine("B");
else if (score >= 70)
    Console.WriteLine("C");
else
    Console.WriteLine("Below C");

// Compound conditions
bool loggedIn = true;
bool isAdmin  = false;

if (loggedIn && isAdmin)
    Console.WriteLine("Admin dashboard");
else if (loggedIn)
    Console.WriteLine("User dashboard");
else
    Console.WriteLine("Login required");
```

### Switch Expressions (C# 8+)
C#'s switch expressions are more powerful than Java's `switch` because they:
- Are expressions (they return a value)
- Support type patterns, property patterns, and tuple patterns
- Require exhaustiveness — the compiler warns if a case is missing
- Use `_` as the default/discard pattern
- Support `when` guards for additional conditions

```csharp
// Basic switch expression
string label = score switch
{
    >= 90           => "Excellent",
    >= 75 and < 90  => "Good",
    >= 60 and < 75  => "Satisfactory",
    _               => "Needs improvement"
};

// Type pattern matching
object shape = GetShape();
double area = shape switch
{
    Circle    c => Math.PI * c.Radius * c.Radius,
    Rectangle r => r.Width * r.Height,
    null        => throw new ArgumentNullException(nameof(shape)),
    _           => throw new NotSupportedException()
};

// Property patterns
var order = new Order { Status = "Shipped", Total = 200 };
string msg = order switch
{
    { Status: "Shipped",   Total: > 100 } => "Express shipped",
    { Status: "Shipped"                 } => "Standard shipped",
    { Status: "Delivered"               } => "Delivered",
    _                                     => "Unknown"
};

// Tuple patterns
string Describe(bool isWeekend, bool isHoliday) => (isWeekend, isHoliday) switch
{
    (true,  true)  => "Holiday weekend",
    (true,  false) => "Weekend",
    (false, true)  => "Holiday",
    (false, false) => "Workday"
};
```

### for and foreach
```csharp
// for — use when you need the index or a numeric range
for (int i = 0; i < 10; i++)
    Console.Write(i);

// foreach — use when iterating a collection (cleaner, less error-prone)
string[] names = { "Alice", "Bob", "Charlie" };
foreach (string name in names)
    Console.WriteLine(name);

// foreach with index (.NET 9 / LINQ)
foreach ((int i, string name) in names.Index())
    Console.WriteLine($"{i}: {name}");

// foreach over dictionary with deconstruction
var scores = new Dictionary<string, int> { ["Alice"] = 95, ["Bob"] = 87 };
foreach (var (name, score) in scores)
    Console.WriteLine($"{name}: {score}");
```

### while and do-while
```csharp
// while — condition checked before each iteration
int n = 0;
while (n < 5)
{
    Console.Write(n);
    n++;
}

// do-while — condition checked AFTER each iteration
// Guarantees the body runs at least once.
// Common use: input validation loops.
string input;
do
{
    Console.Write("Enter 'yes' or 'no': ");
    input = Console.ReadLine() ?? "";
} while (input != "yes" && input != "no");
```

### break and continue
```csharp
// break — exit the loop immediately
foreach (int n in numbers)
{
    if (n < 0) break; // stop processing on first negative
    Console.Write(n);
}

// continue — skip to the next iteration
for (int i = 0; i < 20; i++)
{
    if (i % 2 == 0) continue; // skip even numbers
    Console.Write(i);
}
```

### goto — Avoid It
```csharp
// goto exists but breaks the mental model of structured programming.
// Every use of goto can be replaced with a method, a boolean flag, or break.

// BAD:
for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++)
        if (found) goto Done;
Done:
Console.WriteLine("Done");

// GOOD — extract to a method:
static bool Search(int[][] grid, int target)
{
    foreach (var row in grid)
        foreach (var cell in row)
            if (cell == target)
                return true; // clean exit
    return false;
}
```

### Ternary and Null-Coalescing
```csharp
// Ternary: concise if/else that returns a value
string status = age >= 18 ? "Adult" : "Minor";

// ?? — null-coalescing: return right side if left side is null
string name = GetName() ?? "Anonymous";

// ??= — null-coalescing assignment: assign only if currently null
name ??= "DefaultUser";

// ?. — null-conditional: short-circuit on null instead of throwing
int? len = someString?.Length;  // null if someString is null
string upper = someString?.ToUpper() ?? "(none)";
```

---

## Common Mistakes

- **Missing the `_` (discard) case in a switch expression.** The compiler will warn about non-exhaustive switch expressions, but ignoring the warning produces a `SwitchExpressionException` at runtime.
- **Using `=` instead of `==` in conditions.** `if (x = 5)` is a compile error in C# (unlike C) — C# doesn't allow assignment in a boolean context unless the result is explicitly bool.
- **Off-by-one errors in for loops.** `i < n` vs `i <= n` is the classic mistake. Prefer `foreach` when you don't need the index.
- **Modifying a collection inside foreach.** This throws an `InvalidOperationException`. Copy the collection first or use a `for` loop with an index.
- **Overusing goto.** It is almost never needed. Extract nested logic into methods and use `return`.
- **Chaining ternaries deeply.** A ternary three levels deep is unreadable. Use an if/else or switch expression instead.

---

## Try It

1. Write a switch expression for the current hour (0–23) that returns "Morning", "Afternoon", "Evening", or "Night".
2. Write a `for` loop printing the multiplication table for a given number.
3. Write a `while` loop that generates random integers between 1 and 100 until it hits a prime number, counting how many attempts it took.
4. Rewrite a nested `for` loop with a `break` to exit both loops by extracting the body into a local function that uses `return`.
5. Use `??=` to initialize a `List<string>?` to an empty list if it is currently `null`.

---

## Summary

C# provides the standard control-flow toolkit plus modern switch expressions that support type, property, and tuple patterns. Switch expressions are strictly more powerful than Java's switch and eliminate the entire class of bugs caused by missing `break` statements. Prefer `foreach` over `for` for collections. Use `??` and `?.` liberally to write null-safe code without verbose null checks. Avoid `goto` — it always has a cleaner alternative.
