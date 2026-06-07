// =============================================================================
// Module 13 - Lesson 06: Classes and OOP
// Covers class definition, constructors, properties, auto-properties,
// object initializers, static members, records, sealed classes,
// and a practical BankAccount example
// =============================================================================

// =============================================================================
// SECTION 1: Class Definition and Constructors
// =============================================================================

Console.WriteLine("=== Basic Class ===");

// Creating instances
var p1 = new Person("Alice", 30);
var p2 = new Person("Bob");          // uses optional age default
Console.WriteLine(p1);
Console.WriteLine(p2);

// Object initializer syntax — set properties after construction
var p3 = new Person("Charlie", 25) { City = "Seattle" };
Console.WriteLine(p3);

// =============================================================================
// SECTION 2: Properties
// =============================================================================

Console.WriteLine("\n=== Properties ===");

var product = new Product("Widget", 9.99m);
Console.WriteLine($"Name: {product.Name}, Price: {product.Price:C}");

product.Price = 12.99m;  // setter
Console.WriteLine($"New price: {product.Price:C}");

// init-only property — can only be set in object initializer or constructor
var config = new AppConfig { Host = "localhost", Port = 5432 };
// config.Host = "other"; // COMPILE ERROR — init only
Console.WriteLine($"Config: {config.Host}:{config.Port}");

// =============================================================================
// SECTION 3: Static Members
// =============================================================================

Console.WriteLine("\n=== Static Members ===");

// Static members belong to the TYPE, not an instance
Console.WriteLine($"Person count: {Person.Count}");
var p4 = new Person("Diana", 28);
Console.WriteLine($"Person count: {Person.Count}");

// Static factory method
var admin = Person.CreateAdmin("Eve");
Console.WriteLine(admin);

// =============================================================================
// SECTION 4: Records — Immutable Data Classes
// =============================================================================

Console.WriteLine("\n=== Records ===");

// Positional record — compiler generates constructor, properties, Equals, GetHashCode, ToString
record Point(double X, double Y);
record Color(byte R, byte G, byte B);

var origin = new Point(0, 0);
var pt     = new Point(3, 4);

// Value-based equality — unlike classes, two records with the same data are Equal
var pt2 = new Point(3, 4);
Console.WriteLine($"pt == pt2: {pt == pt2}");   // True (value equality)

// Non-destructive mutation with 'with'
var pt3 = pt with { Y = 0 };  // new Point with X=3, Y=0
Console.WriteLine($"pt3: {pt3}");

// Deconstruction
var (x, y) = pt;
Console.WriteLine($"Deconstructed: x={x}, y={y}");

// Record class (explicit — same as record above, reference type)
record class Temperature(double Celsius)
{
    public double Fahrenheit => Celsius * 9 / 5 + 32;
    public override string ToString() => $"{Celsius}°C / {Fahrenheit:F1}°F";
}

// Record struct (C# 10) — value type record
record struct Size(int Width, int Height);

var temp = new Temperature(100);
Console.WriteLine(temp);   // 100°C / 212.0°F

// =============================================================================
// SECTION 5: Sealed Classes
// =============================================================================

Console.WriteLine("\n=== Sealed Classes ===");

// sealed prevents inheritance — use when a class is a final implementation
// All records are implicitly sealed (cannot be inherited from)
var result = new HttpResult(200, "OK");
Console.WriteLine(result);

// =============================================================================
// SECTION 6: BankAccount — Encapsulation Example
// =============================================================================

Console.WriteLine("\n=== BankAccount Example ===");

var account = new BankAccount("ACC-001", "Alice Smith", 1000m);
Console.WriteLine(account);

account.Deposit(500m);
Console.WriteLine($"After deposit: {account.Balance:C}");

account.Withdraw(200m);
Console.WriteLine($"After withdrawal: {account.Balance:C}");

try
{
    account.Withdraw(5000m);  // should throw
}
catch (InvalidOperationException ex)
{
    Console.WriteLine($"Error: {ex.Message}");
}

// Print the full transaction history
Console.WriteLine("\nTransaction History:");
foreach (var tx in account.GetTransactions())
    Console.WriteLine($"  {tx}");

// =============================================================================
// CLASS DEFINITIONS
// =============================================================================

// --- Person ---
class Person
{
    // Static field — shared by all instances
    private static int _count = 0;
    public static int Count => _count;

    // Backing field (private) — direct field for internal use
    private string _name;

    // Auto-implemented properties (compiler generates the backing field)
    public int Age { get; private set; }  // settable only inside this class

    // Property with custom getter
    public string Name
    {
        get => _name;
        set
        {
            if (string.IsNullOrWhiteSpace(value))
                throw new ArgumentException("Name cannot be empty.");
            _name = value;
        }
    }

    // Optional property set externally
    public string City { get; set; } = "Unknown";

    // Primary constructor (C# 12 style could use primary constructors,
    // but shown with traditional syntax for clarity)
    public Person(string name, int age = 0)
    {
        _name = "";     // initialize backing field before property validation
        Name  = name;   // calls the setter (validates)
        Age   = age;
        _count++;
    }

    // Static factory method — named constructor
    public static Person CreateAdmin(string name)
    {
        var p = new Person(name) { City = "HQ" };
        return p;
    }

    public override string ToString() => $"Person({Name}, age {Age}, city {City})";
}

// --- Product ---
class Product
{
    // Auto-property with init-only name
    public string Name { get; init; }

    // Property with validation in setter
    private decimal _price;
    public decimal Price
    {
        get => _price;
        set
        {
            if (value < 0)
                throw new ArgumentOutOfRangeException(nameof(value), "Price cannot be negative.");
            _price = value;
        }
    }

    public Product(string name, decimal price)
    {
        Name  = name;
        Price = price;
    }
}

// --- AppConfig — init-only properties ---
class AppConfig
{
    public string Host { get; init; } = "localhost";
    public int    Port { get; init; } = 80;
}

// --- Sealed class ---
sealed class HttpResult
{
    public int    StatusCode { get; }
    public string StatusText { get; }

    public HttpResult(int statusCode, string statusText)
    {
        StatusCode = statusCode;
        StatusText = statusText;
    }

    public override string ToString() => $"HTTP {StatusCode} {StatusText}";
}

// --- BankAccount — full encapsulation example ---
class BankAccount
{
    // Immutable identity — set in constructor only
    public string AccountNumber { get; }
    public string OwnerName     { get; }

    // Balance is read-only externally but modified through methods
    public decimal Balance { get; private set; }

    // Encapsulated transaction history — external code gets a read-only view
    private readonly List<string> _transactions = new();
    public IReadOnlyList<string> GetTransactions() => _transactions.AsReadOnly();

    // Constructor validates initial state
    public BankAccount(string accountNumber, string ownerName, decimal initialBalance = 0m)
    {
        if (string.IsNullOrWhiteSpace(accountNumber))
            throw new ArgumentException("Account number cannot be empty.");
        if (string.IsNullOrWhiteSpace(ownerName))
            throw new ArgumentException("Owner name cannot be empty.");
        if (initialBalance < 0)
            throw new ArgumentOutOfRangeException(nameof(initialBalance), "Initial balance cannot be negative.");

        AccountNumber = accountNumber;
        OwnerName     = ownerName;
        Balance       = initialBalance;

        Record($"Account opened with initial balance {initialBalance:C}");
    }

    // Public methods are the only way to change Balance — this is encapsulation
    public void Deposit(decimal amount)
    {
        if (amount <= 0)
            throw new ArgumentOutOfRangeException(nameof(amount), "Deposit amount must be positive.");

        Balance += amount;
        Record($"Deposited {amount:C} — new balance {Balance:C}");
    }

    public void Withdraw(decimal amount)
    {
        if (amount <= 0)
            throw new ArgumentOutOfRangeException(nameof(amount), "Withdrawal amount must be positive.");
        if (amount > Balance)
            throw new InvalidOperationException($"Insufficient funds. Requested {amount:C}, available {Balance:C}.");

        Balance -= amount;
        Record($"Withdrew  {amount:C} — new balance {Balance:C}");
    }

    // Private helper — not exposed to external code
    private void Record(string description)
    {
        string entry = $"[{DateTime.UtcNow:yyyy-MM-dd HH:mm:ss}] {description}";
        _transactions.Add(entry);
    }

    public override string ToString() =>
        $"BankAccount({AccountNumber}, Owner: {OwnerName}, Balance: {Balance:C})";
}

// =============================================================================
// Exercise:
// 1. Add an 'Interest' method to BankAccount that applies a percentage interest
//    to the balance and records the transaction.
// 2. Create an 'Employee' record with Name, Department, and Salary.
//    Use 'with' to create a version of the employee with a raise.
// 3. Add a static method to Person that returns the total count of Person
//    instances created, and test it by creating several instances.
// 4. Create a sealed class 'ImmutablePoint' with X and Y properties (init-only).
//    Prove you cannot subclass it.
// 5. Challenge: implement a 'SavingsAccount' that inherits from BankAccount
//    and adds a minimum balance rule. Override Withdraw to enforce it.
// =============================================================================
