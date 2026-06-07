# Methods and Parameters

## What You'll Learn
- How to define and call methods in C#
- Optional parameters and named arguments
- `ref`, `out`, and `in` parameter modifiers — and when to use each
- Method overloading
- The `params` keyword for variable-length argument lists
- Expression-bodied methods (`=>`) for concise single-expression methods
- Local functions — helper functions scoped inside a method

---

## Explanation

Methods are the fundamental unit of behavior in C#. Everything executable lives in a method. C# provides a rich set of parameter-passing mechanisms that let you write APIs that are both safe and expressive.

### Value Types Are Passed by Value

By default, C# passes value types (int, double, struct, etc.) **by value** — the method receives a copy. Changes to the parameter inside the method do NOT affect the caller's variable.

Reference types (class instances, arrays, strings) are passed by value too, but what's copied is the *reference* (pointer), not the object. This means the method can mutate the object, but reassigning the parameter to a different object does not affect the caller.

The `ref`, `out`, and `in` modifiers change this behavior for value types (and can also be applied to reference types for different semantics).

---

## Key Concepts

### Optional Parameters and Named Arguments
```csharp
// Optional parameters must come after required ones
static void SendEmail(
    string to,
    string subject,
    string body = "",         // optional
    bool   isHtml = false,   // optional
    int    priority = 3)     // optional
{
    // ...
}

// You can omit optional parameters
SendEmail("alice@example.com", "Hello");

// Named arguments — skip optional params in the middle
SendEmail("bob@example.com", "Hi", priority: 1);

// Named arguments make call sites self-documenting
SendEmail(
    to:       "carol@example.com",
    subject:  "Meeting",
    isHtml:   true);
```

### ref — Pass by Reference (Read and Write)
```csharp
// The caller's variable is passed by reference.
// The method can read and modify it.
// Caller must initialize the variable and use the 'ref' keyword.
static void Swap(ref int a, ref int b)
{
    (a, b) = (b, a);  // tuple swap
}

int x = 1, y = 2;
Swap(ref x, ref y);
Console.WriteLine($"x={x}, y={y}");  // x=2, y=1
```

### out — Output Parameter
```csharp
// The method must assign the out parameter before returning.
// The caller does not need to initialize it.
// Perfect for methods that return a status AND a result.
static bool TryParse(string s, out int result)
{
    return int.TryParse(s, out result);
}

if (TryParse("42", out int value))
    Console.WriteLine(value); // 42

// Inline declaration (C# 7+) — declare at the call site
if (int.TryParse("100", out int n))
    Console.WriteLine(n);

// Discard with _ when you don't care about the output
if (int.TryParse("abc", out _))
    Console.WriteLine("parsed"); // not reached
```

### in — Read-Only Reference
```csharp
// The method receives a reference (no copy) but cannot modify the value.
// Use for large structs to avoid expensive copies.
static double Dot(in Vector3 a, in Vector3 b)
    => a.X * b.X + a.Y * b.Y + a.Z * b.Z;

// The compiler enforces read-only — any assignment to 'a' or 'b' is an error.
```

### Method Overloading
```csharp
// Same name, different parameter types or count
static int    Clamp(int    value, int    min, int    max) => Math.Clamp(value, min, max);
static double Clamp(double value, double min, double max) => Math.Clamp(value, min, max);

Clamp(5, 0, 10);      // calls int version
Clamp(3.7, 0.0, 1.0); // calls double version
```

### params
```csharp
static double Average(params double[] values)
{
    if (values.Length == 0) return 0;
    return values.Sum() / values.Length;
}

Average(1, 2, 3);         // pass individual arguments
Average(10, 20, 30, 40);  // any number of arguments
Average(new double[]{5, 6, 7}); // or pass an array

// params must be the last parameter
static void Log(string level, params string[] messages) { ... }
```

### Expression-Bodied Methods
```csharp
// Full method:
static int Add(int a, int b) { return a + b; }

// Expression-bodied — same thing, one line:
static int Add(int a, int b) => a + b;

// Works on properties, constructors, finalizers, indexers
public string FullName => $"{FirstName} {LastName}";
public override string ToString() => $"Point({X}, {Y})";
```

### Local Functions
```csharp
static void ProcessOrder(Order order)
{
    ValidateOrder(order);  // call local function

    // ... rest of processing

    // Local function — only visible inside ProcessOrder
    static void ValidateOrder(Order o)
    {
        if (o is null) throw new ArgumentNullException(nameof(o));
        if (o.Total < 0) throw new ArgumentException("Total cannot be negative");
    }
}
```

Local functions are better than private helper methods when:
- The helper is only used in one place
- You want to keep related code together
- You want to prevent accidental capture of outer variables (`static` local functions)

---

## Common Mistakes

- **Forgetting the `ref` keyword at the call site.** Both the method signature and the call site must have `ref` (or `out`). Omitting either is a compile error.
- **Assigning a new object to a `ref` reference type parameter.** This replaces the caller's reference. Most of the time you want to mutate the existing object, not replace it.
- **Assuming `out` parameters initialize themselves.** The method is responsible for assigning every `out` parameter before every possible return path.
- **Using `params` with non-array types.** The parameter type must be an array (`T[]`).
- **Overloading on `ref` vs non-`ref`.** C# does allow this, but it is confusing. Avoid it.
- **Putting optional parameters before required ones.** `void Foo(int a = 0, int b)` is a compile error.
- **Confusing expression-bodied (`=>`) with lambdas.** On a method definition, `=>` is just syntactic sugar for `{ return ...; }`. It is not a lambda.

---

## Try It

1. Write a method `Clamp(int value, int min, int max)` as an expression-bodied method.
2. Write `TrySplit(string input, char separator, out string[] parts)` that splits and returns the parts as an `out` parameter.
3. Write a `Sum(params int[] values)` method and a `Max(params int[] values)` method. Call both with various argument counts.
4. Write a method `Swap<T>(ref T a, ref T b)` that swaps any two values.
5. Write a local function inside a method called `RunReport` that formats a line — it should be declared `static` and take all data as parameters.

---

## Summary

C# methods are defined with a return type, name, and parameter list. Optional parameters and named arguments make APIs more flexible without overloading. `ref` passes by reference (read/write), `out` is for output-only values that the method must assign, and `in` is a read-only reference for performance. Method overloading lets you use the same name for logically related operations on different types. `params` enables variable-length argument lists. Expression-bodied syntax (`=>`) makes single-expression methods concise. Local functions scope helper logic where it belongs — inside the method that needs it.
