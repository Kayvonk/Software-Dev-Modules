# Operator Overloading

## What You'll Learn
- How to define operators for custom types
- Which operators should be member functions vs. free functions
- Implementing arithmetic, comparison, compound assignment, and stream operators
- The `operator[]` subscript, unary operators, and type conversion operators
- When to overload operators (and when NOT to)

## Explanation

Operator overloading lets you teach C++ what built-in symbols like `+`, `==`, and `<<` mean for your custom types. Without it, `vector + vector` would be a compile error — C++ only knows how to add numbers. With it, you can write `velocity + acceleration` and have it produce a new velocity vector naturally. The goal is to make user-defined types feel like first-class citizens of the language.

The most important rule of operator overloading is: **only do it when the meaning is obvious and natural.** `Vec2 + Vec2` naturally means vector addition — everyone expects that. `Fraction * Fraction` naturally means fraction multiplication. But `Employee / Department` is confusing: does `/` mean "assign to", "divide headcount", or something else entirely? If you have to explain what an operator means, it shouldn't be an operator — it should be a named method.

Choosing between member function and free function matters. Binary operators where the left operand is your type (like `Vec2 + Vec2`) work well as member functions. But `double * Vec2` must be a free function — the left operand is `double`, which you can't add member functions to. Stream operators (`operator<<`) are always free functions (with `friend` access if they need private data) because `ostream` is the left operand. Compound assignment operators (`+=`, `-=`) should always be members and return `*this` by reference to support chaining.

## Key Concepts

```cpp
class Vec2 {
public:
    double x, y;

    /* Binary arithmetic — member function, returns new object */
    Vec2 operator+(const Vec2 &rhs) const {
        return Vec2(x + rhs.x, y + rhs.y);
    }

    /* Compound assignment — member, modifies *this, returns *this& */
    Vec2 &operator+=(const Vec2 &rhs) {
        x += rhs.x; y += rhs.y;
        return *this;   // return reference for chaining
    }

    /* Comparison */
    bool operator==(const Vec2 &rhs) const { return x == rhs.x && y == rhs.y; }
    bool operator!=(const Vec2 &rhs) const { return !(*this == rhs); }

    /* Subscript — two overloads: const and non-const */
    double       &operator[](int i)       { return i == 0 ? x : y; }
    const double &operator[](int i) const { return i == 0 ? x : y; }
};

/* Free function: left operand is double (not Vec2) */
Vec2 operator*(double s, const Vec2 &v) { return Vec2(s * v.x, s * v.y); }

/* Stream output — always a free function, friend for private access */
ostream &operator<<(ostream &os, const Vec2 &v) {
    return os << "(" << v.x << ", " << v.y << ")";
}
```

```cpp
/* Type conversion operator */
class Fraction {
public:
    explicit operator double() const {   // 'explicit' prevents implicit conversion
        return (double)m_num / m_den;
    }
};
Fraction f(1, 2);
double d = static_cast<double>(f);  // explicit cast required
```

## Common Mistakes

**Mistake 1: Forgetting to return `*this` from compound assignment**
`+=` and similar operators must return a reference to the object to support chaining (`a += b += c`).

```cpp
Vec2 &operator+=(const Vec2 &rhs) {
    x += rhs.x; y += rhs.y;
    // MISSING: return *this; — chaining won't work, may not compile
    return *this;  // correct
}
```

**Mistake 2: Overloading operators when a named method is clearer**
Not everything benefits from operator syntax. Overloading `*` for a "dot product" when it might be confused with element-wise multiplication is harmful.

```cpp
// Ambiguous: * means dot product? cross product? element-wise?
Vec3 c = a * b;

// Clear: explicit method name
double d = a.dot(b);
Vec3  c  = a.cross(b);
```

**Mistake 3: Not implementing `!=` in terms of `==` (or vice versa)**
Implement one, then implement the other by negation to avoid duplicating logic.

```cpp
bool operator==(const Vec2 &rhs) const { return x == rhs.x && y == rhs.y; }
bool operator!=(const Vec2 &rhs) const { return !(*this == rhs); }  // reuse ==
```

## Try It

1. Create a `Matrix2x2` class (a 2x2 matrix). Overload `+`, `-`, `*` (matrix multiplication, not element-wise), and `operator<<`. Verify `A * B != B * A` for non-trivial matrices.

2. Add pre-increment and post-increment to `Vec2` (increases both components by 1). Note: post-increment takes a dummy `int` parameter: `Vec2 operator++(int)`. Make sure pre-increment returns a reference to `*this` and post-increment returns the old value by copy.

3. Make `Fraction` sortable: implement `<`, `>`, `<=`, `>=`. Put several fractions in a `std::vector<Fraction>` and call `std::sort` on it. Print the sorted result.

## Summary

Operator overloading gives user-defined types the same expressive syntax as built-in types. Binary operators that modify `*this` (like `+=`) should be members returning `*this&`. Binary operators that create new objects (like `+`) can be implemented by calling their `+=` counterparts. Stream operators are always free functions. Type conversion operators should use `explicit` to prevent unwanted implicit conversions. The golden rule: only overload when the meaning is immediately obvious to any reader of the code.
