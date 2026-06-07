/*
 * Lesson 04: Classes and Objects
 * Module 08 — C++ Foundations
 *
 * A CLASS is a blueprint for creating objects.
 * An OBJECT is a specific instance created from that blueprint.
 *
 * MENTAL MODEL: A class is like an architect's floor plan.
 * The plan defines the rooms (member variables) and describes what you can
 * do in the house (member functions / methods). An object is an actual
 * house built from that plan. You can build many houses from one plan,
 * and each house has its own state (different paint, different furniture)
 * but the same structure.
 *
 * A class bundles together:
 *   - DATA (member variables) — what the object knows
 *   - BEHAVIOR (member functions) — what the object can do
 *   - LIFETIME MANAGEMENT (constructor/destructor) — how it's born and dies
 */

#include <iostream>
#include <string>
using namespace std;

/* =========================================================================
 * CLASS DEFINITION: BankAccount
 *
 * Convention: class names use PascalCase (UpperCamelCase)
 * ========================================================================= */
class BankAccount {
    /* -------------------------------------------------------------------
     * MEMBER VARIABLES (data)
     *
     * By default, members of a class are PRIVATE — only code inside the
     * class can access them. This is ENCAPSULATION: the class controls
     * access to its own data, preventing external code from breaking
     * invariants (e.g., no negative balance).
     *
     * Convention: prefix private members with m_ (or an underscore)
     * to distinguish them from local variables and parameters.
     * ------------------------------------------------------------------- */
    string m_owner;
    double m_balance;
    int    m_id;

    static int s_next_id;   /* class-wide variable — shared by ALL instances */

public:
    /* -------------------------------------------------------------------
     * CONSTRUCTOR
     *
     * A constructor is a special function called automatically when an
     * object is created. It has the same name as the class and no return type.
     * Its job: initialize the object to a valid state.
     *
     * MEMBER INITIALIZER LIST: the ': m_owner(owner), m_balance(balance)'
     * part BEFORE the body. This is the PREFERRED way to initialize members.
     * It initializes directly, rather than default-constructing and then
     * assigning (more efficient, required for const members and references).
     * ------------------------------------------------------------------- */
    BankAccount(const string &owner, double initial_balance)
        : m_owner(owner), m_balance(initial_balance), m_id(s_next_id++)
    {
        /* Constructor body: validate, set up, print debug info */
        if (m_balance < 0) {
            cout << "Warning: negative initial balance set to 0\n";
            m_balance = 0.0;
        }
        cout << "Account #" << m_id << " created for " << m_owner << '\n';
    }

    /* -------------------------------------------------------------------
     * DESTRUCTOR
     *
     * Called automatically when an object goes out of scope (stack) or
     * is deleted (heap). Its job: release any resources the object holds.
     * Name: ~ClassName() — no return type, no parameters.
     *
     * For BankAccount, there's nothing to release, but we print a message
     * to observe when it happens.
     * ------------------------------------------------------------------- */
    ~BankAccount()
    {
        cout << "Account #" << m_id << " (" << m_owner << ") closed.\n";
    }

    /* -------------------------------------------------------------------
     * MEMBER FUNCTIONS (methods / behavior)
     * ------------------------------------------------------------------- */

    /* Deposit money — validates input */
    bool deposit(double amount)
    {
        if (amount <= 0) {
            cout << "Error: deposit amount must be positive\n";
            return false;
        }
        m_balance += amount;
        return true;
    }

    /* Withdraw money — validates that funds are sufficient */
    bool withdraw(double amount)
    {
        if (amount <= 0) {
            cout << "Error: withdrawal amount must be positive\n";
            return false;
        }
        if (amount > m_balance) {
            cout << "Error: insufficient funds (balance: " << m_balance << ")\n";
            return false;
        }
        m_balance -= amount;
        return true;
    }

    /* -------------------------------------------------------------------
     * GETTERS — read access to private data
     *
     * 'const' after the parameter list means "this method does not
     * modify the object." The compiler enforces this. Getters should
     * always be const. You can call const methods on const objects;
     * non-const methods can only be called on non-const objects.
     * ------------------------------------------------------------------- */
    const string &get_owner()   const { return m_owner;   }
    double        get_balance()  const { return m_balance;  }
    int           get_id()       const { return m_id;       }

    /* -------------------------------------------------------------------
     * DISPLAY — uses cout to print this object's state
     * ------------------------------------------------------------------- */
    void display() const
    {
        cout << "Account #" << m_id
             << " | Owner: " << m_owner
             << " | Balance: $" << m_balance
             << '\n';
    }
};

/* Define the static member variable OUTSIDE the class */
int BankAccount::s_next_id = 1001;

/* =========================================================================
 * A SIMPLER CLASS: Rectangle
 * Shows construction, methods, and const correctness in a minimal example.
 * ========================================================================= */
class Rectangle {
    double m_width;
    double m_height;

public:
    /* Constructor with default arguments */
    Rectangle(double width = 1.0, double height = 1.0)
        : m_width(width), m_height(height)
    {}

    double area()      const { return m_width * m_height; }
    double perimeter() const { return 2 * (m_width + m_height); }
    bool is_square()   const { return m_width == m_height; }

    void scale(double factor)
    {
        m_width  *= factor;
        m_height *= factor;
    }

    void print() const
    {
        cout << "Rectangle(" << m_width << " x " << m_height << ")"
             << "  area=" << area()
             << "  perimeter=" << perimeter()
             << "  square=" << boolalpha << is_square()
             << '\n';
    }
};

/* =========================================================================
 * MAIN — creating and using objects
 * ========================================================================= */
int main()
{
    cout << "=== Creating objects (constructors called) ===\n";

    /* Stack-allocated objects — automatically destroyed at end of scope */
    BankAccount alice("Alice", 1000.0);
    BankAccount bob("Bob", 500.0);

    cout << "\n=== Using objects ===\n";
    alice.display();
    bob.display();

    alice.deposit(250.0);
    bob.withdraw(100.0);
    bob.withdraw(10000.0);   /* should fail — insufficient funds */

    cout << "\nAfter transactions:\n";
    alice.display();
    bob.display();

    /* -------------------------------------------------------------------
     * HEAP-ALLOCATED OBJECTS
     *
     * Use 'new' to create an object on the heap.
     * Use 'delete' to call the destructor and free memory.
     * Arrow operator -> accesses members through a pointer.
     * ------------------------------------------------------------------- */
    cout << "\n=== Heap-allocated object ===\n";
    {
        BankAccount *carol = new BankAccount("Carol", 750.0);
        carol->deposit(200.0);
        carol->display();
        delete carol;   /* calls destructor, then frees memory */
        carol = nullptr;
    }

    /* -------------------------------------------------------------------
     * CONST OBJECTS — can only call const methods
     * ------------------------------------------------------------------- */
    cout << "\n=== Const object ===\n";
    const BankAccount read_only_acct("ReadOnly", 999.0);
    read_only_acct.display();     /* OK — display() is const */
    cout << "Balance: " << read_only_acct.get_balance() << '\n';
    /* read_only_acct.deposit(100); // COMPILE ERROR: deposit() is not const */

    /* -------------------------------------------------------------------
     * Rectangle examples
     * ------------------------------------------------------------------- */
    cout << "\n=== Rectangle ===\n";
    Rectangle r1(4.0, 3.0);
    Rectangle r2(5.0);          /* uses default height=1.0 */
    Rectangle square(6.0, 6.0);

    r1.print();
    r2.print();
    square.print();

    r1.scale(2.0);
    cout << "After scaling r1 by 2: ";
    r1.print();

    cout << "\n=== Objects being destroyed (destructors called) ===\n";
    /* When main() ends, alice and bob go out of scope — destructors called */
    return 0;
}

/*
 * Exercise:
 * 1. Add a transfer(BankAccount &target, double amount) method to
 *    BankAccount that withdraws from this account and deposits into target.
 *    It should fail if insufficient funds. Write a test in main().
 *
 * 2. Create a class 'Temperature' that stores a temperature in Celsius.
 *    Add methods: to_fahrenheit() const, to_kelvin() const, and a
 *    static method from_fahrenheit(double f) that constructs a Temperature.
 *
 * 3. Add a transaction HISTORY to BankAccount: store the last 10
 *    transactions as a std::vector<string> (e.g., "Deposit: $250.00").
 *    Add a print_history() const method.
 *
 * 4. What happens if you define a class with no constructor at all?
 *    Does it still work? What values do the members have?
 *    (Hint: the compiler generates a default constructor for you.)
 */
