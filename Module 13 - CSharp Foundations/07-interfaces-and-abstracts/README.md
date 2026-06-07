# Interfaces and Abstract Classes

## What You'll Learn
- How to define and implement interfaces in C#
- Implementing multiple interfaces on a single class
- Default interface methods (C# 8+) and why they exist
- Abstract classes: partial implementation with abstract members
- When to use an interface vs an abstract class

---

## Explanation

Both interfaces and abstract classes define contracts that other types must fulfill, but they serve different purposes:

- An **interface** describes what a type *can do* — it defines a set of capabilities. A class can implement many interfaces.
- An **abstract class** describes what a type *is* — it sits in an inheritance hierarchy and can provide shared state and partial implementation. A class can inherit only one abstract class.

The general rule: **prefer interfaces for flexibility, use abstract classes when shared state or implementation is needed**.

---

## Key Concepts

### Interface Definition
```csharp
interface IShape
{
    // Property contract — implementing type must provide this
    string Name { get; }

    // Method contracts — no implementation (by default)
    double Area();
    double Perimeter();

    // Default interface method (C# 8+) — optional override
    bool IsValid() => Area() > 0;
}
```

### Implementing an Interface
```csharp
class Circle : IShape
{
    public string Name   => "Circle";
    private double _r;

    public Circle(double radius) => _r = radius;

    // Must implement all non-default interface members
    public double Area()      => Math.PI * _r * _r;
    public double Perimeter() => 2 * Math.PI * _r;

    // IsValid() — uses the default from IShape, no override required
}

// Using the interface as a type (polymorphism)
IShape shape = new Circle(5);
Console.WriteLine(shape.Area()); // 78.54
```

### Implementing Multiple Interfaces
```csharp
interface ISaveable  { void Save(); }
interface IPrintable { void Print(); }

// A class can satisfy as many interfaces as needed
class Document : ISaveable, IPrintable
{
    public string Content { get; set; } = "";

    public void Save()  => File.WriteAllText("doc.txt", Content);
    public void Print() => Console.WriteLine(Content);
}

// The same instance can be used as any of its interface types
Document doc  = new() { Content = "Hello" };
ISaveable  s  = doc;   // valid
IPrintable p  = doc;   // also valid — same object
```

### Default Interface Methods (C# 8+)
Default interface methods let you add new methods to an existing interface without breaking all existing implementations. This is useful for library authors who need to evolve an API.

```csharp
interface ILogger
{
    void LogError(string message);

    // New method added later — existing implementations don't need to change
    void LogWarning(string message) => LogError($"[WARNING] {message}");
    void LogInfo(string message)    => Console.WriteLine($"[INFO] {message}");
}

class FileLogger : ILogger
{
    // Only required to implement LogError
    public void LogError(string message) => File.AppendAllText("log.txt", message);
    // LogWarning and LogInfo use the defaults
}

// IMPORTANT: default methods are only accessible through the interface type
ILogger logger = new FileLogger();
logger.LogWarning("Disk space low"); // works — accessed through interface
// new FileLogger().LogWarning(...)  // COMPILE ERROR — not in FileLogger's public API
```

### Abstract Classes
```csharp
abstract class Shape
{
    // Concrete property — inherited by all subclasses
    public string Color { get; set; } = "Black";

    // Abstract method — subclasses MUST provide an implementation
    public abstract double Area();

    // Virtual method — subclasses CAN override but don't have to
    public virtual void Draw() =>
        Console.WriteLine($"Drawing a {Color} {GetType().Name}");

    // Concrete method — shared, not overridable (unless virtual/abstract)
    public void Resize(double factor) => Console.WriteLine($"Resizing by {factor}x");
}

class Square : Shape
{
    public double Side { get; }
    public Square(double side) => Side = side;

    // Must implement abstract member
    public override double Area() => Side * Side;

    // Optionally override virtual member
    public override void Draw() => Console.WriteLine($"Drawing a {Side}x{Side} square");
}

// Cannot instantiate abstract class directly
// Shape s = new Shape(); // COMPILE ERROR
Shape sq = new Square(4);
sq.Draw();
Console.WriteLine(sq.Area());
```

### Interface vs Abstract Class

| | Interface | Abstract Class |
|--|-----------|---------------|
| Multiple inheritance | Yes — a class can implement many | No — one base class only |
| State (fields) | No | Yes |
| Constructor | No | Yes |
| Default implementation | Yes (C# 8+) | Yes (concrete methods) |
| Access modifiers on members | All public (by default) | Any |
| Best for | "Can-do" capabilities | "Is-a" hierarchies |
| Example | `IDisposable`, `IEnumerable<T>`, `IComparable<T>` | `Stream`, `HttpClient`, `Control` |

```csharp
// Use interface when: cross-cutting capability, no shared state
interface IDisposable { void Dispose(); }
interface ICloneable  { object Clone(); }

// Use abstract class when: shared state + partial implementation
abstract class Repository<T>
{
    protected readonly DbContext _db;              // shared state

    protected Repository(DbContext db) => _db = db; // shared constructor

    public abstract Task<T?> FindByIdAsync(int id); // subclass must implement

    public async Task<List<T>> GetAllAsync()        // shared implementation
        => await _db.Set<T>().ToListAsync();
}
```

---

## Common Mistakes

- **Putting implementation logic in an interface (pre C# 8).** Before C# 8, interfaces could have no implementation. Default methods are a specific C# 8 feature — do not use them as a general substitute for abstract classes.
- **Confusing `abstract` with `virtual`.** `abstract` methods MUST be overridden. `virtual` methods CAN be overridden. Abstract methods have no body.
- **Inheriting from an abstract class AND implementing interfaces incorrectly.** The base class comes first in the list: `class Derived : BaseClass, IInterface1, IInterface2`.
- **Making interface members `public` explicitly.** Interface members are implicitly public. Writing `public void Foo()` in an interface compiles but is redundant (and some style guides flag it).
- **Forgetting that default interface methods are NOT inherited by class.** A default interface method is only accessible through an interface reference, not a concrete class reference.
- **Using abstract classes for everything.** This leads to deep inheritance hierarchies that are fragile. Prefer composing interfaces.

---

## Try It

1. Define `IAnimal` with `string Sound { get; }` and a default method `void Speak() => Console.WriteLine(Sound);`. Implement it on `Dog` and `Cat`.
2. Create `IExportable` with `ToCsv()` and a default `ToJson()` that wraps the CSV result. Implement on an `Order` class.
3. Create an abstract class `DataSource` with an abstract `Fetch()` method and a concrete `Validate()` method. Subclass it with `FileDataSource` and `ApiDataSource`.
4. Use the `is` keyword to check if a `Shape` reference is also an `IDrawable` before calling `Draw()`.
5. Challenge: design an `IPlugin` system where plugins can be loaded by interface only, and add a default `Version()` method that returns `"1.0.0"`.

---

## Summary

Interfaces define capabilities — what a type *can do* — and a class can implement as many as needed. Abstract classes define identity — what a type *is* — and carry shared state and partial logic. Default interface methods (C# 8+) allow interfaces to evolve without breaking existing implementations, but they are only accessible through an interface reference. Prefer interfaces for cross-cutting concerns and abstract classes for true hierarchies with shared behavior. In modern C#, the combination of interfaces and composition is almost always preferred over deep inheritance chains.
