/*
 * Lesson 05: Exceptions
 * Module 09 — C++ Advanced and Memory
 *
 * Exceptions provide a structured way to handle ERRORS that cannot be
 * handled at the point where they're detected.
 *
 * MENTAL MODEL: Exceptions are like fire alarms.
 * When you detect a fire (error), you pull the alarm (throw).
 * The alarm propagates through the building (call stack) until
 * someone in charge (catch block) responds and handles the situation.
 * Everyone in the building (all objects on the stack) evacuates safely
 * (destructors run via stack unwinding).
 *
 * WHEN to use exceptions:
 *   ✓ Constructor failures (can't signal error via return value)
 *   ✓ Exceptional, rare conditions (disk full, network unreachable)
 *   ✓ Errors that span multiple levels of the call stack
 *
 * WHEN NOT to use exceptions:
 *   ✗ Normal control flow (use if/else, optional, error codes)
 *   ✗ Performance-critical paths (exceptions have overhead when thrown)
 *   ✗ Embedded systems (many disable exceptions entirely)
 */

#include <iostream>
#include <stdexcept>   /* standard exception hierarchy */
#include <string>
#include <vector>
#include <fstream>
#include <memory>
using namespace std;

/* =========================================================================
 * STANDARD EXCEPTION HIERARCHY
 *
 * std::exception          (base)
 *   std::logic_error      (programming errors — precondition violations)
 *     std::invalid_argument
 *     std::out_of_range
 *     std::length_error
 *   std::runtime_error    (runtime conditions — can't be detected at compile time)
 *     std::overflow_error
 *     std::underflow_error
 *     std::range_error
 *   std::bad_alloc        (malloc/new failure)
 *   std::bad_cast         (dynamic_cast failure)
 * ========================================================================= */

/* =========================================================================
 * CUSTOM EXCEPTION CLASSES
 * Always inherit from std::exception or a standard subclass.
 * ========================================================================= */
class DatabaseError : public runtime_error {
    int m_error_code;
public:
    DatabaseError(const string &message, int code)
        : runtime_error(message), m_error_code(code)
    {}
    int error_code() const { return m_error_code; }
};

class ValidationError : public invalid_argument {
    string m_field;
public:
    ValidationError(const string &field, const string &reason)
        : invalid_argument("Validation failed for field '" + field + "': " + reason),
          m_field(field)
    {}
    const string &field() const { return m_field; }
};

/* =========================================================================
 * FUNCTIONS THAT CAN THROW
 * ========================================================================= */
double divide(double a, double b)
{
    if (b == 0.0) {
        throw invalid_argument("Division by zero");
    }
    return a / b;
}

int get_element(const vector<int> &v, size_t index)
{
    /* Use at() which throws std::out_of_range automatically */
    return v.at(index);
    /* Equivalent manual check: */
    /* if (index >= v.size()) throw out_of_range("Index " + to_string(index)); */
    /* return v[index]; */
}

struct User {
    string name;
    int    age;
};

User create_user(const string &name, int age)
{
    if (name.empty()) {
        throw ValidationError("name", "cannot be empty");
    }
    if (age < 0 || age > 150) {
        throw ValidationError("age", "must be between 0 and 150 (got " + to_string(age) + ")");
    }
    return {name, age};
}

/* Function that simulates a database call */
string fetch_data(const string &query)
{
    if (query.empty()) throw DatabaseError("Empty query", 1001);
    if (query == "bad") throw DatabaseError("Query failed: syntax error", 1002);
    return "Result for: " + query;
}

/* =========================================================================
 * EXCEPTION-SAFE FUNCTIONS
 * These either succeed completely or leave state unchanged (strong guarantee)
 * ========================================================================= */
class SafeList {
    vector<int> m_data;

public:
    /* STRONG EXCEPTION GUARANTEE:
     * If an exception occurs, the object is left in its original state.
     * Achieved by modifying a COPY and then swap-ing if successful. */
    void append_all(const vector<int> &items)
    {
        vector<int> temp = m_data;   /* copy of current state */
        for (int item : items) {
            if (item < 0) {
                throw invalid_argument("Negative values not allowed: " + to_string(item));
            }
            temp.push_back(item);
        }
        m_data = std::move(temp);   /* commit: only reached if no exception */
    }

    void print() const {
        cout << "List: [";
        for (size_t i = 0; i < m_data.size(); i++) {
            cout << m_data[i];
            if (i < m_data.size() - 1) cout << ", ";
        }
        cout << "]\n";
    }
};

/* =========================================================================
 * DEMONSTRATING STACK UNWINDING
 * ========================================================================= */
class Tracker {
    string m_name;
public:
    Tracker(const string &name) : m_name(name) {
        cout << "  >> Tracker '" << m_name << "' created\n";
    }
    ~Tracker() {
        cout << "  << Tracker '" << m_name << "' destroyed (stack unwinding)\n";
    }
};

void level3() {
    Tracker t3("level3-tracker");
    throw runtime_error("Error from level3");
}

void level2() {
    Tracker t2("level2-tracker");
    level3();
}

void level1() {
    Tracker t1("level1-tracker");
    level2();
}

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    /* -------------------------------------------------------------------
     * Basic try/catch
     * ------------------------------------------------------------------- */
    cout << "=== Basic try/catch ===\n";

    try {
        cout << "10 / 2 = " << divide(10, 2) << '\n';
        cout << "10 / 0 = " << divide(10, 0) << '\n';   /* throws! */
        cout << "This line is never reached\n";
    } catch (const invalid_argument &e) {
        cout << "Caught invalid_argument: " << e.what() << '\n';
    }

    /* -------------------------------------------------------------------
     * Multiple catch blocks — order matters: more specific first!
     * ------------------------------------------------------------------- */
    cout << "\n=== Multiple catch blocks ===\n";

    auto test_exception = [](const string &query) {
        try {
            auto result = fetch_data(query);
            cout << "Success: " << result << '\n';
        } catch (const DatabaseError &e) {
            cout << "DatabaseError (code=" << e.error_code() << "): " << e.what() << '\n';
        } catch (const runtime_error &e) {
            cout << "runtime_error: " << e.what() << '\n';
        } catch (const exception &e) {
            cout << "exception: " << e.what() << '\n';
        } catch (...) {
            cout << "Unknown exception!\n";
        }
    };

    test_exception("SELECT * FROM users");
    test_exception("");
    test_exception("bad");

    /* -------------------------------------------------------------------
     * Custom exceptions
     * ------------------------------------------------------------------- */
    cout << "\n=== Custom exceptions ===\n";

    try {
        User u1 = create_user("Alice", 25);
        cout << "Created user: " << u1.name << ", age " << u1.age << '\n';

        User u2 = create_user("", 25);   /* throws ValidationError */
    } catch (const ValidationError &e) {
        cout << "Validation failed: " << e.what() << '\n';
        cout << "  Field: " << e.field() << '\n';
    }

    try {
        User u3 = create_user("Bob", 200);   /* age out of range */
    } catch (const ValidationError &e) {
        cout << "Validation failed: " << e.what() << '\n';
    }

    /* -------------------------------------------------------------------
     * Stack unwinding — all destructors run
     * ------------------------------------------------------------------- */
    cout << "\n=== Stack unwinding demo ===\n";
    try {
        level1();
    } catch (const runtime_error &e) {
        cout << "Caught: " << e.what() << '\n';
        cout << "All trackers were destroyed by stack unwinding!\n";
    }

    /* -------------------------------------------------------------------
     * Exception-safe code — strong guarantee
     * ------------------------------------------------------------------- */
    cout << "\n=== Exception-safe SafeList ===\n";
    SafeList list;
    list.append_all({1, 2, 3});
    list.print();

    try {
        list.append_all({4, 5, -1, 6});   /* -1 triggers exception */
    } catch (const invalid_argument &e) {
        cout << "Caught: " << e.what() << '\n';
        cout << "List is unchanged:\n";
        list.print();   /* should still show {1, 2, 3} */
    }

    /* -------------------------------------------------------------------
     * Re-throwing exceptions
     * ------------------------------------------------------------------- */
    cout << "\n=== Re-throwing ===\n";
    try {
        try {
            throw runtime_error("original error");
        } catch (const runtime_error &e) {
            cout << "Inner catch: " << e.what() << '\n';
            cout << "Logging error, then re-throwing...\n";
            throw;   /* re-throw the SAME exception — don't use throw e; (that slices!) */
        }
    } catch (const exception &e) {
        cout << "Outer catch: " << e.what() << '\n';
    }

    /* -------------------------------------------------------------------
     * noexcept — function promises not to throw
     * ------------------------------------------------------------------- */
    cout << "\n=== noexcept ===\n";
    auto safe_op = []() noexcept {
        return 42;
    };
    cout << "noexcept function result: " << safe_op() << '\n';
    cout << "Is it noexcept? " << boolalpha << noexcept(safe_op()) << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Write a StackInt class (push, pop, top, empty) that throws:
 *    - underflow_error on pop()/top() when empty
 *    - overflow_error on push() when size > 100
 *    Write test code that catches each exception type.
 *
 * 2. Write a function parse_int(const string& s) that throws
 *    invalid_argument if s contains non-digit characters, and
 *    overflow_error if the resulting integer exceeds INT_MAX.
 *    Test it with "123", "abc", "99999999999", and "0".
 *
 * 3. What are the THREE exception safety guarantees?
 *    (No-throw, Strong, Basic) Define each and give a code example.
 *
 * 4. Should you catch exceptions by value or by reference?
 *    What is "exception slicing" and when does it occur?
 *    Write an example that demonstrates slicing.
 */
