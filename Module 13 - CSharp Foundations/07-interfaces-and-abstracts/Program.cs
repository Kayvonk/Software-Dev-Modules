// =============================================================================
// Module 13 - Lesson 07: Interfaces and Abstract Classes
// Covers interface definition, implementing multiple interfaces,
// default interface methods (C# 8+), abstract classes,
// and the practical difference between the two
// =============================================================================

// =============================================================================
// SECTION 1: Interfaces — defining a contract
// An interface is a contract: any type that implements it guarantees
// those members exist. Interfaces contain no implementation (by default)
// and no state.
// =============================================================================

Console.WriteLine("=== IShape Interface ===");

// Using the interface type — polymorphism
IShape circle    = new Circle(5);
IShape rectangle = new Rectangle(4, 6);
IShape triangle  = new Triangle(3, 4, 5);

IShape[] shapes = { circle, rectangle, triangle };
foreach (IShape shape in shapes)
{
    Console.WriteLine($"{shape.Name,-12} Area: {shape.Area(),7:F2}  Perimeter: {shape.Perimeter(),7:F2}");
}

// Total area using the interface — no knowledge of concrete types needed
double totalArea = shapes.Sum(s => s.Area());
Console.WriteLine($"\nTotal area: {totalArea:F2}");

// =============================================================================
// SECTION 2: Implementing Multiple Interfaces
// A class can implement as many interfaces as needed.
// This is C#'s answer to multiple inheritance — behavior without state conflicts.
// =============================================================================

Console.WriteLine("\n=== Multiple Interface Implementation ===");

var logger  = new ConsoleLogger();
var printer = new ReportPrinter(logger);

// printer satisfies BOTH IPrintable AND ILoggable interfaces
IPrintable  p = printer;
ILoggable   l = printer;

p.Print("Hello from interface!");
l.Log("Something logged via ILoggable reference");

// Same object, two different interface references
Console.WriteLine($"Same object: {object.ReferenceEquals(printer, printer)}");

// =============================================================================
// SECTION 3: Default Interface Methods (C# 8+)
// Interfaces can now provide a default implementation of a method.
// Implementing classes can override it, but don't have to.
// This enables adding new methods to an interface without breaking
// all existing implementations.
// =============================================================================

Console.WriteLine("\n=== Default Interface Methods ===");

ISerializer jsonSerializer = new JsonSerializer();
ISerializer xmlSerializer  = new XmlSerializer();

// Both use the default Serialize wrapper
string json = jsonSerializer.Serialize(new { Name = "Alice", Age = 30 });
string xml  = xmlSerializer.Serialize(new { Name = "Bob",   Age = 25 });

Console.WriteLine($"JSON: {json}");
Console.WriteLine($"XML:  {xml}");

// Calling the default method that was not overridden
Console.WriteLine($"Supports JSON: {jsonSerializer.SupportsFormat("json")}");
Console.WriteLine($"Supports XML:  {xmlSerializer.SupportsFormat("xml")}");

// =============================================================================
// SECTION 4: Abstract Classes
// An abstract class provides a partial implementation.
// It can have constructors, fields, non-abstract methods, and abstract methods.
// A class can only inherit one abstract class (single inheritance).
// =============================================================================

Console.WriteLine("\n=== Abstract Classes ===");

Animal dog  = new Dog("Rex");
Animal cat  = new Cat("Whiskers");

Animal[] animals = { dog, cat };
foreach (Animal animal in animals)
{
    Console.Write($"{animal.Name,-10} says: ");
    animal.Speak();        // each subclass provides its own implementation
    animal.Sleep();        // shared implementation from the abstract class
}

// =============================================================================
// SECTION 5: Interface vs Abstract Class — summary comparison
// =============================================================================

Console.WriteLine("\n=== Interface vs Abstract Class Comparison ===");

// Both can define a contract.
// The key differences:
// 1. A class can implement MANY interfaces but inherit only ONE abstract class.
// 2. Abstract classes can have state (fields, constructors).
// 3. Interfaces (pre C# 8) cannot have any implementation.
// 4. Use interfaces for "can-do" abilities (IDisposable, IComparable).
// 5. Use abstract classes for "is-a" hierarchies with shared state/logic.

// Example of combining both:
// Employee is-a Person (abstract class) AND can-do IExportable (interface)
var emp = new Employee("Alice", "Engineering", 95_000m);
emp.Introduce();
IExportable exportable = emp;
Console.WriteLine(exportable.ToCsv());

// =============================================================================
// INTERFACE DEFINITIONS
// =============================================================================

// IShape — the primary interface for this lesson
interface IShape
{
    string Name    { get; }          // property contract
    double Area();                   // method contract
    double Perimeter();              // method contract

    // C# 8+ default interface method — implementing classes can override this
    // but don't have to. Useful for extending interfaces without breaking
    // existing implementations.
    bool IsValid() => Area() > 0;   // default implementation
}

// Marker interfaces — no members, used to tag a type
interface IPrintable
{
    void Print(string content);
}

interface ILoggable
{
    void Log(string message);
}

// Interface with a default method
interface ISerializer
{
    // Abstract method — must be implemented
    string SerializeCore(object data);

    // Default method — provides default behavior, can be overridden
    string Serialize(object data)
    {
        Console.WriteLine($"  [{GetType().Name}] Starting serialization...");
        string result = SerializeCore(data);
        Console.WriteLine($"  [{GetType().Name}] Serialization complete.");
        return result;
    }

    // Default method with a meaningful default return
    bool SupportsFormat(string format) => false;
}

interface IExportable
{
    string ToCsv();
    string ToJson() => $"{{\"data\": \"{ToCsv()}\"}}"; // default JSON wrapper
}

// =============================================================================
// CONCRETE IMPLEMENTATIONS
// =============================================================================

// Circle — implements IShape
class Circle(double radius) : IShape
{
    public string Name     => "Circle";
    public double Radius   => radius;

    public double Area()      => Math.PI * radius * radius;
    public double Perimeter() => 2 * Math.PI * radius;
    // IsValid() uses the default implementation from IShape — no override needed
}

// Rectangle — implements IShape
class Rectangle(double width, double height) : IShape
{
    public string Name   => "Rectangle";
    public double Width  => width;
    public double Height => height;

    public double Area()      => width * height;
    public double Perimeter() => 2 * (width + height);
}

// Triangle — implements IShape AND overrides the default IsValid
class Triangle(double a, double b, double c) : IShape
{
    public string Name => "Triangle";

    public double Area()
    {
        double s = (a + b + c) / 2;             // semi-perimeter
        return Math.Sqrt(s * (s-a) * (s-b) * (s-c)); // Heron's formula
    }

    public double Perimeter() => a + b + c;

    // Override the default interface method
    public bool IsValid() =>
        a > 0 && b > 0 && c > 0 &&
        a + b > c && b + c > a && a + c > b;    // triangle inequality
}

// ConsoleLogger — implements ILoggable
class ConsoleLogger : ILoggable
{
    public void Log(string message) =>
        Console.WriteLine($"  [LOG] {message}");
}

// ReportPrinter — implements BOTH IPrintable and ILoggable
class ReportPrinter : IPrintable, ILoggable
{
    private readonly ILoggable _logger;

    public ReportPrinter(ILoggable logger) => _logger = logger;

    public void Print(string content)
    {
        Console.WriteLine($"  [PRINT] {content}");
        _logger.Log($"Printed: {content}");
    }

    public void Log(string message) =>
        Console.WriteLine($"  [REPORT LOG] {message}");
}

// JsonSerializer — implements ISerializer, overrides SupportsFormat
class JsonSerializer : ISerializer
{
    public string SerializeCore(object data) =>
        System.Text.Json.JsonSerializer.Serialize(data);

    public bool SupportsFormat(string format) =>
        format.Equals("json", StringComparison.OrdinalIgnoreCase);
}

// XmlSerializer — implements ISerializer with default Serialize behavior
class XmlSerializer : ISerializer
{
    public string SerializeCore(object data) =>
        $"<object>{data}</object>"; // simplified for demo

    public bool SupportsFormat(string format) =>
        format.Equals("xml", StringComparison.OrdinalIgnoreCase);
}

// =============================================================================
// ABSTRACT CLASS HIERARCHY
// =============================================================================

// Abstract class — cannot be instantiated directly
abstract class Animal
{
    // Concrete property — shared by all subclasses
    public string Name { get; }

    // Constructor — abstract classes CAN have constructors
    protected Animal(string name)
    {
        Name = name;
    }

    // Abstract method — subclasses MUST implement this
    public abstract void Speak();

    // Concrete method — shared by all subclasses
    public void Sleep() => Console.WriteLine($"  {Name} is sleeping... Zzzz");

    // Virtual method — subclasses CAN override this
    public virtual void Eat() => Console.WriteLine($"  {Name} is eating.");
}

class Dog(string name) : Animal(name)
{
    public override void Speak() => Console.WriteLine($"Woof! I'm {Name}!");
    public override void Eat()   => Console.WriteLine($"  {Name} eats kibble.");
}

class Cat(string name) : Animal(name)
{
    public override void Speak() => Console.WriteLine($"Meow. I'm {Name}.");
    // Does not override Eat — uses the base class implementation
}

// Combining interface and abstract class
abstract class Person
{
    public string Name { get; }
    protected Person(string name) => Name = name;

    public abstract void Introduce();
}

class Employee : Person, IExportable
{
    public string  Department { get; }
    public decimal Salary     { get; }

    public Employee(string name, string department, decimal salary)
        : base(name)
    {
        Department = department;
        Salary     = salary;
    }

    public override void Introduce() =>
        Console.WriteLine($"  Hi, I'm {Name} from {Department}. Salary: {Salary:C}");

    public string ToCsv() => $"{Name},{Department},{Salary}";
    // ToJson() uses the default implementation from IExportable
}

// =============================================================================
// Exercise:
// 1. Add a new interface IResizable to IShape with a void Scale(double factor) method.
//    Implement it on Circle and Rectangle.
// 2. Create an interface IComparable<T> (or use the built-in one) on Triangle
//    to allow triangles to be sorted by area.
// 3. Add a new method ToMarkdown() to IExportable as a default interface method
//    that returns a Markdown-formatted table row.
// 4. Create an abstract class Vehicle with abstract Speed property and
//    concrete Describe() method. Subclass it with Car and Bicycle.
// 5. Challenge: create an interface IPlugin with a default method
//    string Version() => "1.0". Create two plugin classes.
//    Call Version() through the interface — notice the default applies
//    only when accessed through the interface reference.
// =============================================================================
