# Classes and OOP

## What You'll Learn
- How to define classes with fields, constructors, and methods
- Properties: auto-properties, computed properties, `init`-only setters
- Object initializer syntax
- Static members and static factory methods
- C# `record` types — immutable data classes
- `sealed` classes
- Encapsulation through a `BankAccount` example

---

## Explanation

C# is a deeply object-oriented language. Classes are the primary unit of abstraction. Understanding properties (C#'s key OOP feature), records (C#'s answer to immutable data), and encapsulation (exposing only what callers need) is essential for writing production C# code.

---

## Key Concepts

### Class Definition
```csharp
class Animal
{
    // Fields — private by default, store data
    private string _name;
    private int    _age;

    // Constructor — called when creating an instance
    public Animal(string name, int age)
    {
        _name = name;
        _age  = age;
    }

    // Methods — public behavior
    public void Speak() => Console.WriteLine($"{_name} says hello!");

    // ToString override — used by Console.WriteLine
    public override string ToString() => $"Animal({_name}, {_age})";
}

var dog = new Animal("Rex", 3);
dog.Speak();
Console.WriteLine(dog);
```

### Properties
Properties are C#'s answer to Java's getter/setter methods — but they are first-class syntax.

```csharp
class Temperature
{
    // Full property with backing field
    private double _celsius;
    public double Celsius
    {
        get => _celsius;
        set
        {
            if (value < -273.15)
                throw new ArgumentOutOfRangeException("Temperature below absolute zero!");
            _celsius = value;
        }
    }

    // Computed property — no backing field
    public double Fahrenheit => _celsius * 9 / 5 + 32;

    // Auto-property — compiler generates the backing field
    public string Unit { get; set; } = "Celsius";

    // init-only property — settable only during object construction
    public string Label { get; init; } = "Temperature";
}

var t = new Temperature { Label = "Body temp", Celsius = 37 };
// t.Label = "other"; // COMPILE ERROR — init only
Console.WriteLine(t.Fahrenheit); // 98.6
```

### Object Initializer Syntax
```csharp
// Without initializer:
var u = new User();
u.Name  = "Alice";
u.Email = "alice@example.com";

// With object initializer — cleaner, especially for records and DTOs:
var u2 = new User { Name = "Alice", Email = "alice@example.com" };

// Combine constructor + initializer:
var u3 = new User("alice@example.com") { Name = "Alice", IsAdmin = true };
```

### Static Members
```csharp
class Counter
{
    // Static field — one copy shared across all instances
    private static int _total = 0;

    // Static property — read-only externally
    public static int Total => _total;

    // Instance field
    public int Id { get; }

    public Counter()
    {
        _total++;
        Id = _total;
    }

    // Static method — no 'this', no access to instance members
    public static void Reset() => _total = 0;
}

var c1 = new Counter(); // Id=1, Total=1
var c2 = new Counter(); // Id=2, Total=2
Console.WriteLine(Counter.Total); // 2
Counter.Reset();
Console.WriteLine(Counter.Total); // 0
```

### Records — Immutable Data Classes
C# records are ideal for **DTOs (Data Transfer Objects)**, **value objects**, and any data that should be immutable.

```csharp
// Positional record — concise syntax
// Compiler generates: constructor, get-only properties, Equals, GetHashCode, ToString, deconstruct
record Person(string FirstName, string LastName, int Age);

var alice = new Person("Alice", "Smith", 30);
var bob   = alice with { FirstName = "Bob" }; // non-destructive mutation

// Value-based equality
var alice2 = new Person("Alice", "Smith", 30);
Console.WriteLine(alice == alice2);  // True — records compare by VALUE, not reference

// Deconstruction
var (first, last, age) = alice;
Console.WriteLine($"{first} {last}, {age}");

// Records can have methods and additional properties
record Circle(double Radius)
{
    public double Area        => Math.PI * Radius * Radius;
    public double Perimeter   => 2 * Math.PI * Radius;
    public bool   IsValid     => Radius > 0;
}

// record struct (C# 10) — value type, no heap allocation
record struct Point(int X, int Y);
```

### Sealed Classes
```csharp
// sealed prevents this class from being subclassed
sealed class Singleton
{
    private static readonly Singleton _instance = new();
    private Singleton() { }
    public static Singleton Instance => _instance;
    public void DoWork() => Console.WriteLine("Working");
}

// All record types are implicitly sealed
record ImmutableId(Guid Value); // cannot be inherited
```

### Encapsulation (BankAccount Example)
```csharp
class BankAccount
{
    // Public read / private write — only methods inside can change Balance
    public decimal Balance { get; private set; }

    // Private list — callers get a read-only view
    private readonly List<string> _log = new();
    public IReadOnlyList<string> Log => _log.AsReadOnly();

    public BankAccount(decimal initialBalance)
    {
        if (initialBalance < 0)
            throw new ArgumentException("Initial balance cannot be negative.");
        Balance = initialBalance;
        _log.Add($"Opened with {initialBalance:C}");
    }

    public void Deposit(decimal amount)
    {
        if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount));
        Balance += amount;
        _log.Add($"+{amount:C} → {Balance:C}");
    }

    public void Withdraw(decimal amount)
    {
        if (amount > Balance) throw new InvalidOperationException("Insufficient funds.");
        Balance -= amount;
        _log.Add($"-{amount:C} → {Balance:C}");
    }
}
```

---

## Common Mistakes

- **Public fields instead of properties.** Always expose data through properties, not fields. Properties let you add validation, computed values, or change the backing store later without breaking callers.
- **Forgetting `private set` or `init`.** If you use a plain auto-property (`public string Name { get; set; }`), anyone can change it. Consider whether external mutability is intentional.
- **Using class when record fits better.** If the type is purely data with no mutable state, a record gives you equality, deconstruction, and `with` for free.
- **Not calling the base class constructor in inheritance.** Always call `base(...)` in derived constructors if the base class doesn't have a parameterless constructor.
- **Static mutable state.** Static fields are global state — test-unfriendly and thread-unsafe unless protected with locks. Keep static state minimal.
- **Exposing `List<T>` directly.** Return `IReadOnlyList<T>` or `IEnumerable<T>` to prevent callers from modifying internal collections.

---

## Try It

1. Create a `Student` record with `Name`, `GPA`, and `Year`. Use `with` to create a version with an incremented year.
2. Create a `BankAccount` class with `Deposit`, `Withdraw`, and a private `_balance` field exposed through a read-only property.
3. Add a static `InterestRate` property to `BankAccount` that applies to all accounts.
4. Create a `sealed` class `PrimaryKey` that wraps a `Guid` and prevents subclassing.
5. Overload the `+` operator on a `Money` record to add two Money values.

---

## Summary

Classes are C#'s core building block. Properties (not fields) are the standard way to expose data. The `init` modifier enables immutable object construction via object initializers. `static` members belong to the type, not instances. Records are immutable data classes with value-based equality, built-in deconstruction, and non-destructive `with` mutation — use them for DTOs and value objects. `sealed` prevents inheritance. Encapsulation — hiding internal state behind controlled public methods — is the most important OOP principle for writing maintainable code.
