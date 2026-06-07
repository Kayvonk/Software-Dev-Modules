// =============================================================================
// Module 13 - Lesson 03: Types and Variables
// Covers value types, reference types, nullable types, casting, boxing/unboxing
// =============================================================================

// =============================================================================
// SECTION 1: VALUE TYPES
// Value types store data directly. They live on the stack (in most cases).
// Copying a value type copies the data — changes to the copy do not affect
// the original.
// =============================================================================

Console.WriteLine("=== Value Types ===");

// Integer types — choose based on the range you need
byte   b  = 255;                   // 0 to 255 (8-bit unsigned)
sbyte  sb = -128;                  // -128 to 127 (8-bit signed)
short  s  = 32_767;                // -32,768 to 32,767 (16-bit)
int    i  = 2_147_483_647;         // ~-2.1 billion to ~2.1 billion (32-bit) — most common
long   l  = 9_223_372_036_854_775_807L; // 64-bit — use L suffix for literals

// Floating-point types
float  f  = 3.14f;      // 32-bit, ~7 significant digits. f suffix required.
double d  = 3.141592653589793; // 64-bit, ~15 significant digits. Default for decimals.
decimal dec = 9.99m;    // 128-bit, 28-29 significant digits. m suffix required.
                         // Use decimal for money — float/double have rounding errors.

// Boolean
bool isActive = true;
bool isDeleted = false;

// Character — a single Unicode character (UTF-16)
char letter    = 'A';
char newline   = '\n';   // escape sequences work inside char literals
char copyright = '©'; // Unicode escape: ©

// Struct — a user-defined value type
// Structs are value types, so they are copied on assignment.
struct Point
{
    public int X;
    public int Y;
    public override string ToString() => $"({X}, {Y})";
}

Point p1 = new Point { X = 3, Y = 4 };
Point p2 = p1;            // p2 is a COPY of p1
p2.X = 99;               // modifying p2 does NOT affect p1
Console.WriteLine($"p1: {p1}, p2: {p2}");  // p1: (3, 4), p2: (99, 4)

Console.WriteLine($"int: {i}, long: {l}, double: {d}, decimal: {dec}");
Console.WriteLine($"char: {letter} (code {(int)letter}), bool: {isActive}");

// =============================================================================
// SECTION 2: REFERENCE TYPES
// Reference types store a reference (pointer) to data on the heap.
// Copying a reference type copies the reference — both variables point to
// the same object. Changes through one variable are visible through the other.
// =============================================================================

Console.WriteLine("\n=== Reference Types ===");

// string — immutable reference type (behaves like a value type due to immutability)
string str1 = "Hello";
string str2 = str1;      // str2 points to the same string object
str2 = "World";          // this creates a NEW string — str1 is unchanged
Console.WriteLine($"str1: {str1}, str2: {str2}"); // str1: Hello, str2: World

// Arrays — reference types
int[] arr1 = { 1, 2, 3, 4, 5 };
int[] arr2 = arr1;        // arr2 points to the SAME array
arr2[0] = 99;             // modifying arr2[0] ALSO modifies arr1[0]
Console.WriteLine($"arr1[0]: {arr1[0]}, arr2[0]: {arr2[0]}"); // both are 99

// To get an independent copy of an array, use Array.Copy or LINQ
int[] arr3 = (int[])arr1.Clone();
arr3[0] = 0;
Console.WriteLine($"arr1[0]: {arr1[0]}, arr3[0]: {arr3[0]}"); // 99, 0 — independent

// Objects (class instances) — reference types
class Dog
{
    public string Name { get; set; } = "";
    public int Age { get; set; }
}

Dog dog1 = new Dog { Name = "Rex", Age = 3 };
Dog dog2 = dog1;          // dog2 points to the SAME Dog object
dog2.Name = "Max";        // changes through dog2 affect dog1
Console.WriteLine($"dog1.Name: {dog1.Name}"); // Max — same object!

// =============================================================================
// SECTION 3: NULLABLE TYPES
// By default, value types cannot be null. Add ? to allow null.
// Reference types can always be null, but with <Nullable>enable</Nullable>
// the compiler will warn you.
// =============================================================================

Console.WriteLine("\n=== Nullable Types ===");

int  normalInt   = 42;
int? nullableInt = null;  // int? is shorthand for Nullable<int>

Console.WriteLine($"normalInt: {normalInt}");
Console.WriteLine($"nullableInt is null: {nullableInt == null}");
Console.WriteLine($"nullableInt.HasValue: {nullableInt.HasValue}");

// Assigning a value later
nullableInt = 100;
Console.WriteLine($"nullableInt after assignment: {nullableInt}");
Console.WriteLine($"nullableInt.Value: {nullableInt.Value}"); // .Value throws if null!

// Safe access patterns
int result1 = nullableInt ?? -1;                       // null-coalescing: use -1 if null
int result2 = nullableInt.GetValueOrDefault(0);        // returns 0 if null
int? result3 = nullableInt.HasValue ? nullableInt * 2 : null; // conditional

Console.WriteLine($"result1: {result1}, result2: {result2}, result3: {result3}");

// Nullable reference types (requires <Nullable>enable</Nullable> in .csproj)
string? maybeNull = null;
int length = maybeNull?.Length ?? 0;  // null-conditional ?. + null-coalescing ??
Console.WriteLine($"length of null string: {length}"); // 0

// =============================================================================
// SECTION 4: var, const, readonly
// =============================================================================

Console.WriteLine("\n=== var, const, readonly ===");

// var — the compiler infers the type. The type is FIXED at compile time.
var inferredString = "hello";     // string
var inferredInt    = 42;          // int
var inferredList   = new List<int> { 1, 2, 3 }; // List<int>

// Hovering over var in an IDE shows you the inferred type.
Console.WriteLine($"var types: {inferredString.GetType().Name}, {inferredInt.GetType().Name}");

// const — compile-time constant. Must be initialized at declaration.
// Only primitive types, string, and enum can be const.
const double Pi      = 3.141592653589793;
const int    MaxSize = 100;
const string Prefix  = "APP_";

// readonly — runtime constant. Can be set in a constructor but not after.
// Can be any type (unlike const).
// (readonly fields are typically inside classes — shown here for illustration)
Console.WriteLine($"Pi: {Pi}, MaxSize: {MaxSize}, Prefix: {Prefix}");

// =============================================================================
// SECTION 5: TYPE CASTING
// =============================================================================

Console.WriteLine("\n=== Type Casting ===");

// Implicit conversion — safe, no data loss, done automatically
int    smallInt = 42;
long   bigLong  = smallInt;   // int fits in long — implicit
double bigDouble = smallInt;  // int fits in double — implicit
Console.WriteLine($"int to long: {bigLong}, int to double: {bigDouble}");

// Explicit conversion (cast) — may lose data, requires a cast operator
double bigD  = 9.99;
int    truncI = (int)bigD;     // truncates to 9 — the decimal part is LOST
Console.WriteLine($"9.99 cast to int: {truncI}"); // 9

long bigL  = 3_000_000_000L;
int  smallI = (int)bigL;       // overflow! the value doesn't fit in int
Console.WriteLine($"3 billion cast to int (overflow): {smallI}"); // garbage value

// Checked context — throws OverflowException instead of silently wrapping
try
{
    int safe = checked((int)bigL);
}
catch (OverflowException ex)
{
    Console.WriteLine($"OverflowException caught: {ex.Message}");
}

// Safe parsing of strings
string numberStr = "123";
int parsed = int.Parse(numberStr);          // throws FormatException if invalid
Console.WriteLine($"Parsed: {parsed}");

if (int.TryParse("abc", out int tryResult))
    Console.WriteLine($"Parsed: {tryResult}");
else
    Console.WriteLine("TryParse failed gracefully — no exception");

// Convert class — converts between types, handles null
object? obj = null;
int fromNull = Convert.ToInt32(obj);   // returns 0 for null (unlike (int)null which fails)
Console.WriteLine($"Convert null to int: {fromNull}"); // 0

// =============================================================================
// SECTION 6: BOXING AND UNBOXING
// Boxing wraps a value type in an object on the heap.
// Unboxing extracts it back. Both have a performance cost.
// Avoid boxing in hot paths — use generics instead.
// =============================================================================

Console.WriteLine("\n=== Boxing and Unboxing ===");

int  valueType = 42;
object boxed   = valueType;   // BOXING — copies int to heap, wraps in object reference
int  unboxed   = (int)boxed;  // UNBOXING — copies value back from heap to stack

Console.WriteLine($"Value: {valueType}, Boxed: {boxed}, Unboxed: {unboxed}");

// Why boxing is a problem:
// Old-style non-generic collections caused boxing for every value type stored.
System.Collections.ArrayList legacyList = new();
legacyList.Add(1);  // boxes int
legacyList.Add(2);  // boxes int
int first = (int)legacyList[0]!; // unboxes — requires explicit cast

// Modern solution: use generics — no boxing occurs
List<int> modernList = new() { 1, 2, 3 };
int firstModern = modernList[0]; // no boxing, no cast

Console.WriteLine($"Legacy (boxed): {first}, Modern (no boxing): {firstModern}");

// =============================================================================
// Exercise:
// 1. Declare a nullable double (double?) set to null.
//    Use the null-coalescing operator to print 0.0 if null, or the value if not.
// 2. Try to cast the string "3.14" to a double using double.TryParse.
//    Print whether it succeeded and the resulting value.
// 3. Declare a struct named Rectangle with Width and Height fields.
//    Create two Rectangle instances where one is a copy of the other.
//    Modify the copy and prove the original is unchanged.
// 4. Demonstrate boxing by storing an int in an object variable.
//    Unbox it back and multiply by 2.
// 5. Challenge: what is the difference between const and static readonly?
//    Research and add a comment explaining when to use each.
// =============================================================================
