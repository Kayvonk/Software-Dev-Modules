# Control Flow

## What You'll Learn

- How `if / elif / else` lets your program make decisions
- The difference between `==` (equality) and `is` (identity)
- Truthy and falsy values and why they matter in conditions
- Short-circuit evaluation: how `and` and `or` can skip evaluation
- `match / case` — Python 3.10's structural pattern matching

---

## Explanation

A program without control flow executes exactly the same steps every time. Control flow lets code respond to data: take this path if the user is logged in, take that path if they're not.

Python's approach is distinctive: **indentation defines blocks**. No curly braces. Consistent 4-space indentation is both the convention and the syntax.

---

## Key Concepts

### if / elif / else

```python
score = 85

if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
else:
    grade = "F"
```

Python evaluates conditions in order and executes only the **first** matching branch. All others are skipped.

### == vs is

`==` compares **values**. `is` compares **identity** (whether two names point to the exact same object in memory).

```python
a = [1, 2, 3]
b = [1, 2, 3]
a == b   # True  — same values
a is b   # False — different list objects

# Use 'is' only for: None, True, False
x = None
if x is None:    # correct
    pass
if x == None:    # works, but style guides prefer 'is None'
    pass
```

### Truthy and Falsy

Every Python value has a boolean interpretation. Falsy values:

```
None    0    0.0    ""    []    {}    set()    ()
```

This enables clean, idiomatic code:

```python
users = get_users()
if users:                    # instead of: if len(users) > 0:
    process(users)

name = input_name or "Guest" # if input_name is empty, use "Guest"
```

### Logical Operators

```python
# and: True only if both are True
# or:  True if at least one is True
# not: flips True/False

age = 20
has_id = True

if age >= 18 and has_id:
    print("Entry allowed")

if age < 13 or not has_id:
    print("Cannot enter")
```

### Short-Circuit Evaluation

`and` stops at the **first False** value (no point checking the rest).  
`or` stops at the **first True** value.

```python
# Safe: if user is None, user.name is never evaluated
if user is not None and user.name == "Alice":
    ...

# Default value pattern
config_name = env_var or default_name   # use env_var if truthy, else default_name
```

### match / case (Python 3.10+)

```python
match command:
    case "quit":
        sys.exit()
    case "help":
        show_help()
    case "go" | "move":        # OR pattern
        do_move()
    case _:                    # wildcard — matches anything
        print("Unknown command")
```

Much more powerful than a simple switch: it can destructure tuples, match types, and bind variables:

```python
match point:
    case (0, 0):       return "origin"
    case (x, 0):       return f"x-axis at {x}"
    case (x, y):       return f"point ({x}, {y})"
```

### Conditional Expression (ternary)

```python
# value_if_true if condition else value_if_false
result = "even" if n % 2 == 0 else "odd"
```

Keep it simple — if the condition or values are complex, use a regular if/else block.

---

## Try It

```bash
python main.py
```

In the REPL:

```python
>>> 0 or "default"
'default'
>>> [] and "never reached"
[]
>>> bool([]) 
False
>>> "a" if True else "b"
'a'
```

---

## Summary

- `if / elif / else` directs execution based on conditions; only one branch runs
- `==` checks values; `is` checks identity — use `is` only for `None`, `True`, `False`
- Falsy values: `None`, `0`, `""`, `[]`, `{}` — everything else is truthy
- `and` and `or` short-circuit: the right side may not be evaluated
- `match / case` (Python 3.10+) is a powerful alternative to chains of if/elif
- The ternary `x if condition else y` is great for simple one-line decisions
