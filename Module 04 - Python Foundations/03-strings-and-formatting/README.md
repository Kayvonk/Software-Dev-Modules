# Strings and Formatting

## What You'll Learn

- How strings are sequences of characters with indexing and slicing
- The most important string methods: `upper`, `lower`, `strip`, `split`, `join`, `replace`, `find`
- How to embed values in strings using f-strings
- Why strings are immutable and what that means practically

---

## Explanation

A string is an **immutable sequence of Unicode characters**. Unicode means Python strings can hold any character from any language in the world — English, Arabic, Chinese, emoji — all natively.

"Immutable" means you cannot change a string after it is created. Every method that seems to modify a string actually returns a **new** string. This is a feature: strings are safe to share across code because no one can secretly change them.

### Strings as Sequences

Because a string is a sequence, you can index into it and slice it — exactly like a list:

```python
s = "Python"
s[0]      # 'P'       — first character
s[-1]     # 'n'       — last character
s[2:5]    # 'tho'     — characters at index 2, 3, 4
s[::-1]   # 'nohtyP'  — reversed
len(s)    # 6
```

The `in` operator checks membership:

```python
"Py" in "Python"   # True
"java" in "Python" # False
```

---

## Key Concepts

### Essential String Methods

```python
s = "  Hello, World!  "

s.upper()                # "  HELLO, WORLD!  "
s.lower()                # "  hello, world!  "
s.strip()                # "Hello, World!"    — removes surrounding whitespace
s.replace("World", "Python")  # "  Hello, Python!  "
s.find("World")          # 9   — index of first match, or -1
s.startswith("  Hello")  # True
s.endswith("!  ")        # True
s.split(",")             # ["  Hello", " World!  "]
```

### split() and join() — Two Sides of the Same Coin

```python
# Split: one string → list of strings
csv = "alice,bob,charlie"
names = csv.split(",")         # ["alice", "bob", "charlie"]

# Join: list of strings → one string
result = " | ".join(names)     # "alice | bob | charlie"
```

`join()` syntax is backwards at first: the separator goes on the left. Think of it as "join these items, placing this between each pair."

### F-Strings (the modern standard)

```python
name = "Alice"
score = 95.5

f"Name: {name}"              # "Name: Alice"
f"Score: {score:.1f}"        # "Score: 95.5"   (1 decimal place)
f"Score: {score:8.1f}"       # "Score:     95.5" (right-aligned, width 8)
f"{score:.0%}"               # "96%"
f"{42:#010b}"                # "0b00101010"     (binary with prefix, width 10)
```

Format spec syntax: `{value:width.precision type}` where type is `f` (float), `d` (int), `s` (string), `e` (scientific), `%` (percent), `x` (hex).

### Raw Strings

Use `r""` when the string contains backslashes you don't want treated as escape sequences:

```python
# Without r: \n is a newline, \t is a tab
path = "C:\new_folder\tab_data"    # broken — \n and \t are escape sequences

# With r: backslashes are literal
path = r"C:\new_folder\tab_data"   # correct
```

### Multiline Strings

```python
message = """
Dear Alice,

Thank you for your message.

Regards,
Bob
"""
```

Triple-quoted strings preserve newlines and indentation exactly as written.

### Immutability in Practice

```python
s = "hello"
s[0] = "H"          # TypeError! Strings are immutable.

# The correct approach: create a new string
s = "H" + s[1:]     # "Hello"
# or
s = s.capitalize()  # "Hello"
```

For building strings in a loop, collect pieces in a list and `join()` at the end — much more efficient than repeated `+=`:

```python
# Slow O(n²) — creates a new string each iteration
result = ""
for word in words:
    result += word + " "

# Fast O(n) — one allocation at the end
result = " ".join(words)
```

---

## Try It

Run `python main.py` and observe the output.

Then try these in the REPL:

```python
>>> "racecar"[::-1] == "racecar"    # palindrome check
True
>>> "  spaces  ".strip()
'spaces'
>>> "{:,}".format(1_000_000)        # number with comma separator
'1,000,000'
>>> "ha" * 3                        # string repetition
'hahaha'
```

---

## Summary

- Strings are immutable sequences of Unicode characters
- Index with `s[i]`, slice with `s[start:stop:step]`, check length with `len(s)`
- Key methods: `upper/lower`, `strip`, `split/join`, `replace`, `find`, `startswith/endswith`
- F-strings (`f"..."`) are the modern, readable way to format strings
- Use `r"..."` for paths and regex patterns to avoid backslash headaches
- Build strings from a list with `"".join(parts)` — never concatenate in a loop
