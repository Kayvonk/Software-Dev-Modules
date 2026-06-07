# Classes and Objects

## What You'll Learn
- How to define a class with member variables and member functions
- Constructors, destructors, and member initializer lists
- Encapsulation: why private data with public methods matters
- The difference between stack-allocated and heap-allocated objects
- `const` methods and `const` objects
- Static member variables shared across all instances

## Explanation

A class is a blueprint for creating objects. Think of it like an architect's floor plan: the plan describes every room (member variable) and every activity that can happen there (member function). The plan itself takes no space — it's just a description. An *object* is a real house built from that plan. You can build many houses from one plan, and each has its own state (paint color, furniture), but they all share the same structure and the same possible activities.

The most important idea behind classes is *encapsulation*: the class hides its internal data (`private`) and only exposes a controlled interface (`public`). A `BankAccount` with a private `m_balance` field ensures that external code can't set the balance to -$1,000,000 directly — it must go through `withdraw()`, which validates the amount. This is how you build systems where the parts can be trusted to enforce their own rules.

Constructors and destructors are the lifecycle managers of a class. The constructor runs automatically the moment an object is created; the destructor runs automatically when the object is destroyed (goes out of scope for stack objects, or `delete` is called for heap objects). This automatic lifecycle management is the foundation of RAII (Resource Acquisition Is Initialization) — one of C++'s most powerful patterns for safe resource management.

## Key Concepts

```cpp
class BankAccount {
    // private by default in class (public by default in struct)
    string m_owner;
    double m_balance;

public:
    // Constructor — runs when object is created
    BankAccount(const string &owner, double balance)
        : m_owner(owner), m_balance(balance)  // member initializer list
    {}

    // Destructor — runs when object is destroyed
    ~BankAccount() {
        cout << "Account closed.\n";
    }

    // const method — does not modify the object
    double get_balance() const { return m_balance; }

    // non-const method — can modify the object
    void deposit(double amount) { m_balance += amount; }
};
```

```cpp
/* Creating objects */
BankAccount a("Alice", 1000.0);  // stack — auto destroyed at end of scope
BankAccount *b = new BankAccount("Bob", 500.0);  // heap — manual delete
b->deposit(100.0);   // arrow -> for pointer; dot . for non-pointer
delete b;            // destructor called, memory freed
```

```cpp
/* const object — can only call const methods */
const BankAccount acct("ReadOnly", 999.0);
acct.get_balance();   // OK — const method
// acct.deposit(50);  // COMPILE ERROR — deposit() is not const
```

```cpp
/* Static member — shared by ALL instances */
class Counter {
    static int s_count;  // declared inside class
public:
    Counter() { s_count++; }
    static int get_count() { return s_count; }
};
int Counter::s_count = 0;  // defined outside class
```

## Common Mistakes

**Mistake 1: Forgetting the member initializer list — using assignment in the body instead**
Using assignment (`m_name = name;`) in the constructor body is worse than the initializer list. The member is first default-constructed, then reassigned. For non-trivial types like `std::string`, this is wasteful. For `const` members and reference members, it's impossible — they *must* be initialized in the list.

```cpp
// WORSE: default-construct then assign
BankAccount(const string &name) {
    m_name = name;  // string default-constructed first, then assigned
}

// BETTER: initialize directly in the list
BankAccount(const string &name) : m_name(name) {}
```

**Mistake 2: Forgetting `const` on getter methods**
A method that doesn't modify the object should be marked `const`. Without it, you can't call the getter on a `const` object, which is very limiting.

```cpp
class Box {
    int m_size;
public:
    int get_size()       { return m_size; }   // not const — limited
    int get_size() const { return m_size; }   // const — works everywhere
};

const Box b(5);
b.get_size();  // ERROR if not const method; OK if const method
```

**Mistake 3: `delete`-ing without matching `new` (or forgetting `delete`)**
Every `new` must have exactly one `delete`. Forgetting `delete` leaks memory. Deleting the same pointer twice is undefined behavior.

```cpp
BankAccount *p = new BankAccount("Test", 0);
// ... forgot delete p; — MEMORY LEAK
```

## Try It

1. Add a `transfer(BankAccount &target, double amount)` method to `BankAccount`. It should withdraw from `this` and deposit into `target`, returning `false` if insufficient funds.

2. Create a `Temperature` class storing degrees Celsius. Add `to_fahrenheit()` and `to_kelvin()` const methods. Add a static factory method `from_fahrenheit(double f)` that returns a `Temperature` object.

3. Add a history feature to `BankAccount`: store up to 10 transaction strings in a `vector<string>`. Update `deposit()` and `withdraw()` to log entries. Add `print_history() const`.

## Summary

Classes bundle data (private member variables) and behavior (public member functions) into a single unit. Constructors initialize objects; destructors clean up. The member initializer list is the preferred way to initialize members. Mark getter methods `const` so they work on const objects. Objects on the stack are automatically destroyed; heap objects need manual `delete`. Encapsulation — hiding data and exposing a controlled interface — is what makes classes more than just structs with functions attached.
