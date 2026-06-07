# Access Modifiers

## What You'll Learn
- The three access levels: `public`, `private`, and `protected`
- The difference between `struct` and `class` in C++
- Why encapsulation (hiding private data) leads to more reliable code
- How `friend` functions and classes work
- How `protected` enables inheritance without fully exposing internals

## Explanation

Access modifiers are C++'s mechanism for controlling who can read or write each piece of data in a class. Think of a bank building: the lobby is `public` — anyone walks in. The employee-only floors are `protected` — only staff (employees and their managers) can access. The vault is `private` — only the vault's own internal machinery operates it. Each area has different rules about who can enter, and those rules prevent unauthorized access.

`private` is the default for classes (not structs) and is the most important access level for building reliable software. When data is private, only the class's own methods can change it. This means you can add validation in setters (`set_radius` that rejects negative values), maintain invariants (a circle always has non-negative radius), and change internal representation later without breaking external code. If data were public, any code anywhere in the program could corrupt the object's state — and you'd have no way to prevent it.

`protected` is the middle ground. It's like `private` to external code, but derived (child) classes can also access it. This is useful when you're building class hierarchies and want subclasses to have access to base class internals without exposing them to everybody. But be careful — too much `protected` data creates tight coupling between base and derived classes, making the hierarchy fragile. Prefer private data with protected getters/setters.

## Key Concepts

```cpp
class Circle {
    double m_radius;   // private by default in class
    double m_x, m_y;  // private

public:
    Circle(double x, double y, double r) : m_x(x), m_y(y), m_radius(r) {}

    double get_radius() const { return m_radius; }
    void set_radius(double r) {
        if (r >= 0) m_radius = r;   // validate before setting
    }

private:
    double diameter() const { return 2 * m_radius; }  // internal helper
};

Circle c(0, 0, 5);
c.get_radius();        // OK — public
// c.m_radius = -5;   // COMPILE ERROR — private
```

```cpp
/* struct vs class: only difference is default access */
struct Point { double x, y; };   // x and y are public by default
class  Point { double x, y; };   // x and y are private by default
```

```cpp
/* protected — accessible in derived classes */
class Animal {
protected:
    string m_name;   // derived classes can access
private:
    int m_id;        // only Animal's methods can access
};

class Dog : public Animal {
    void bark() {
        cout << m_name << " barks!";  // OK — protected
        // cout << m_id;              // ERROR — private
    }
};
```

```cpp
/* friend — grants specific external access to private members */
class Box {
    double m_w, m_h, m_d;
    friend ostream &operator<<(ostream &os, const Box &b);
};

ostream &operator<<(ostream &os, const Box &b) {
    os << b.m_w << "x" << b.m_h << "x" << b.m_d;  // can access private
    return os;
}
Box b(1, 2, 3);
cout << b;   // uses friend operator<<
```

## Common Mistakes

**Mistake 1: Making all members public "for convenience"**
Public data removes all protection. External code can corrupt the object's state in ways the class designer never intended.

```cpp
struct BadTimer {
    int seconds;   // anyone can set to -999 — no protection
};
BadTimer t;
t.seconds = -5;   // invalid, but allowed — bad design

class GoodTimer {
    int m_seconds = 0;
public:
    void set(int s) { if (s >= 0) m_seconds = s; }  // validated
    int get() const { return m_seconds; }
};
```

**Mistake 2: Overusing `friend`**
`friend` is a tool of last resort. It breaks encapsulation by giving arbitrary external code access to private members. Use it only for operator overloading and tightly coupled helper classes.

**Mistake 3: Confusing `private` inheritance with private members**
`class Derived : private Base` (private inheritance) is different from having private members. Private inheritance means the Base's public interface becomes private in Derived — it's rarely the right tool.

```cpp
class A { public: void foo() {} };
class B : private A {};    // B::foo is now private — external code can't call it
class C : public  A {};    // C::foo is still public — normal inheritance
```

## Try It

1. Create a `Temperature` class with a private `double m_celsius`. Add a setter that validates the input (rejects values below absolute zero, -273.15°C). Add `to_fahrenheit()` and `to_kelvin()` getters.

2. Create a base class `Shape` with `protected double m_x, m_y` (position) and a pure virtual `area()`. Derive `Circle` and `Square` from it. Demonstrate that `m_x` is accessible in derived classes but not externally.

3. Add `operator<<` to your `Temperature` class using a friend function. Test it with `cout << temp_object`.

## Summary

`public` members are the class's external API — use them for what external code needs to interact with. `private` members are implementation details — hide them to maintain invariants and enable refactoring. `protected` members are accessible in derived classes. `struct` defaults to public; `class` defaults to private — choose based on whether the type needs invariant protection. `friend` grants surgical private access to specific external functions or classes, but should be used sparingly. Good encapsulation means clients depend on the public interface, not the internal representation.
