/*
 * Lesson 06: Inheritance
 * Module 08 — C++ Foundations
 *
 * Inheritance lets one class (derived/child) build upon another (base/parent).
 * The derived class gets all the public and protected members of the base,
 * plus can add its own members and OVERRIDE base class behavior.
 *
 * MENTAL MODEL: A vehicle fleet.
 * 'Vehicle' is the base class — all vehicles share: make, model, year, speed().
 * 'Car' is derived — adds: num_doors.
 * 'Truck' is derived — adds: payload_capacity.
 * 'ElectricCar' is derived from 'Car' — adds: battery_capacity.
 *
 * KEY CONCEPTS:
 *   - virtual functions — allow derived classes to override behavior
 *   - override keyword — ensures you're actually overriding a virtual function
 *   - pure virtual (= 0) — makes the base class abstract (no instances)
 *   - polymorphism — one Base* pointer can hold a Derived* and call the right method
 *   - virtual destructor — CRITICAL for polymorphic base classes
 */

#include <iostream>
#include <string>
#include <vector>
#include <memory>   /* for unique_ptr — we'll use it here for safety */
using namespace std;

/* =========================================================================
 * BASE CLASS — Shape (abstract)
 *
 * Pure virtual functions (= 0) make Shape an ABSTRACT CLASS.
 * You cannot create instances of Shape directly — only of its concrete subclasses.
 * ========================================================================= */
class Shape {
protected:
    string m_color;

public:
    Shape(const string &color) : m_color(color) {}

    /* -------------------------------------------------------------------
     * VIRTUAL DESTRUCTOR — MANDATORY for any base class with virtual functions
     *
     * Without this: if you delete a Derived* through a Base* pointer,
     * only Base's destructor is called, NOT Derived's destructor.
     * This causes a memory/resource LEAK for anything Derived's destructor
     * would have cleaned up.
     * ------------------------------------------------------------------- */
    virtual ~Shape() {}

    /* PURE VIRTUAL FUNCTIONS — derived classes MUST implement these */
    virtual double area()       const = 0;
    virtual double perimeter()  const = 0;

    /* VIRTUAL FUNCTION with a default implementation — can be overridden */
    virtual void print() const {
        cout << m_color << " shape: area=" << area()
             << " perimeter=" << perimeter() << '\n';
    }

    /* NON-VIRTUAL — same for all shapes, cannot be overridden */
    const string &get_color() const { return m_color; }

    /* Static factory method — creates the right shape based on a type string */
    /* (returns a unique_ptr for safe ownership) */
    static unique_ptr<Shape> create(const string &type, const string &color, double param);
};

/* =========================================================================
 * DERIVED CLASS: Circle
 * ========================================================================= */
class Circle : public Shape {
    double m_radius;

public:
    Circle(const string &color, double radius)
        : Shape(color),   /* call BASE class constructor FIRST */
          m_radius(radius)
    {}

    ~Circle() override { /* optional: makes it explicit we're overriding */ }

    /* 'override' keyword:
     * - Tells the compiler "I intend to override a virtual function"
     * - If the base class has no matching virtual function, COMPILE ERROR
     * - Prevents typos like 'Area()' (capital A) silently creating a NEW
     *   function instead of overriding 'area()' */
    double area()      const override { return 3.14159265 * m_radius * m_radius; }
    double perimeter() const override { return 2.0 * 3.14159265 * m_radius; }

    void print() const override {
        cout << m_color << " Circle (r=" << m_radius << ")"
             << "  area=" << area() << "\n";
    }

    double get_radius() const { return m_radius; }
};

/* =========================================================================
 * DERIVED CLASS: Rectangle
 * ========================================================================= */
class Rectangle : public Shape {
    double m_width, m_height;

public:
    Rectangle(const string &color, double w, double h)
        : Shape(color), m_width(w), m_height(h)
    {}

    double area()      const override { return m_width * m_height; }
    double perimeter() const override { return 2 * (m_width + m_height); }

    void print() const override {
        cout << m_color << " Rectangle (" << m_width << "x" << m_height << ")"
             << "  area=" << area() << "\n";
    }
};

/* =========================================================================
 * MULTI-LEVEL INHERITANCE: Square inherits from Rectangle
 * ========================================================================= */
class Square : public Rectangle {
public:
    Square(const string &color, double side)
        : Rectangle(color, side, side)   /* a square is a rectangle with equal sides */
    {}

    void print() const override {
        cout << m_color << " Square (side=" << perimeter()/4 << ")"
             << "  area=" << area() << "\n";
    }
};

/* =========================================================================
 * VEHICLE HIERARCHY — another example with "is-a" relationships
 * ========================================================================= */
class Vehicle {
protected:
    string m_make;
    string m_model;
    int    m_year;

public:
    Vehicle(const string &make, const string &model, int year)
        : m_make(make), m_model(model), m_year(year)
    {}

    virtual ~Vehicle() {}

    virtual string type() const { return "Vehicle"; }

    virtual void describe() const {
        cout << m_year << " " << m_make << " " << m_model
             << " [" << type() << "]\n";
    }
};

class Car : public Vehicle {
    int m_num_doors;

public:
    Car(const string &make, const string &model, int year, int doors)
        : Vehicle(make, model, year), m_num_doors(doors)
    {}

    string type() const override { return "Car"; }

    void describe() const override {
        Vehicle::describe();   /* call base class version — then add our own info */
        cout << "  Doors: " << m_num_doors << '\n';
    }
};

class ElectricCar : public Car {
    double m_battery_kwh;

public:
    ElectricCar(const string &make, const string &model, int year,
                int doors, double battery)
        : Car(make, model, year, doors), m_battery_kwh(battery)
    {}

    string type() const override { return "Electric Car"; }

    void describe() const override {
        Car::describe();   /* call Car's version */
        cout << "  Battery: " << m_battery_kwh << " kWh\n";
    }
};

/* =========================================================================
 * MAIN — demonstrating POLYMORPHISM
 *
 * POLYMORPHISM: "many forms"
 * A base class pointer (Shape*) can point to any derived object (Circle*, Rectangle*...).
 * When you call a virtual function through the base pointer, C++ automatically
 * calls the CORRECT DERIVED VERSION at runtime. This is called DYNAMIC DISPATCH.
 * ========================================================================= */
int main()
{
    cout << "=== Polymorphism with Shape* pointers ===\n";

    /* A vector of base class pointers — holds different derived types */
    vector<Shape*> shapes;
    shapes.push_back(new Circle("Red",    5.0));
    shapes.push_back(new Rectangle("Blue", 4.0, 3.0));
    shapes.push_back(new Square("Green",  6.0));
    shapes.push_back(new Circle("Yellow", 2.5));

    /* Dynamic dispatch — each call goes to the right derived class's print() */
    for (const Shape *s : shapes) {
        s->print();   /* calls Circle::print, Rectangle::print, etc. */
    }

    /* Compute total area — works regardless of actual shape type */
    double total_area = 0;
    for (const Shape *s : shapes) {
        total_area += s->area();   /* calls the right area() for each type */
    }
    cout << "Total area: " << total_area << '\n';

    /* ALWAYS delete through base pointer — works correctly because of virtual destructor */
    for (Shape *s : shapes) {
        delete s;   /* calls derived destructor first, then base */
    }
    shapes.clear();

    /* -------------------------------------------------------------------
     * Using smart pointers — no manual delete needed
     * ------------------------------------------------------------------- */
    cout << "\n=== Vehicle hierarchy ===\n";

    vector<unique_ptr<Vehicle>> fleet;
    fleet.push_back(make_unique<Car>("Toyota",   "Camry",    2023, 4));
    fleet.push_back(make_unique<ElectricCar>("Tesla",    "Model 3", 2024, 4, 75.0));
    fleet.push_back(make_unique<Car>("Honda",    "Civic",    2022, 4));
    fleet.push_back(make_unique<ElectricCar>("Rivian",   "R1T",    2024, 4, 135.0));

    for (const auto &v : fleet) {
        v->describe();
        cout << '\n';
    }
    /* unique_ptr auto-deletes when fleet goes out of scope */

    /* -------------------------------------------------------------------
     * 'final' keyword — prevents further inheritance or overriding
     * ------------------------------------------------------------------- */
    cout << "=== Inheritance chain ===\n";
    Square sq("Purple", 3.0);
    sq.print();
    /* sq is a Square, which is a Rectangle, which is a Shape */
    Shape *sp = &sq;   /* base pointer to derived object */
    sp->print();       /* calls Square::print via dynamic dispatch */

    return 0;
}

/*
 * Exercise:
 * 1. Add a Triangle class that inherits from Shape. It needs three side lengths.
 *    Implement area() using Heron's formula:
 *    s = (a+b+c)/2;  area = sqrt(s*(s-a)*(s-b)*(s-c))
 *    You'll need #include <cmath> for sqrt().
 *
 * 2. Add a 'Truck' class to the Vehicle hierarchy. Give it a payload_capacity
 *    member. Show it in a fleet vector alongside Car and ElectricCar.
 *
 * 3. What happens if you remove 'virtual' from Shape's destructor and then
 *    delete a Circle* through a Shape* pointer? Investigate and explain the bug.
 *
 * 4. Create a pure virtual function 'serialize() const' in Shape that
 *    returns a string representation. Implement it in Circle and Rectangle.
 *    Use it to save all shapes to a "file" (just cout for now).
 */
