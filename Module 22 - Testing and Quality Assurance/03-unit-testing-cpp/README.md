# Unit Testing in C++ with Google Test

## What You'll Learn
- Google Test basics: TEST, TEST_F, fixture classes
- EXPECT vs ASSERT — when to use each
- Parameterized tests with TestWithParam
- Testing exceptions with EXPECT_THROW
- Compiling and running tests with g++ and CMake

---

## Explanation

Google Test (gtest) is the most widely used C++ testing framework. It integrates well with CMake (the standard C++ build system), CLion, Visual Studio, and VS Code. It is used in Chromium, LLVM, and many large C++ projects.

---

## Key Concepts

### Compiling and Running

**With g++ (simple, no build system):**
```bash
# Install gtest first:
# Ubuntu/Debian: sudo apt install libgtest-dev
# macOS:         brew install googletest
# Windows:       vcpkg install gtest

g++ test_main.cpp -std=c++20 -lgtest -lgtest_main -pthread -o tests
./tests                          # run all tests
./tests --gtest_filter="Stack*"  # run only Stack tests
./tests --gtest_list_tests       # list all test names without running
./tests --gtest_repeat=10        # run each test 10 times (catch flaky tests)
```

**With CMake (recommended for real projects):**

Create `CMakeLists.txt`:
```cmake
cmake_minimum_required(VERSION 3.20)
project(MyTests CXX)

set(CMAKE_CXX_STANDARD 20)

# Find Google Test (installed via vcpkg, apt, or brew)
find_package(GTest REQUIRED)

add_executable(tests test_main.cpp)
target_link_libraries(tests GTest::gtest GTest::gtest_main)

# Add the test so `ctest` can discover it
include(GoogleTest)
gtest_discover_tests(tests)
```

```bash
mkdir build && cd build
cmake ..
make
ctest --verbose      # or: ./tests
```

---

### TEST — the simplest test

```cpp
TEST(TestSuiteName, TestName) {
    // Test body
    EXPECT_EQ(1 + 1, 2);
}
```

- `TestSuiteName`: a group name (like a category)
- `TestName`: the specific test

### TEST_F — test with a fixture

A fixture is a class that inherits from `::testing::Test`. Its `SetUp()` method runs before each `TEST_F` in the fixture. Its `TearDown()` runs after.

```cpp
class CalculatorTest : public ::testing::Test {
protected:
    Calculator calc;   // shared by all TEST_F in this fixture

    void SetUp() override {
        // Runs before each test — use for complex initialisation
    }

    void TearDown() override {
        // Runs after each test — use for cleanup
    }
};

TEST_F(CalculatorTest, AddTwoNumbers) {
    EXPECT_DOUBLE_EQ(calc.add(2, 3), 5.0);
}

TEST_F(CalculatorTest, DivideByZero) {
    EXPECT_THROW(calc.divide(10, 0), std::invalid_argument);
}
```

---

### Assertion Macros

| Macro | Failure behaviour | Use for |
|-------|------------------|---------|
| `EXPECT_EQ(a, b)` | Continue | General equality |
| `ASSERT_EQ(a, b)` | Stop test | When continuation would crash/mislead |
| `EXPECT_NE(a, b)` | Continue | Not equal |
| `EXPECT_LT/LE/GT/GE` | Continue | Comparison operators |
| `EXPECT_DOUBLE_EQ(a, b)` | Continue | Floating-point equality |
| `EXPECT_NEAR(a, b, tol)` | Continue | Floating-point with custom tolerance |
| `EXPECT_STREQ(a, b)` | Continue | C-string equality |
| `EXPECT_TRUE(cond)` | Continue | Boolean true |
| `EXPECT_FALSE(cond)` | Continue | Boolean false |
| `EXPECT_THROW(expr, type)` | Continue | Exception of given type is thrown |
| `EXPECT_NO_THROW(expr)` | Continue | No exception is thrown |
| `FAIL()` | Stop test | Unconditional failure with message |

**EXPECT vs ASSERT:**
- `EXPECT_*` records the failure and *continues* running the rest of the test
- `ASSERT_*` records the failure and *stops* the test immediately

```cpp
TEST(Example, UseAssertWhenContinuationMakesNoSense) {
    std::vector<int>* vec = get_vector_or_null();
    ASSERT_NE(vec, nullptr);   // if null, dereferencing below would CRASH
    EXPECT_EQ((*vec)[0], 42);  // safe to run because ASSERT passed
}
```

---

### Parameterized Tests

```cpp
// 1. Define the parameter type
struct DivideCase {
    double a, b, expected;
};

// 2. Create a test fixture for parameterized tests
class DivideTest : public ::testing::TestWithParam<DivideCase> {};

// 3. Write the test
TEST_P(DivideTest, DividesCorrectly) {
    auto [a, b, expected] = GetParam();
    EXPECT_NEAR(Calculator().divide(a, b), expected, 1e-9);
}

// 4. Provide the test cases
INSTANTIATE_TEST_SUITE_P(
    DivideCases,
    DivideTest,
    ::testing::Values(
        DivideCase{10.0, 2.0, 5.0},
        DivideCase{7.0, 2.0, 3.5},
        DivideCase{-10.0, 2.0, -5.0}
    )
);
```

For simple types, you can use a tuple:
```cpp
class AddTest : public ::testing::TestWithParam<std::tuple<double, double, double>> {};

TEST_P(AddTest, AddCorrectly) {
    auto [a, b, expected] = GetParam();
    EXPECT_DOUBLE_EQ(Calculator().add(a, b), expected);
}

INSTANTIATE_TEST_SUITE_P(AddCases, AddTest, ::testing::Values(
    std::make_tuple(1.0, 2.0, 3.0),
    std::make_tuple(-1.0, -1.0, -2.0)
));
```

---

### Test Output

```
[==========] Running 32 tests from 6 test suites.
[----------] 6 tests from CalculatorTest
[ RUN      ] CalculatorTest.AddPositiveNumbers
[       OK ] CalculatorTest.AddPositiveNumbers (0 ms)
[ RUN      ] CalculatorTest.DivideByZeroThrows
[       OK ] CalculatorTest.DivideByZeroThrows (0 ms)
...
[----------] 32 tests from 6 test suites ran. (2 ms total)
[  PASSED  ] 32 tests.
```

On failure:
```
[ FAILED  ] StackTest.PopReturnsLastPushed (0 ms)
test_main.cpp:42: Failure
Expected equality of these values:
  s.pop()
    Which is: 20
  30
```

---

### Testing Strategy for C++

1. **Unit test every public method** with normal inputs, edge cases, and error cases.
2. **Use fixtures** (`TEST_F`) when you need the same object in multiple tests.
3. **Use parameterized tests** when you have the same test logic with different inputs.
4. **Test exception types** with `EXPECT_THROW`. Test exception messages by catching manually.
5. **Use `ASSERT_*`** when a null pointer or out-of-bounds access would crash the test runner.

---

## Try It

1. Compile and run the tests: `g++ test_main.cpp -std=c++20 -lgtest -lgtest_main -pthread -o tests && ./tests`
2. Add a `Calculator::modulo(int a, int b)` method in `main.cpp` and write at least 5 tests for it in `test_main.cpp`.
3. Add a parameterized test suite `IsPalindromeTest` with 6 test cases (3 palindromes, 3 non-palindromes).
4. Set up the CMakeLists.txt shown above. Build and run with `cmake` and `ctest`.
5. Run `./tests --gtest_repeat=100` on a test that has any randomness. Verify it passes every time.

---

## Summary

| Concept | gtest syntax |
|---------|-------------|
| Simple test | `TEST(Suite, Name) { ... }` |
| Test with fixture | `TEST_F(FixtureClass, Name) { ... }` |
| Parameterized test | `TEST_P(FixtureClass, Name)` + `INSTANTIATE_TEST_SUITE_P(...)` |
| Equality | `EXPECT_EQ`, `EXPECT_DOUBLE_EQ`, `EXPECT_NEAR` |
| Exception | `EXPECT_THROW(expr, ExceptionType)` |
| Boolean | `EXPECT_TRUE`, `EXPECT_FALSE` |
| Stop on failure | `ASSERT_*` instead of `EXPECT_*` |
| Compile | `g++ test.cpp -std=c++20 -lgtest -lgtest_main -pthread -o tests` |
