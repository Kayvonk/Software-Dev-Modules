# Types and Variables

## What You'll Learn
- The difference between value types and reference types
- Where each type lives in memory (stack vs heap)
- How to use nullable types (`int?`, `string?`)
- `var`, `const`, and `readonly`
- Type casting: implicit, explicit, and safe parsing
- What boxing and unboxing are and why they matter for performance

---

## Explanation

Every variable in C# has a type, and every type is either a **value type** or a **reference type**. This distinction determines how the data is stored, copied, and garbage collected.

### The Stack and the Heap

| | Stack | Heap |
|--|-------|------|
| **Stores** | Value type data, references (pointers) | Objects (reference type data) |
| **Allocation** | Automatic — grows and shrinks as methods call/return | Dynamic — managed by the garbage collector |
| **Speed** | Very fast | Slower (GC overhead, cache misses) |
| **Size** | Limited (usually ~1 MB per thread) | Limited only by available RAM |
| **Lifetime** | Scoped to the method/block | Until the GC decides to collect it |

**Value types** (int, double, bool, char, struct, enum) store their data directly on the stack when declared as local variables. When you assign a value type to another variable, you copy the entire value.

**Reference types** (class, string, arrays, delegates, interfaces) store a reference (pointer) on the stack, while the actual data lives on the heap. Assigning a reference type copies only the pointer — both variables point to the same object.

---

## Key Concepts

### Value Types
```csharp
int a = 10;
int b = a;      // b gets a COPY of 10
b = 20;         // changing b does NOT affect a
Console.WriteLine(a); // 10 — unchanged
Console.WriteLine(b); // 20

// Structs are also value types
struct Point { public int X, Y; }
Point p1 = new Point { X = 1, Y = 2 };
Point p2 = p1;           // full copy
p2.X = 99;
Console.WriteLine(p1.X); // 1 — unaffected
```

### Reference Types
```csharp
int[] arr1 = { 1, 2, 3 };
int[] arr2 = arr1;        // arr2 is a REFERENCE to the same array
arr2[0] = 99;
Console.WriteLine(arr1[0]); // 99 — same array!

// Clone to get an independent copy
int[] arr3 = (int[])arr1.Clone();
arr3[0] = 0;
Console.WriteLine(arr1[0]); // 99 — arr1 was not affected
```

### Nullable Types
```csharp
int  normal   = 42;
int? nullable = null;   // Nullable<int>

// Safe access
int value = nullable ?? 0;           // 0 if null
int safe  = nullable.GetValueOrDefault(-1);

// Check before using .Value
if (nullable.HasValue)
    Console.WriteLine(nullable.Value);

// Nullable reference types (with <Nullable>enable</Nullable>)
string? maybeNull = GetNameFromDatabase(); // could be null
int length = maybeNull?.Length ?? 0;       // safe null-conditional access
```

### var, const, readonly
```csharp
// var — type inferred at compile time, still strongly typed
var count = 0;          // int
var items = new List<string>(); // List<string>

// const — compile-time constant, baked into assembly
const double TaxRate = 0.08;
const string Region  = "US-WEST";

// static readonly — runtime constant, set once (in field initializer or static ctor)
// Use when the value isn't known at compile time or is a complex object.
static readonly DateTime AppStart = DateTime.UtcNow;
static readonly List<string> ValidRoles = new() { "Admin", "User", "Guest" };
```

### Type Casting
```csharp
// Implicit — safe, automatic
int   i = 42;
long  l = i;       // int always fits in long
double d = i;      // int always fits in double

// Explicit — may lose data, you must opt in
double pi    = 3.14159;
int    floor = (int)pi;     // 3 — decimal truncated

// Safe parsing (preferred for user input)
if (double.TryParse("3.14", out double parsed))
    Console.WriteLine(parsed); // 3.14

// as operator — for reference types, returns null instead of throwing
object obj = "hello";
string? str = obj as string;   // "hello"
Button? btn = obj as Button;   // null (no exception)

// is operator — type check
if (obj is string s)
    Console.WriteLine(s.Length); // pattern matching — type test + cast in one
```

### Boxing and Unboxing
```csharp
// Boxing: value type → object (heap allocation)
int x = 42;
object boxed = x;   // new object allocated on heap, value copied in

// Unboxing: object → value type (copy from heap back to stack)
int y = (int)boxed; // must cast to exact type or InvalidCastException

// Performance implication — avoid in hot loops
// BAD: every Add() call boxes the int
ArrayList list = new();
for (int n = 0; n < 1_000_000; n++)
    list.Add(n);   // 1 million heap allocations

// GOOD: generics avoid boxing entirely
List<int> typed = new();
for (int n = 0; n < 1_000_000; n++)
    typed.Add(n);  // no boxing
```

---

## Common Mistakes

- **Assuming string is a value type.** String is a reference type but is *immutable* — modifying it creates a new string. This makes it appear to behave like a value type, but it is not.
- **Forgetting that array assignment copies the reference.** `int[] copy = original` does NOT copy the array — both variables point to the same data.
- **Calling `.Value` on a null `Nullable<T>`.** Always check `.HasValue` or use `??` before accessing `.Value`.
- **Using `int.Parse` on user input.** It throws `FormatException` if the input is not valid. Use `int.TryParse` instead.
- **Mixing `float` and `decimal` for money.** Use `decimal` for all financial calculations. `float` and `double` cannot represent values like `0.1` exactly in binary.
- **Excessive boxing with non-generic collections.** Always prefer `List<T>` over `ArrayList`, `Dictionary<K,V>` over `Hashtable`.

---

## Try It

1. Declare `int a = 5` and `int b = a`. Change `b` to 10. Print both — confirm `a` is still 5.
2. Declare `int[] arr1 = {1,2,3}` and `int[] arr2 = arr1`. Change `arr2[0]` and observe that `arr1[0]` also changed.
3. Clone `arr1` to `arr3` using `.Clone()`. Confirm changes to `arr3` don't affect `arr1`.
4. Declare a `double?` variable set to `null`. Use `??` to print a default value.
5. Try `double.TryParse("hello", out double d)` and print whether it succeeded.
6. Box an `int` into `object`, then unbox it. Multiply the unboxed value by 3.

---

## Summary

C# types are divided into value types (stack-stored, copied on assignment) and reference types (heap-stored, reference copied on assignment). Understanding this distinction is critical for avoiding subtle bugs and writing performant code. Use `int?` or `string?` for nullable values. Prefer `const` for compile-time constants and `readonly` for runtime constants. Always use generic collections like `List<T>` to avoid boxing. When converting types, prefer `TryParse` over `Parse` for any data that originates from user input.
