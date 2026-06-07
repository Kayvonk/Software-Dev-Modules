/*
 * Lesson 05: Access Modifiers
 * Module 08 — C++ Foundations
 *
 * Access modifiers control VISIBILITY: which code can see and use which
 * members of a class.
 *
 * THREE LEVELS:
 *   public    — anyone can access (the "outside world" API)
 *   private   — only this class's own methods can access
 *   protected — only this class AND its derived (child) classes can access
 *
 * MENTAL MODEL: A bank has three areas:
 *   public:    the lobby — customers can walk in and interact here
 *   protected: the staff-only floor — employees and managers can access
 *   private:   the vault — only the vault's own mechanisms operate it
 *
 * Access modifiers are the core of ENCAPSULATION — hiding internal
 * implementation details so external code depends only on the PUBLIC API.
 * This lets you change internal implementation without breaking callers.
 */

#include <iostream>
#include <string>
#include <vector>
using namespace std;

/* =========================================================================
 * STRUCT vs CLASS
 *
 * struct: default access is PUBLIC
 * class:  default access is PRIVATE
 *
 * Idiomatically in C++:
 *   - Use 'struct' for plain data containers with no invariants
 *   - Use 'class' for objects with logic, invariants, and encapsulation
 * ========================================================================= */
struct Point {           /* all public by default */
    double x, y;         /* fine — Point has no invariants to protect */
};

class Circle {           /* all private by default */
    double m_radius;     /* private: code outside Circle can't touch this */
    Point  m_center;     /* also private */

public:                  /* --- everything below here is public --- */

    /* Constructor */
    Circle(double cx, double cy, double radius)
        : m_center{cx, cy}, m_radius(radius)
    {
        if (radius < 0) m_radius = 0;  /* enforce invariant */
    }

    /* Getters (public read access to private data) */
    double get_radius() const { return m_radius; }
    Point  get_center() const { return m_center; }

    /* Setter with validation — better than public data */
    void set_radius(double r) {
        if (r >= 0) m_radius = r;   /* reject negative values */
    }

    double area()        const { return 3.14159265 * m_radius * m_radius; }
    double circumference() const { return 2.0 * 3.14159265 * m_radius; }

    void print() const {
        cout << "Circle: center=(" << m_center.x << "," << m_center.y
             << ") radius=" << m_radius
             << " area=" << area() << '\n';
    }

private:                 /* --- back to private --- */
    /* Helper function only used internally */
    double diameter() const { return 2.0 * m_radius; }

public:
    /* Can call private helpers */
    bool fits_in_box(double box_size) const {
        return diameter() <= box_size;
    }
};

/* =========================================================================
 * CLASS WITH PROTECTED MEMBERS — used by inheritance (next lesson)
 * ========================================================================= */
class Animal {
protected:
    /* protected: Animal methods + subclass methods can access this.
     * External code cannot.
     * This is the "staff floor" — employees (subclasses) can use it,
     * but customers (outside code) cannot. */
    string m_name;
    int    m_age;

private:
    /* private: ONLY Animal's own methods can access this */
    int m_id;
    static int s_next_id;

public:
    Animal(const string &name, int age)
        : m_name(name), m_age(age), m_id(s_next_id++)
    {}

    virtual ~Animal() {}  /* virtual destructor — important for inheritance */

    /* Public interface */
    const string &get_name() const { return m_name; }
    int           get_age()  const { return m_age;  }
    int           get_id()   const { return m_id;   }

    virtual void speak() const = 0;   /* pure virtual — must override in subclass */
};
int Animal::s_next_id = 1;

/* Derived class — can access m_name and m_age (protected), but NOT m_id (private) */
class Dog : public Animal {
    string m_breed;

public:
    Dog(const string &name, int age, const string &breed)
        : Animal(name, age), m_breed(breed)
    {}

    void speak() const override {
        /* Can access m_name (protected in Animal) */
        cout << m_name << " says: Woof!\n";
        /* cout << m_id; // COMPILE ERROR: m_id is private in Animal */
    }

    void print() const {
        cout << "Dog #" << get_id()
             << ": " << m_name           /* protected — accessible */
             << " (" << m_breed << ")"
             << " age " << m_age         /* protected — accessible */
             << '\n';
    }
};

/* =========================================================================
 * FRIEND FUNCTIONS AND FRIEND CLASSES
 *
 * A 'friend' declaration grants external code access to private members.
 * Use sparingly — it breaks encapsulation but is sometimes necessary
 * (e.g., operator<< for output, or tightly coupled helper classes).
 * ========================================================================= */
class Box {
    double m_width;
    double m_height;
    double m_depth;

public:
    Box(double w, double h, double d)
        : m_width(w), m_height(h), m_depth(d)
    {}

    double volume() const { return m_width * m_height * m_depth; }

    /* Friend function declaration — can access private members */
    friend ostream &operator<<(ostream &os, const Box &b);

    /* Friend class — BoxFactory can access private members of Box */
    friend class BoxFactory;
};

/* Friend function definition — NOT a member of Box */
ostream &operator<<(ostream &os, const Box &b)
{
    /* Can access b.m_width, b.m_height, b.m_depth because friend */
    os << "Box(" << b.m_width << " x " << b.m_height
       << " x " << b.m_depth << ")";
    return os;
}

class BoxFactory {
public:
    /* Factory function — creates a Box with validated dimensions */
    static Box create_cube(double side) {
        if (side <= 0) side = 1.0;
        Box b(side, side, side);
        /* Can access b.m_width directly because BoxFactory is a friend */
        cout << "Created cube with side=" << b.m_width << '\n';
        return b;
    }
};

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    /* --- struct: open access --- */
    cout << "=== struct (public by default) ===\n";
    Point p = {3.0, 4.0};
    p.x = 10.0;   /* fine — public member */
    cout << "Point: (" << p.x << ", " << p.y << ")\n";

    /* --- class: encapsulated Circle --- */
    cout << "\n=== class Circle (encapsulated) ===\n";
    Circle c(0.0, 0.0, 5.0);
    c.print();
    c.set_radius(7.0);   /* validates before setting */
    c.set_radius(-3.0);  /* rejected — negative radius */
    c.print();
    /* c.m_radius = -5.0; // COMPILE ERROR: private member */

    /* --- Inheritance and protected access --- */
    cout << "\n=== protected access in derived class ===\n";
    Dog rex("Rex", 3, "German Shepherd");
    rex.print();
    rex.speak();

    /* Can access public methods, not protected/private members */
    cout << "Name: " << rex.get_name() << " (via public getter)\n";
    /* cout << rex.m_name; // COMPILE ERROR: protected */

    /* --- Friend functions --- */
    cout << "\n=== friend function (operator<<) ===\n";
    Box b(3.0, 4.0, 5.0);
    cout << b << "  volume=" << b.volume() << '\n';

    Box cube = BoxFactory::create_cube(4.0);
    cout << cube << '\n';

    /* --- Demonstrating why encapsulation matters --- */
    cout << "\n=== Encapsulation benefit demonstration ===\n";

    /* Without encapsulation (bad — using public data directly): */
    struct BadCircle { double radius; };
    BadCircle bc;
    bc.radius = -10.0;  /* allowed! No protection. Bad state. */
    cout << "Bad circle radius: " << bc.radius << " (invalid!)\n";

    /* With encapsulation (good — validation in setter): */
    Circle good_c(0.0, 0.0, 5.0);
    good_c.set_radius(-10.0);  /* rejected! Invariant maintained. */
    cout << "Good circle radius: " << good_c.get_radius() << " (protected!)\n";

    return 0;
}

/*
 * Exercise:
 * 1. Create a class 'Password' that stores a hashed password (just store
 *    the string for now). The raw password should never be accessible —
 *    only set_password(const string&) and verify(const string&) should
 *    be public. Demonstrate that external code cannot read m_hash.
 *
 * 2. Add a 'Cat' class that also inherits from Animal. Both Dog and Cat
 *    should override speak(). Create a std::vector<Animal*> containing
 *    both Dogs and Cats. Loop through and call speak() on each.
 *    This is polymorphism — we'll cover it more in the inheritance lesson.
 *
 * 3. Add operator<< to the Circle class using a friend function.
 *    The output should look like: Circle(center=(0,0), r=5.0)
 *
 * 4. What is the difference between 'class' and 'struct' in C++?
 *    List all the differences (there are only two). When should you use each?
 */
