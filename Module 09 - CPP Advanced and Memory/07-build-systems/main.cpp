/*
 * main.cpp — HelloCMake demo
 * Module 09 - CPP Advanced and Memory / 07-build-systems
 *
 * A self-contained C++17 program that demonstrates a Vector2D struct
 * with common mathematical operations. CMake compiles this via:
 *
 *   mkdir build && cd build
 *   cmake ..
 *   cmake --build .
 *   ./HelloCMake
 *
 * The program is deliberately simple so you can focus on how CMake
 * drives the build, not on the C++ itself.
 */

#include <iostream>
#include <cmath>
#include <cassert>
#include <string>

// =============================================================================
// Vector2D struct — a 2-dimensional mathematical vector
//
// Demonstrates struct methods, operator overloading, and const-correctness.
// All methods are marked const because they do not modify the vector.
// =============================================================================

struct Vector2D {
    double x;
    double y;

    // -------------------------------------------------------------------------
    // Constructor — uses member initialiser list (preferred over assignment)
    // -------------------------------------------------------------------------
    Vector2D(double x = 0.0, double y = 0.0) : x(x), y(y) {}

    // -------------------------------------------------------------------------
    // add — returns a new vector that is the sum of this and other
    // Vector addition: (a.x + b.x,  a.y + b.y)
    // -------------------------------------------------------------------------
    Vector2D add(const Vector2D& other) const {
        return Vector2D(x + other.x, y + other.y);
    }

    // -------------------------------------------------------------------------
    // subtract — returns component-wise difference
    // -------------------------------------------------------------------------
    Vector2D subtract(const Vector2D& other) const {
        return Vector2D(x - other.x, y - other.y);
    }

    // -------------------------------------------------------------------------
    // scale — multiply both components by a scalar factor
    // -------------------------------------------------------------------------
    Vector2D scale(double factor) const {
        return Vector2D(x * factor, y * factor);
    }

    // -------------------------------------------------------------------------
    // dot_product — scalar product of two vectors
    //
    // dot(a, b) = a.x*b.x + a.y*b.y
    //
    // Geometric meaning: dot(a, b) = |a| * |b| * cos(θ)
    //   = 0   → vectors are perpendicular
    //   > 0   → angle < 90°  (same general direction)
    //   < 0   → angle > 90°  (opposing directions)
    // -------------------------------------------------------------------------
    double dot_product(const Vector2D& other) const {
        return (x * other.x) + (y * other.y);
    }

    // -------------------------------------------------------------------------
    // magnitude — Euclidean length  √(x² + y²)
    // -------------------------------------------------------------------------
    double magnitude() const {
        return std::sqrt(x * x + y * y);
    }

    // -------------------------------------------------------------------------
    // normalize — returns a unit vector (same direction, length 1)
    // Throws if the vector is the zero vector (undefined direction).
    // -------------------------------------------------------------------------
    Vector2D normalize() const {
        double mag = magnitude();
        if (mag == 0.0) {
            throw std::runtime_error("Cannot normalize the zero vector");
        }
        return scale(1.0 / mag);
    }

    // -------------------------------------------------------------------------
    // angle_between — angle in radians between this vector and other
    // Uses the dot product formula: cos(θ) = dot(a,b) / (|a| * |b|)
    // -------------------------------------------------------------------------
    double angle_between(const Vector2D& other) const {
        double denom = magnitude() * other.magnitude();
        if (denom == 0.0) {
            throw std::runtime_error("Cannot compute angle with zero vector");
        }
        // Clamp to [-1, 1] to guard against floating-point rounding
        double cos_theta = dot_product(other) / denom;
        cos_theta = std::max(-1.0, std::min(1.0, cos_theta));
        return std::acos(cos_theta);
    }

    // -------------------------------------------------------------------------
    // Operator overloads — lets us write:  v1 + v2  instead of  v1.add(v2)
    // -------------------------------------------------------------------------
    Vector2D operator+(const Vector2D& other) const { return add(other); }
    Vector2D operator-(const Vector2D& other) const { return subtract(other); }
    Vector2D operator*(double factor)         const { return scale(factor); }

    bool operator==(const Vector2D& other) const {
        // Floating-point equality with small epsilon
        const double eps = 1e-9;
        return std::abs(x - other.x) < eps && std::abs(y - other.y) < eps;
    }

    // -------------------------------------------------------------------------
    // to_string — human-readable representation
    // -------------------------------------------------------------------------
    std::string to_string() const {
        return "(" + std::to_string(x) + ", " + std::to_string(y) + ")";
    }
};

// Allow:  std::cout << v
std::ostream& operator<<(std::ostream& os, const Vector2D& v) {
    os << "(" << v.x << ", " << v.y << ")";
    return os;
}


// =============================================================================
// Helper — print a labelled section header
// =============================================================================
void section(const std::string& title) {
    std::cout << "\n=== " << title << " ===\n";
}


// =============================================================================
// main
// =============================================================================
int main() {
    std::cout << "HelloCMake — Vector2D Demo\n";
    std::cout << "Compiled with C++17 via CMake\n";

    // -------------------------------------------------------------------------
    // Basic construction and display
    // -------------------------------------------------------------------------
    section("Construction");
    Vector2D a(3.0, 4.0);
    Vector2D b(1.0, 2.0);
    std::cout << "a = " << a << "\n";
    std::cout << "b = " << b << "\n";

    // -------------------------------------------------------------------------
    // Arithmetic
    // -------------------------------------------------------------------------
    section("Arithmetic");
    Vector2D sum  = a + b;
    Vector2D diff = a - b;
    Vector2D scaled = a * 2.0;
    std::cout << "a + b       = " << sum    << "\n";
    std::cout << "a - b       = " << diff   << "\n";
    std::cout << "a * 2       = " << scaled << "\n";

    // -------------------------------------------------------------------------
    // Dot product and angle
    // -------------------------------------------------------------------------
    section("Dot Product and Angle");
    double dot = a.dot_product(b);
    std::cout << "dot(a, b)   = " << dot << "\n";

    // Perpendicular vectors should have dot product = 0
    Vector2D right(1.0, 0.0);
    Vector2D up(0.0, 1.0);
    std::cout << "dot(right, up) = " << right.dot_product(up)
              << "  (perpendicular → 0)\n";

    double angle_rad = right.angle_between(up);
    double angle_deg = angle_rad * 180.0 / M_PI;
    std::cout << "angle(right, up) = " << angle_deg << "°  (expected 90°)\n";

    // -------------------------------------------------------------------------
    // Magnitude and normalization
    // -------------------------------------------------------------------------
    section("Magnitude and Normalization");
    std::cout << "|a| = " << a.magnitude() << "  (expected 5.0 for (3,4))\n";

    Vector2D unit_a = a.normalize();
    std::cout << "normalize(a) = " << unit_a << "\n";
    std::cout << "|normalize(a)| = " << unit_a.magnitude()
              << "  (should be ~1.0)\n";

    // -------------------------------------------------------------------------
    // Assertions — verify correctness (these would be unit tests in real code)
    // -------------------------------------------------------------------------
    section("Self-checks");
    assert(a + b == Vector2D(4.0, 6.0) && "add failed");
    assert(a - b == Vector2D(2.0, 2.0) && "subtract failed");
    assert(std::abs(a.magnitude() - 5.0) < 1e-9 && "magnitude failed");
    assert(std::abs(right.dot_product(up)) < 1e-9 && "dot product failed");
    std::cout << "All assertions passed.\n";

    std::cout << "\nBuild complete. CMake successfully compiled main.cpp!\n";
    return 0;
}


/*
 * Exercise:
 * 1. Add a cross_product method that returns the 2D cross product (a scalar
 *    equal to a.x*b.y - a.y*b.x). What does a positive/negative value mean?
 *
 * 2. Add a lerp(other, t) method that linearly interpolates between this vector
 *    and other by factor t (0.0 = this, 1.0 = other).
 *
 * 3. Extend this to a Vector3D struct and update the CMakeLists.txt to compile
 *    both a library (vector_math) and an executable that links against it.
 */
