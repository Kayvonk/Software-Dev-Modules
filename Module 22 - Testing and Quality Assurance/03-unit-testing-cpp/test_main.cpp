// =====================================================
// Google Test unit tests for main.cpp
//
// Compile:
//   g++ test_main.cpp -std=c++20 -lgtest -lgtest_main -pthread -o tests
//   ./tests
//
// Or with CMake (see README.md for CMakeLists.txt)
//
// Or with vcpkg + CMake on Windows:
//   vcpkg install gtest
//   cmake -DCMAKE_TOOLCHAIN_FILE=<vcpkg-root>/scripts/buildsystems/vcpkg.cmake ..
// =====================================================

#include <gtest/gtest.h>
#include "main.cpp"   // include directly for this single-file example

// =====================================================
// Calculator Tests
// =====================================================

// TEST_F uses a fixture class that inherits from ::testing::Test
// The fixture's SetUp() runs before each test.
class CalculatorTest : public ::testing::Test {
protected:
    Calculator calc;  // shared across all tests in this fixture

    void SetUp() override {
        // Called before each TEST_F — calc is already default-constructed above
        // We could re-initialise it here if needed
    }
};

TEST_F(CalculatorTest, AddPositiveNumbers) {
    EXPECT_DOUBLE_EQ(calc.add(2, 3), 5.0);
}

TEST_F(CalculatorTest, AddNegativeNumbers) {
    EXPECT_DOUBLE_EQ(calc.add(-1, -1), -2.0);
}

TEST_F(CalculatorTest, AddFloats) {
    // EXPECT_NEAR for floating-point: |actual - expected| < abs_error
    EXPECT_NEAR(calc.add(0.1, 0.2), 0.3, 1e-9);
}

TEST_F(CalculatorTest, SubtractPositiveNumbers) {
    EXPECT_DOUBLE_EQ(calc.subtract(10, 3), 7.0);
}

TEST_F(CalculatorTest, MultiplyNumbers) {
    EXPECT_DOUBLE_EQ(calc.multiply(4, 5), 20.0);
}

TEST_F(CalculatorTest, DividePositiveNumbers) {
    EXPECT_DOUBLE_EQ(calc.divide(10, 2), 5.0);
}

TEST_F(CalculatorTest, DivideReturnsDecimal) {
    EXPECT_NEAR(calc.divide(7, 2), 3.5, 1e-9);
}

TEST_F(CalculatorTest, DivideByZeroThrows) {
    // EXPECT_THROW: the expression must throw the given exception type
    EXPECT_THROW(calc.divide(10, 0), std::invalid_argument);
}

TEST_F(CalculatorTest, DivideByZeroThrowsWithMessage) {
    // EXPECT_THROW doesn't check the message — we need to catch manually
    try {
        calc.divide(10, 0);
        FAIL() << "Expected std::invalid_argument";
    } catch (const std::invalid_argument& e) {
        EXPECT_STREQ(e.what(), "Division by zero");
    }
}

TEST_F(CalculatorTest, PowerPositiveExponent) {
    EXPECT_DOUBLE_EQ(calc.power(2, 10), 1024.0);
}

TEST_F(CalculatorTest, PowerZeroExponent) {
    EXPECT_DOUBLE_EQ(calc.power(5, 0), 1.0);
}

TEST_F(CalculatorTest, PowerNegativeExponentThrows) {
    EXPECT_THROW(calc.power(2, -1), std::invalid_argument);
}


// =====================================================
// Parameterized Tests — AddTest
// =====================================================
// ::testing::TestWithParam<T> lets us run the same test
// with different parameter values.

struct AddTestCase {
    double a;
    double b;
    double expected;
};

class AddTest : public ::testing::TestWithParam<AddTestCase> {};

TEST_P(AddTest, AddCorrectly) {
    // GetParam() returns the current AddTestCase struct
    auto [a, b, expected] = GetParam();
    EXPECT_NEAR(Calculator().add(a, b), expected, 1e-9);
}

// INSTANTIATE_TEST_SUITE_P provides the test cases
INSTANTIATE_TEST_SUITE_P(
    AddCases,
    AddTest,
    ::testing::Values(
        AddTestCase{1.0, 2.0, 3.0},
        AddTestCase{-1.0, -1.0, -2.0},
        AddTestCase{0.0, 0.0, 0.0},
        AddTestCase{0.1, 0.2, 0.3},
        AddTestCase{100.0, -50.0, 50.0}
    )
);


// =====================================================
// Stack<int> Tests
// =====================================================

// Simple TEST() — no fixture, just a function
TEST(StackTest, StartsEmpty) {
    Stack<int> s;
    EXPECT_TRUE(s.empty());
    EXPECT_EQ(s.size(), 0u);
}

TEST(StackTest, PushIncreasesSize) {
    Stack<int> s;
    s.push(1);
    EXPECT_EQ(s.size(), 1u);
    s.push(2);
    EXPECT_EQ(s.size(), 2u);
}

TEST(StackTest, PopReturnsLastPushed) {
    Stack<int> s;
    s.push(10);
    s.push(20);
    s.push(30);
    EXPECT_EQ(s.pop(), 30);   // LIFO
    EXPECT_EQ(s.pop(), 20);
    EXPECT_EQ(s.pop(), 10);
}

TEST(StackTest, PopDecreasesSize) {
    Stack<int> s;
    s.push(1);
    s.push(2);
    s.pop();
    EXPECT_EQ(s.size(), 1u);
}

TEST(StackTest, PopEmptyThrowsUnderflowError) {
    Stack<int> s;
    EXPECT_THROW(s.pop(), std::underflow_error);
}

TEST(StackTest, PeekReturnsTopWithoutRemoving) {
    Stack<int> s;
    s.push(42);
    EXPECT_EQ(s.peek(), 42);
    EXPECT_EQ(s.size(), 1u);   // size unchanged — peek does not pop
}

TEST(StackTest, PeekEmptyThrows) {
    Stack<int> s;
    EXPECT_THROW(s.peek(), std::underflow_error);
}

TEST(StackTest, ClearEmptiesStack) {
    Stack<int> s;
    s.push(1); s.push(2); s.push(3);
    s.clear();
    EXPECT_TRUE(s.empty());
}

// Templated test — works with any type
TEST(StackTest, WorksWithStrings) {
    Stack<std::string> s;
    s.push("hello");
    s.push("world");
    EXPECT_EQ(s.pop(), "world");
    EXPECT_EQ(s.pop(), "hello");
}


// =====================================================
// StringUtils Tests
// =====================================================

class StringUtilsTest : public ::testing::Test {
protected:
    StringUtils utils;
};

TEST_F(StringUtilsTest, ReverseSimpleString) {
    EXPECT_EQ(utils.reverse("hello"), "olleh");
}

TEST_F(StringUtilsTest, ReverseEmptyString) {
    EXPECT_EQ(utils.reverse(""), "");
}

TEST_F(StringUtilsTest, ReverseSingleChar) {
    EXPECT_EQ(utils.reverse("a"), "a");
}

TEST_F(StringUtilsTest, IsPalindromeTrue) {
    EXPECT_TRUE(utils.is_palindrome("racecar"));
}

TEST_F(StringUtilsTest, IsPalindromeFalse) {
    EXPECT_FALSE(utils.is_palindrome("hello"));
}

TEST_F(StringUtilsTest, IsPalindromeIgnoresCase) {
    EXPECT_TRUE(utils.is_palindrome("Racecar"));
}

TEST_F(StringUtilsTest, IsPalindromeIgnoresSpaces) {
    EXPECT_TRUE(utils.is_palindrome("A man a plan a canal Panama"));
}

TEST_F(StringUtilsTest, CountOccurrences) {
    EXPECT_EQ(utils.count_occurrences("the cat sat on the mat", "the"), 2);
}

TEST_F(StringUtilsTest, CountOccurrencesNotFound) {
    EXPECT_EQ(utils.count_occurrences("hello", "xyz"), 0);
}

TEST_F(StringUtilsTest, TrimWhitespace) {
    EXPECT_EQ(utils.trim("  hello  "), "hello");
}

TEST_F(StringUtilsTest, TrimAllWhitespace) {
    EXPECT_EQ(utils.trim("   "), "");
}


// =====================================================
// BankAccount Tests
// =====================================================

class BankAccountTest : public ::testing::Test {
protected:
    BankAccount account{100.0};    // fresh $100 account for each test
    BankAccount empty_account{0.0};
};

TEST_F(BankAccountTest, InitialBalance) {
    EXPECT_DOUBLE_EQ(account.balance(), 100.0);
}

TEST_F(BankAccountTest, NegativeInitialBalanceThrows) {
    EXPECT_THROW(BankAccount(-100.0), std::invalid_argument);
}

TEST_F(BankAccountTest, DepositIncreasesBalance) {
    account.deposit(50.0);
    EXPECT_DOUBLE_EQ(account.balance(), 150.0);
}

TEST_F(BankAccountTest, DepositZeroThrows) {
    EXPECT_THROW(account.deposit(0.0), std::invalid_argument);
}

TEST_F(BankAccountTest, WithdrawDecreasesBalance) {
    account.withdraw(30.0);
    EXPECT_DOUBLE_EQ(account.balance(), 70.0);
}

TEST_F(BankAccountTest, WithdrawInsufficientFundsThrows) {
    EXPECT_THROW(account.withdraw(200.0), InsufficientFundsError);
}

TEST_F(BankAccountTest, TransferMovesMoney) {
    account.transfer(empty_account, 30.0);
    EXPECT_DOUBLE_EQ(account.balance(), 70.0);
    EXPECT_DOUBLE_EQ(empty_account.balance(), 30.0);
}

TEST_F(BankAccountTest, TransferInsufficientFundsDoesNotAffectTarget) {
    try {
        account.transfer(empty_account, 200.0);
    } catch (const InsufficientFundsError&) {
        // expected
    }
    // Target must be unchanged
    EXPECT_DOUBLE_EQ(empty_account.balance(), 0.0);
}


// =====================================================
// EXPECT vs ASSERT
// =====================================================
// EXPECT_*: records failure but continues test execution
// ASSERT_*: records failure and STOPS test execution immediately
//
// Use ASSERT when continuing after failure makes no sense
// (e.g., if the object is null, dereferencing it would crash)

TEST(ExpectVsAssert, DemonstrateExpect) {
    Calculator calc;
    // Both EXPECT lines run even if the first fails
    EXPECT_DOUBLE_EQ(calc.add(1, 2), 3.0);
    EXPECT_DOUBLE_EQ(calc.add(2, 2), 4.0);  // still runs
}

TEST(ExpectVsAssert, DemonstrateAssert) {
    std::vector<int> vec = {1, 2, 3};
    ASSERT_FALSE(vec.empty());   // if vec is empty, stop — don't access vec[0]
    EXPECT_EQ(vec[0], 1);        // only runs if ASSERT passed
}


// =====================================================
// main — run all tests
// =====================================================

int main(int argc, char** argv) {
    ::testing::InitGoogleTest(&argc, argv);
    return RUN_ALL_TESTS();
}

// If you link against gtest_main (not gtest), you do NOT need this main().
// The gtest_main library provides it for you.
// Compile with -lgtest_main instead of -lgtest to use it.
