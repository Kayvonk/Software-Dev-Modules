# LINQ — Language Integrated Query

## What You'll Learn
- What LINQ is and why it is one of C#'s killer features
- Query syntax vs method (fluent) syntax — when to use each
- Core operators: `Where`, `Select`, `OrderBy`, `GroupBy`
- Aggregation: `Count`, `Sum`, `Average`, `Min`, `Max`
- Element operators: `First`, `FirstOrDefault`, `Any`, `All`
- Flattening nested collections with `SelectMany`
- Joining collections with `join`
- Deferred execution — LINQ queries are lazy

---

## Explanation

LINQ (Language Integrated Query) is the ability to write SQL-like queries directly in C# against any collection that implements `IEnumerable<T>` or `IQueryable<T>`. The same syntax works for in-memory lists, arrays, XML documents, and database queries via Entity Framework.

LINQ is arguably C#'s most distinctive and powerful feature. Developers coming from Java or Python are often amazed by how concise data transformation code becomes with LINQ.

---

## Key Concepts

### Query Syntax vs Method Syntax
```csharp
var numbers = new[] { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 };

// Query syntax — reads like SQL
var evenQuery =
    from n in numbers
    where n % 2 == 0
    orderby n descending
    select n * n;

// Method (fluent) syntax — chains lambda expressions
var evenMethod = numbers
    .Where(n => n % 2 == 0)
    .OrderByDescending(n => n)
    .Select(n => n * n);

// Both produce identical results: 100, 64, 36, 16, 4
```

Use **query syntax** when the query involves `join` or `group by` — it's much cleaner.
Use **method syntax** for simple filtering, projection, and aggregation — it's more concise.

### Where — Filtering
```csharp
var adults = people.Where(p => p.Age >= 18);

// Multiple conditions
var senior = people.Where(p => p.Age >= 65 && p.IsRetired);
```

### Select — Projection
```csharp
// Project to a different shape
var names = people.Select(p => p.Name);

// Project to anonymous type
var summaries = people.Select(p => new
{
    p.Name,
    p.Age,
    AgeGroup = p.Age < 30 ? "Young" : "Senior"
});

// Select with index
var indexed = people.Select((p, i) => $"{i + 1}. {p.Name}");
```

### OrderBy and ThenBy
```csharp
var sorted = people
    .OrderBy(p => p.LastName)
    .ThenBy(p => p.FirstName)
    .ThenByDescending(p => p.Age);
```

### GroupBy
```csharp
var byDept = employees.GroupBy(e => e.Department);

foreach (var group in byDept)
{
    Console.WriteLine($"Department: {group.Key}");
    foreach (var emp in group)
        Console.WriteLine($"  {emp.Name}");
}

// GroupBy with aggregation
var deptStats = employees
    .GroupBy(e => e.Department)
    .Select(g => new
    {
        Department = g.Key,
        Count      = g.Count(),
        AvgSalary  = g.Average(e => e.Salary)
    });
```

### Aggregation
```csharp
var numbers = new[] { 1, 2, 3, 4, 5 };

int   count   = numbers.Count();           // 5
int   sum     = numbers.Sum();             // 15
double avg    = numbers.Average();         // 3.0
int   min     = numbers.Min();             // 1
int   max     = numbers.Max();             // 5

// With a predicate
int evenCount = numbers.Count(n => n % 2 == 0); // 2

// Custom aggregation with Aggregate (like reduce)
int product = numbers.Aggregate(1, (acc, n) => acc * n); // 120
```

### Element Operators
```csharp
var items = new[] { 3, 1, 4, 1, 5, 9 };

int  first        = items.First();                    // 3 (or exception if empty)
int  firstEven    = items.First(n => n % 2 == 0);    // 4
int  last         = items.Last();                     // 9
int? firstBig     = items.FirstOrDefault(n => n > 100); // null (no exception)

// Single — throws if more than one match or no match
int theNine = items.Single(n => n == 9);

// Any / All
bool hasNine   = items.Any(n => n == 9);     // true
bool allSmall  = items.All(n => n < 10);     // true
bool hasHundred = items.Any(n => n > 100);   // false

// Distinct, Skip, Take
var unique = items.Distinct();              // 3,1,4,5,9
var page   = items.Skip(2).Take(3);        // 4,1,5
```

### SelectMany — Flatten
```csharp
var orders = new List<Order>
{
    new Order { Items = new[] { "Apple", "Banana" } },
    new Order { Items = new[] { "Cherry" } },
    new Order { Items = new[] { "Date", "Elderberry", "Fig" } }
};

// Flatten all items into one sequence
IEnumerable<string> allItems = orders.SelectMany(o => o.Items);
// "Apple", "Banana", "Cherry", "Date", "Elderberry", "Fig"

// SelectMany with result selector — include parent info
var details = orders.SelectMany(
    o => o.Items,
    (order, item) => new { order.Id, Item = item });
```

### Joining
```csharp
var employees = new[] { new { Id=1, Name="Alice", DeptId=10 } };
var departments = new[] { new { Id=10, Name="Engineering" } };

// Inner join
var joined =
    from e in employees
    join d in departments on e.DeptId equals d.Id
    select new { e.Name, Department = d.Name };
```

### Deferred Execution
```csharp
var list = new List<int> { 1, 2, 3 };

// Query defined — NOT executed yet
var query = list.Where(n => n > 1);

list.Add(4);  // add AFTER defining query

// NOW the query runs — 4 is included!
foreach (int n in query)
    Console.Write(n); // 2, 3, 4

// Force immediate execution with ToList/ToArray/ToDictionary
var snapshot = list.Where(n => n > 1).ToList();
list.Add(5);
// snapshot still has only 2,3,4 — it was materialized before Add(5)
```

---

## Common Mistakes

- **Calling `.Count()` on a LINQ query instead of `.Count` on a List.** Both work, but if you have a `List<T>`, use `.Count` (property) not `.Count()` (LINQ extension method) — it's O(1) vs O(n).
- **Forgetting deferred execution.** If a collection changes between query definition and iteration, the query sees the new data. Call `.ToList()` to take a snapshot.
- **Using `First()` when the sequence might be empty.** `First()` throws. Use `FirstOrDefault()` and check for null.
- **Using `Single()` when there might be duplicates.** `Single()` throws if more than one element matches. Use `First()` if you only care about getting one result.
- **Performing N+1 queries with EF Core LINQ.** In database LINQ (EF Core), each `.ToList()` or iteration triggers a SQL query. Use `.Include()` and eager loading.
- **Chaining methods after `ToList()`unnecessarily.** Once you call `ToList()`, you're back to operating on a `List<T>`. Subsequent LINQ operators still work but miss the chance for query optimization (e.g., in EF Core, everything after `ToList()` runs in memory).

---

## Try It

1. Given a list of integers, use LINQ to find all prime numbers in the list.
2. Group a list of words by their length and print each group.
3. Given a list of `Order` objects with a list of `LineItem` each, use `SelectMany` to get all line items across all orders, then filter to items costing more than $50.
4. Join two lists: `Products` (Id, Name, Price) and `OrderLines` (ProductId, Quantity). Project to `(Name, Quantity, Total)` where Total = Price * Quantity.
5. Challenge: write a LINQ query that finds the top 3 most frequent words in a string, excluding common stop words ("the", "a", "in", "of", etc.).

---

## Summary

LINQ is SQL for in-memory collections (and databases, via providers like Entity Framework). It offers two syntaxes — query and method — that produce identical code. Core operators (`Where`, `Select`, `OrderBy`, `GroupBy`) cover the vast majority of data transformation needs. Aggregation operators (`Count`, `Sum`, `Average`) turn a sequence into a scalar. `SelectMany` flattens nested collections. LINQ uses deferred execution — queries run when iterated, not when defined. Use `.ToList()`, `.ToArray()`, or `.ToDictionary()` to force immediate execution and materialize the results.
