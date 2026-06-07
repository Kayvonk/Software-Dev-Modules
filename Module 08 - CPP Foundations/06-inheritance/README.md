# Inheritance

## What You'll Learn
- How derived classes extend base classes
- Virtual functions and the `override` keyword
- Pure virtual functions and abstract base classes
- Polymorphism — calling the right method through a base pointer
- The critical importance of virtual destructors
- Multi-level inheritance chains

## Explanation

Inheritance models the "is-a" relationship. A `Dog` *is-a* `Animal`. A `Circle` *is-a* `Shape`. A `Square` *is-a* `Rectangle`. When class `Dog` inherits from `Animal`, it automatically gets all of `Animal`'s public and protected members. The dog doesn't need to re-implement `eat()`, `breathe()`, or `get_name()` — it inherits them for free. Then it can add its own behavior (`bark()`) and override existing behavior (`speak()`) to be dog-specific.

Virtual functions are the mechanism that makes polymorphism work. When you declare a function `virtual`, C++ builds a "vtable" (virtual dispatch table) — a hidden lookup table that maps each object's actual type to the right function implementation. When you call a virtual function through a base class pointer, C++ looks up the actual type at *runtime* and calls the right derived-class version. This is called *dynamic dispatch*. Without `virtual`, the base class's version would always be called, no matter what type the object actually is — that's static dispatch, fast but inflexible.

The `= 0` syntax creates a *pure virtual function*, making the class *abstract*. Abstract classes cannot be instantiated — they exist only as interfaces or partial implementations for derived classes to complete. This is the C++ way of defining a "contract": any class that inherits from `Shape` must implement `area()` and `perimeter()`, or it too will be abstract. A class with all pure virtual functions is essentially an interface (like `interface` in Java or a protocol in Swift).

## Key Concepts

```cpp
/* Abstract base class */
class Shape {
public:
    virtual ~Shape() {}                      // ALWAYS virtual in polymorphic base
    virtual double area() const = 0;         // pure virtual — must override
    virtual double perimeter() const = 0;    // pure virtual
    virtual void print() const { /* default impl */ }  // virtual with body
    string get_color() const { return m_color; }       // non-virtual

protected:
    string m_color;
};

/* Concrete derived class */
class Circle : public Shape {
    double m_radius;
public:
    Circle(const string &c, double r) : Shape(c), m_radius(r) {}
    double area()      const override { return 3.14159 * m_radius * m_radius; }
    double perimeter() const override { return 2 * 3.14159 * m_radius; }
};
```

```cpp
/* Polymorphism — one pointer type, many actual behaviors */
Shape *shapes[] = {
    new Circle("Red", 5),
    new Rectangle("Blue", 4, 3),
    new Square("Green", 6)
};

for (Shape *s : shapes) {
    s->print();    // calls Circle::print, Rectangle::print, etc.
    s->area();     // calls the right derived area()
    delete s;      // calls derived destructor first (because virtual ~)
}
```

```cpp
/* Call base class version explicitly with :: */
void ElectricCar::describe() const {
    Car::describe();          // call parent's version first
    cout << "Battery: " << m_battery_kwh << " kWh\n";  // then add own info
}
```

```cpp
/* 'override' catches typos at compile time */
class Bad : public Shape {
    double Area() const { return 0; }   // NEW function, not an override!
};
class Good : public Shape {
    double Area() const override { return 0; }  // COMPILE ERROR — no virtual Area()
    double area() const override { return 0; }  // correct
};
```

## Common Mistakes

**Mistake 1: Not declaring the destructor virtual in a polymorphic base class**
This is one of the most dangerous bugs in C++ OOP. If `Shape`'s destructor isn't virtual and you `delete` a `Circle*` through a `Shape*`, only `Shape`'s destructor runs. Any resources `Circle`'s destructor would have freed are leaked.

```cpp
class BadBase  { public: ~BadBase()  {} };  // non-virtual destructor
class GoodBase { public: virtual ~GoodBase() {} };  // virtual destructor

BadBase  *p = new DerivedFromBad();
delete p;  // only BadBase::~BadBase runs — Derived's destructor skipped!

GoodBase *q = new DerivedFromGood();
delete q;  // DerivedFromGood::~DerivedFromGood runs first, then GoodBase — correct
```

**Mistake 2: Forgetting `override` and accidentally creating a new function**
A typo in the function signature creates a *new* function instead of overriding the virtual one. Without `override`, the compiler silently accepts this.

```cpp
class Animal {
    virtual void speak() const {}
};
class Dog : public Animal {
    void Speak() const {}   // typo: capital S — NEW function, not override!
    // Dog will use Animal::speak() — probably not what you wanted
};
```

**Mistake 3: Slicing — copying a derived object into a base object**
If you store a derived object by value (not pointer/reference) in a base class variable, the derived parts are "sliced off."

```cpp
Circle circle("Red", 5.0);
Shape s = circle;    // SLICING: circle is truncated to just a Shape
s.print();           // calls Shape::print, not Circle::print — data lost!

Shape *sp = &circle; // CORRECT: pointer preserves the full derived object
sp->print();         // calls Circle::print via dynamic dispatch
```

## Try It

1. Add a `Triangle` class inheriting from `Shape`. Use Heron's formula for `area()`. Add it to the polymorphic shapes vector and verify `area()` and `perimeter()` work correctly.

2. Add a non-virtual method `compare_area(const Shape &other) const` to `Shape` that returns `true` if this shape has a larger area. Test it with a Circle and a Rectangle. Why doesn't `compare_area` need to be virtual?

3. Remove `virtual` from `Shape`'s destructor and test with dynamically allocated `Circle` objects. Use AddressSanitizer (`g++ -fsanitize=address`) to detect the destructor bug.

## Summary

Inheritance models "is-a" relationships and lets derived classes reuse and extend base class behavior. `virtual` functions enable dynamic dispatch — the right derived implementation is selected at runtime based on the object's actual type. `= 0` makes a function pure virtual, making the class abstract (no instances). Always declare destructors `virtual` in any class with virtual functions. Always use `override` to catch signature mismatches at compile time. Avoid object slicing by using pointers or references for polymorphic types.
