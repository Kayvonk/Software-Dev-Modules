// =====================================================
// Unit Testing in C++ — the code under test
//
// This file contains the classes and functions we will test
// with Google Test in test_main.cpp.
//
// Note: In a real project, classes would be in .h/.cpp files.
// We put everything in one file here for simplicity.
// =====================================================

#pragma once

#include <algorithm>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

// =====================================================
// Stack<T> — a LIFO data structure
// =====================================================

template<typename T>
class Stack {
private:
    std::vector<T> data_;

public:
    void push(const T& value) {
        data_.push_back(value);
    }

    T pop() {
        if (empty()) {
            throw std::underflow_error("Stack is empty — cannot pop");
        }
        T top = data_.back();
        data_.pop_back();
        return top;
    }

    const T& peek() const {
        if (empty()) {
            throw std::underflow_error("Stack is empty — cannot peek");
        }
        return data_.back();
    }

    bool empty() const {
        return data_.empty();
    }

    size_t size() const {
        return data_.size();
    }

    void clear() {
        data_.clear();
    }
};

// =====================================================
// Calculator
// =====================================================

class Calculator {
public:
    double add(double a, double b) {
        return a + b;
    }

    double subtract(double a, double b) {
        return a - b;
    }

    double multiply(double a, double b) {
        return a * b;
    }

    double divide(double a, double b) {
        if (b == 0.0) {
            throw std::invalid_argument("Division by zero");
        }
        return a / b;
    }

    double power(double base, int exp) {
        if (exp < 0) {
            throw std::invalid_argument("Negative exponents not supported");
        }
        double result = 1.0;
        for (int i = 0; i < exp; ++i) {
            result *= base;
        }
        return result;
    }
};

// =====================================================
// StringUtils
// =====================================================

class StringUtils {
public:
    std::string reverse(const std::string& s) {
        return std::string(s.rbegin(), s.rend());
    }

    bool is_palindrome(const std::string& s) {
        std::string lower;
        for (char c : s) {
            if (c != ' ') {
                lower += static_cast<char>(std::tolower(c));
            }
        }
        return lower == std::string(lower.rbegin(), lower.rend());
    }

    std::string to_upper(const std::string& s) {
        std::string result = s;
        std::transform(result.begin(), result.end(), result.begin(),
                       [](unsigned char c) { return std::toupper(c); });
        return result;
    }

    int count_occurrences(const std::string& haystack, const std::string& needle) {
        if (needle.empty()) return 0;
        int count = 0;
        size_t pos = 0;
        while ((pos = haystack.find(needle, pos)) != std::string::npos) {
            ++count;
            pos += needle.size();
        }
        return count;
    }

    std::string trim(const std::string& s) {
        size_t start = s.find_first_not_of(" \t\n\r");
        if (start == std::string::npos) return "";
        size_t end = s.find_last_not_of(" \t\n\r");
        return s.substr(start, end - start + 1);
    }
};

// =====================================================
// InsufficientFundsError
// =====================================================

class InsufficientFundsError : public std::runtime_error {
public:
    explicit InsufficientFundsError(const std::string& msg)
        : std::runtime_error(msg) {}
};

// =====================================================
// BankAccount
// =====================================================

class BankAccount {
    double balance_;
    int transaction_count_;

public:
    explicit BankAccount(double initial_balance = 0.0)
        : balance_(initial_balance), transaction_count_(0)
    {
        if (initial_balance < 0.0) {
            throw std::invalid_argument("Initial balance cannot be negative");
        }
    }

    double balance() const { return balance_; }
    int transaction_count() const { return transaction_count_; }

    void deposit(double amount) {
        if (amount <= 0.0) {
            throw std::invalid_argument("Deposit amount must be positive");
        }
        balance_ += amount;
        ++transaction_count_;
    }

    void withdraw(double amount) {
        if (amount <= 0.0) {
            throw std::invalid_argument("Withdrawal amount must be positive");
        }
        if (amount > balance_) {
            throw InsufficientFundsError(
                "Insufficient funds: tried to withdraw " +
                std::to_string(amount) +
                " but balance is " +
                std::to_string(balance_)
            );
        }
        balance_ -= amount;
        ++transaction_count_;
    }

    void transfer(BankAccount& target, double amount) {
        withdraw(amount);    // throws if insufficient — deposit not reached
        target.deposit(amount);
    }
};

// =====================================================
// Exercise:
// =====================================================
// 1. Add a Calculator::modulo(int a, int b) method that returns a % b.
//    Throw std::invalid_argument if b == 0.
//    Write tests covering positive, negative, and zero inputs.
//
// 2. Add a Stack<T>::contains(const T& value) method.
//    Write tests for: value in stack, value not in stack, empty stack.
//
// 3. Add a StringUtils::split(const std::string& s, char delimiter)
//    method that returns a std::vector<std::string>.
//    Test: split("a,b,c", ',') == {"a", "b", "c"}.
//
// 4. Add a BankAccount::apply_interest(double rate) method.
//    For rate = 0.05 (5%), balance should multiply by 1.05.
//    Write tests including a test for negative rate (should throw).
