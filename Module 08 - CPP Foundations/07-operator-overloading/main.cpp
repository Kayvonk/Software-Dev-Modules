/*
 * Lesson 07: Operator Overloading
 * Module 08 — C++ Foundations
 *
 * Operator overloading lets you define what operators (+, -, *, ==, <<, etc.)
 * mean for your custom types.
 *
 * MENTAL MODEL: You're teaching C++ new vocabulary.
 * By default, C++ knows what 3 + 5 means (add two ints).
 * Operator overloading lets you teach it what Vec2 + Vec2 means,
 * or what "cout << my_matrix" means.
 *
 * RULES:
 *   - At least one operand must be a user-defined type
 *   - You can't create new operators (no **, no @)
 *   - You can't change operator precedence or associativity
 *   - You can't overload: :: . .* ?: sizeof
 *   - Some operators are best defined as members, others as free functions
 *
 * GUIDELINE: Only overload operators when the meaning is OBVIOUS and NATURAL.
 * vector + vector = fine. matrix / person = nonsensical.
 */

#include <iostream>
#include <cmath>    /* sqrt */
#include <sstream>  /* ostringstream for to_string */
using namespace std;

/* =========================================================================
 * EXAMPLE 1: 2D Vector — mathematical vector class
 * ========================================================================= */
class Vec2 {
public:
    double x, y;

    Vec2(double x = 0, double y = 0) : x(x), y(y) {}

    /* -------------------------------------------------------------------
     * ARITHMETIC OPERATORS — defined as member functions
     * operator+ takes one explicit argument (the right-hand side);
     * 'this' is the left-hand side.
     * ------------------------------------------------------------------- */

    /* Vec2 + Vec2 */
    Vec2 operator+(const Vec2 &rhs) const {
        return Vec2(x + rhs.x, y + rhs.y);
    }

    /* Vec2 - Vec2 */
    Vec2 operator-(const Vec2 &rhs) const {
        return Vec2(x - rhs.x, y - rhs.y);
    }

    /* Vec2 * scalar (scale) */
    Vec2 operator*(double scalar) const {
        return Vec2(x * scalar, y * scalar);
    }

    /* Unary minus: -Vec2 */
    Vec2 operator-() const {
        return Vec2(-x, -y);
    }

    /* -------------------------------------------------------------------
     * COMPOUND ASSIGNMENT — modifies the object itself, returns *this
     * ------------------------------------------------------------------- */
    Vec2 &operator+=(const Vec2 &rhs) {
        x += rhs.x;
        y += rhs.y;
        return *this;   /* return reference to *this for chaining: a += b += c */
    }

    Vec2 &operator-=(const Vec2 &rhs) {
        x -= rhs.x;
        y -= rhs.y;
        return *this;
    }

    /* -------------------------------------------------------------------
     * COMPARISON OPERATORS
     * ------------------------------------------------------------------- */
    bool operator==(const Vec2 &rhs) const {
        return x == rhs.x && y == rhs.y;
    }

    bool operator!=(const Vec2 &rhs) const {
        return !(*this == rhs);   /* implement != in terms of == */
    }

    /* -------------------------------------------------------------------
     * UTILITY METHODS
     * ------------------------------------------------------------------- */
    double length() const {
        return sqrt(x * x + y * y);
    }

    double dot(const Vec2 &other) const {
        return x * other.x + y * other.y;
    }

    Vec2 normalize() const {
        double len = length();
        if (len == 0) return Vec2(0, 0);
        return Vec2(x / len, y / len);
    }

    /* -------------------------------------------------------------------
     * ARRAY SUBSCRIPT — access x with [0], y with [1]
     * Two versions: non-const (can write), const (read-only)
     * ------------------------------------------------------------------- */
    double &operator[](int index) {
        return (index == 0) ? x : y;
    }

    const double &operator[](int index) const {
        return (index == 0) ? x : y;
    }

    /* -------------------------------------------------------------------
     * STREAM OUTPUT — declared as friend so it can access private members
     * (In this case members are public, but friend is the pattern to know)
     * ------------------------------------------------------------------- */
    friend ostream &operator<<(ostream &os, const Vec2 &v);
};

/* Free function for output — NOT a member */
ostream &operator<<(ostream &os, const Vec2 &v)
{
    os << "(" << v.x << ", " << v.y << ")";
    return os;   /* return os for chaining: cout << v1 << " " << v2 */
}

/* scalar * Vec2 — must be a FREE function because the left operand is a double */
Vec2 operator*(double scalar, const Vec2 &v)
{
    return v * scalar;   /* reuse member operator* */
}

/* =========================================================================
 * EXAMPLE 2: Fraction — rational number class
 * Demonstrates operator overloading with invariant maintenance (reduction)
 * ========================================================================= */
class Fraction {
    int m_num;   /* numerator   */
    int m_den;   /* denominator */

    static int gcd(int a, int b) {
        a = abs(a); b = abs(b);
        while (b) { int t = b; b = a % b; a = t; }
        return a;
    }

    void reduce() {
        int g = gcd(m_num, m_den);
        m_num /= g;
        m_den /= g;
        if (m_den < 0) { m_num = -m_num; m_den = -m_den; }  /* keep den positive */
    }

public:
    Fraction(int num = 0, int den = 1) : m_num(num), m_den(den) {
        if (den == 0) throw invalid_argument("Denominator cannot be zero");
        reduce();
    }

    Fraction operator+(const Fraction &rhs) const {
        return Fraction(m_num * rhs.m_den + rhs.m_num * m_den,
                        m_den * rhs.m_den);
    }

    Fraction operator-(const Fraction &rhs) const {
        return Fraction(m_num * rhs.m_den - rhs.m_num * m_den,
                        m_den * rhs.m_den);
    }

    Fraction operator*(const Fraction &rhs) const {
        return Fraction(m_num * rhs.m_num, m_den * rhs.m_den);
    }

    Fraction operator/(const Fraction &rhs) const {
        return Fraction(m_num * rhs.m_den, m_den * rhs.m_num);
    }

    bool operator==(const Fraction &rhs) const {
        return m_num == rhs.m_num && m_den == rhs.m_den;  /* already reduced */
    }

    bool operator<(const Fraction &rhs) const {
        return m_num * rhs.m_den < rhs.m_num * m_den;
    }

    /* TYPE CONVERSION OPERATOR — convert Fraction to double */
    explicit operator double() const {
        return static_cast<double>(m_num) / m_den;
    }

    friend ostream &operator<<(ostream &os, const Fraction &f) {
        os << f.m_num << "/" << f.m_den;
        return os;
    }
};

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main()
{
    cout << "=== Vec2 operator overloading ===\n";

    Vec2 a(1.0, 2.0);
    Vec2 b(3.0, 4.0);

    cout << "a = " << a << '\n';
    cout << "b = " << b << '\n';
    cout << "a + b = " << (a + b) << '\n';
    cout << "a - b = " << (a - b) << '\n';
    cout << "a * 3 = " << (a * 3) << '\n';
    cout << "3 * a = " << (3.0 * a) << '\n';    /* free function version */
    cout << "-a    = " << (-a)     << '\n';
    cout << "a == b: " << boolalpha << (a == b) << '\n';
    cout << "a == a: " << (a == a) << '\n';
    cout << "a.length() = " << a.length() << '\n';
    cout << "a.dot(b)   = " << a.dot(b)   << '\n';

    cout << "\nSubscript: a[0]=" << a[0] << " a[1]=" << a[1] << '\n';
    a[0] = 99.0;   /* non-const version */
    cout << "After a[0]=99: a = " << a << '\n';

    /* Compound assignment */
    Vec2 c(1.0, 0.0);
    c += b;
    cout << "c after += b: " << c << '\n';

    /* Method chaining via returned references */
    Vec2 d(0.0, 0.0);
    d += Vec2(1, 1);
    d += Vec2(2, 2);
    cout << "d: " << d << '\n';

    cout << "\n=== Fraction operator overloading ===\n";

    Fraction f1(1, 2);   /* 1/2 */
    Fraction f2(1, 3);   /* 1/3 */
    Fraction f3(2, 4);   /* auto-reduces to 1/2 */

    cout << "f1 = " << f1 << '\n';
    cout << "f2 = " << f2 << '\n';
    cout << "f3 = " << f3 << " (2/4 reduced)\n";
    cout << "f1 + f2 = " << (f1 + f2) << '\n';  /* 5/6 */
    cout << "f1 - f2 = " << (f1 - f2) << '\n';  /* 1/6 */
    cout << "f1 * f2 = " << (f1 * f2) << '\n';  /* 1/6 */
    cout << "f1 / f2 = " << (f1 / f2) << '\n';  /* 3/2 */
    cout << "f1 == f3: " << (f1 == f3) << '\n'; /* true — both 1/2 */
    cout << "f2 < f1: "  << (f2 < f1)  << '\n'; /* true — 1/3 < 1/2 */
    cout << "f1 as double: " << static_cast<double>(f1) << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Add a Vec2 pre-increment operator (++v) that increases both x and y by 1.
 *    Then add a post-increment operator (v++) — note the dummy int parameter
 *    convention: Vec2 operator++(int).
 *
 * 2. Overload operator<< and operator>> for a 'Matrix2x2' class (2x2 matrix).
 *    operator>> should read 4 doubles from a stream (row by row).
 *    operator<< should print them in a grid format.
 *
 * 3. Add operator* to Vec2 for the dot product (Vec2 * Vec2 → double).
 *    But wait — is this a good idea? Could it be confusing? When might
 *    operator* mean "cross product" instead? Discuss in a comment.
 *
 * 4. Make Fraction sortable by implementing operator<. Then put several
 *    Fractions in a std::vector and use std::sort to sort them.
 */
