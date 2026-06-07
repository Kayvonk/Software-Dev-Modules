"""
utils.py — a simple helper module
Module 04 — Python Foundations, Lesson 08

This file demonstrates how to create your own module.
Any .py file IS a module. When another file does:
    from utils import celsius_to_fahrenheit
Python runs this file and makes the names available.

Convention: module-level names that start with _ are "private" by convention
(Python doesn't enforce this, but tools and other programmers respect it).
"""


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit.

    Formula: F = (C × 9/5) + 32
    """
    return (celsius * 9 / 5) + 32


def fahrenheit_to_celsius(fahrenheit: float) -> float:
    """Convert a temperature from Fahrenheit to Celsius.

    Formula: C = (F - 32) × 5/9
    """
    return (fahrenheit - 32) * 5 / 9


def word_count(text: str) -> dict[str, int]:
    """Count the occurrences of each word in a string.

    Words are lowercased and punctuation is stripped before counting.
    Returns a dict sorted by count (highest first).

    Example:
        word_count("the cat sat on the mat")
        → {"the": 2, "cat": 1, "sat": 1, "on": 1, "mat": 1}
    """
    # Strip common punctuation and split on whitespace
    punctuation = '.,!?;:\'"()-'
    words = text.lower().split()
    cleaned = [word.strip(punctuation) for word in words if word.strip(punctuation)]

    counts: dict[str, int] = {}
    for word in cleaned:
        counts[word] = counts.get(word, 0) + 1

    # Return sorted by count descending, then alphabetically for ties
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def is_palindrome(text: str) -> bool:
    """Return True if text reads the same forwards and backwards.

    Ignores case, spaces, and punctuation.

    Examples:
        is_palindrome("racecar")         → True
        is_palindrome("A man a plan a canal Panama") → True
        is_palindrome("hello")           → False
    """
    # Keep only alphanumeric characters, lowercase
    cleaned = "".join(char.lower() for char in text if char.isalnum())
    return cleaned == cleaned[::-1]


# ─────────────────────────────────────────────────────────────────────────────
# This block runs ONLY when this file is executed directly (python utils.py),
# NOT when it's imported. Use it for quick self-tests of the module.
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Running utils.py self-tests...\n")

    # Temperature tests
    assert celsius_to_fahrenheit(0)   == 32.0,  "0°C should be 32°F"
    assert celsius_to_fahrenheit(100) == 212.0, "100°C should be 212°F"
    assert fahrenheit_to_celsius(32)  == 0.0,   "32°F should be 0°C"
    print("Temperature conversions: OK")

    # Palindrome tests
    assert is_palindrome("racecar")                         == True
    assert is_palindrome("A man a plan a canal Panama")     == True
    assert is_palindrome("hello")                           == False
    print("Palindrome checks: OK")

    # Word count
    result = word_count("the cat sat on the mat")
    assert result["the"] == 2
    print("Word count: OK")

    print("\nAll tests passed.")
