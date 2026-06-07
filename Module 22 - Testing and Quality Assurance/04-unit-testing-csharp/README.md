# Unit Testing in C# with xUnit

## What You'll Learn
- xUnit basics: [Fact] and [Theory] with [InlineData]
- The Arrange-Act-Assert pattern in C#
- Testing exceptions with Assert.Throws
- Parameterized tests with [MemberData] for complex data
- Running tests with `dotnet test` and collecting coverage
- xUnit vs NUnit vs MSTest

---

## Explanation

xUnit is the modern standard for C# unit testing. It is the framework used by ASP.NET Core itself and by most .NET open-source projects. It was written by the original creator of NUnit and was designed to fix NUnit's design mistakes.

---

## Key Concepts

### Running Tests

```bash
# Restore packages first:
dotnet restore

# Run all tests:
dotnet test

# Run with verbose output:
dotnet test --verbosity normal

# Run tests whose name contains "Calculator":
dotnet test --filter "Calculator"

# Run tests in a specific class:
dotnet test --filter "FullyQualifiedName~CalculatorTests"

# Collect code coverage (requires coverlet):
dotnet test --collect:"XPlat Code Coverage"

# Generate HTML coverage report (requires reportgenerator tool):
dotnet tool install -g dotnet-reportgenerator-globaltool
reportgenerator -reports:"**/coverage.cobertura.xml" -targetdir:coveragereport
```

### Project Setup

```bash
# Create a new xUnit test project from scratch:
dotnet new xunit -n MyProject.Tests
cd MyProject.Tests
dotnet add package xunit
dotnet add package Microsoft.NET.Test.Sdk
dotnet test  # run the sample test that was generated
```

If your tests and your production code are in separate projects (recommended):
```bash
# Add a reference to the project being tested:
dotnet add reference ../MyProject/MyProject.csproj
```

---

### [Fact] — a Single Test Case

```csharp
[Fact]
public void Add_TwoPositives_ReturnsSum()
{
    // Arrange
    var calc = new Calculator();

    // Act
    double result = calc.Add(2, 3);

    // Assert
    Assert.Equal(5, result);
}
```

The test method must be `public void` (or `public async Task` for async tests). xUnit creates a new instance of the test class for each test method — this ensures tests are isolated even if they share field-level state.

### [Theory] + [InlineData] — Parameterized Tests

```csharp
[Theory]
[InlineData(1, 2, 3)]
[InlineData(-1, -1, -2)]
[InlineData(0, 0, 0)]
public void Add_VariousInputs_ReturnsSum(double a, double b, double expected)
{
    Assert.Equal(expected, new Calculator().Add(a, b), precision: 10);
}
```

xUnit generates one test case per `[InlineData]` row. Each appears separately in test output. `[InlineData]` only works for values that can be compile-time constants (literals). For complex objects, use `[MemberData]`.

### [MemberData] — Parameterized with Complex Data

```csharp
// Provide test data as a static property
public static IEnumerable<object[]> TransferAmounts =>
    new[]
    {
        new object[] { 100.0, 30.0, 70.0, 30.0 },
        new object[] { 100.0, 100.0, 0.0, 100.0 },
    };

[Theory]
[MemberData(nameof(TransferAmounts))]
public void Transfer_VariousAmounts_Correct(
    double initial, double amount, double srcAfter, double dstAfter)
{
    // ...
}
```

### Asserting Exceptions

```csharp
// Assert the exception type
Assert.Throws<DivideByZeroException>(() => calc.Divide(10, 0));

// Capture and inspect the exception
var ex = Assert.Throws<InsufficientFundsException>(
    () => account.Withdraw(200));
Assert.Equal(200, ex.AttemptedAmount);
Assert.Contains("Insufficient", ex.Message);

// For async code:
await Assert.ThrowsAsync<HttpRequestException>(
    () => client.GetAsync("https://invalid-url"));
```

### Common Assert Methods

| Method | Use for |
|--------|---------|
| `Assert.Equal(expected, actual)` | Value equality |
| `Assert.Equal(expected, actual, precision: 10)` | Floating-point equality |
| `Assert.NotEqual(a, b)` | Values differ |
| `Assert.True(condition)` | Condition is true |
| `Assert.False(condition)` | Condition is false |
| `Assert.Null(obj)` | Object is null |
| `Assert.NotNull(obj)` | Object is not null |
| `Assert.Throws<T>(action)` | Action throws T |
| `Assert.Contains(expected, collection)` | Collection contains item |
| `Assert.Empty(collection)` | Collection is empty |
| `Assert.IsType<T>(obj)` | Object is of type T |
| `Assert.Same(expected, actual)` | Same reference (reference equality) |

---

### xUnit vs NUnit vs MSTest

| Feature | xUnit | NUnit | MSTest |
|---------|-------|-------|--------|
| **Created by** | Original NUnit authors (2007) | 2002 | Microsoft |
| **Used by** | ASP.NET Core, .NET runtime | Very widespread | Legacy Microsoft projects |
| **Single test** | `[Fact]` | `[Test]` | `[TestMethod]` |
| **Parameterized** | `[Theory] + [InlineData]` | `[TestCase]` | `[DataTestMethod] + [DataRow]` |
| **Setup/Teardown** | Constructor / `IDisposable.Dispose()` | `[SetUp]` / `[TearDown]` | `[TestInitialize]` / `[TestCleanup]` |
| **Test isolation** | New class instance per test | Shared instance | Shared instance |
| **Recommended** | Yes — modern, clean | Yes — feature-rich | Only for legacy projects |

**xUnit's key design choice:** a new instance of the test class is created for every test method. This means you cannot accidentally share state between tests through fields. NUnit and MSTest use a single instance per class, which can lead to subtle test order dependencies.

**xUnit's setup/teardown:** instead of `[SetUp]`, put setup code in the constructor. Instead of `[TearDown]`, implement `IDisposable`:
```csharp
public class DatabaseTests : IDisposable
{
    private readonly TestDatabase _db;

    public DatabaseTests()
    {
        _db = new TestDatabase();  // setup
        _db.Seed();
    }

    [Fact]
    public void Test1() { /* uses _db */ }

    public void Dispose()
    {
        _db.Cleanup();  // teardown — runs after every test
    }
}
```

**Shared fixtures across tests:** implement `IClassFixture<T>` when setup is expensive and you want to share it:
```csharp
public class IntegrationTests : IClassFixture<WebApplicationFactory<Program>>
{
    private readonly HttpClient _client;

    public IntegrationTests(WebApplicationFactory<Program> factory)
    {
        _client = factory.CreateClient();  // shared — created once for the class
    }

    [Fact]
    public async Task GetUser_ReturnsOk() { ... }
}
```

---

## Try It

1. Run the tests: `dotnet test --verbosity normal`
2. Add a `StringHelper.ToTitleCase(string s)` method. Write 4 test cases covering: empty string, single word, multiple words, already capitalised.
3. Add a `[Theory]` test for `BankAccount.Deposit` with 5 different amounts and expected balances.
4. Run with coverage: `dotnet test --collect:"XPlat Code Coverage"`. Open the `.xml` report and find any untested lines.
5. Convert `CalculatorTests` from xUnit to NUnit syntax (just for learning — create a separate file). Notice what `[Fact]` → `[Test]` and `[Theory]+[InlineData]` → `[TestCase]` look like.

---

## Summary

| Concept | xUnit syntax |
|---------|-------------|
| Single test | `[Fact]` |
| Parameterized test | `[Theory] + [InlineData(...)]` |
| Complex test data | `[Theory] + [MemberData(nameof(...))]` |
| Setup per test | Constructor |
| Teardown per test | `IDisposable.Dispose()` |
| Shared fixture | `IClassFixture<T>` |
| Assert equality | `Assert.Equal(expected, actual)` |
| Assert exception | `Assert.Throws<T>(() => ...)` |
| Run tests | `dotnet test` |
| Coverage | `dotnet test --collect:"XPlat Code Coverage"` |
