# Data Structures

## What You'll Learn

- Python's four built-in collection types: `list`, `dict`, `set`, `tuple`
- When to use each one and why
- The most important methods for each type
- How to choose the right container for your data

---

## Explanation

Data structures are how you organise collections of related data. Python gives you four built-in options, each with different properties:

| Type    | Ordered | Mutable | Duplicates | Access by     |
|---------|---------|---------|------------|---------------|
| `list`  | Yes     | Yes     | Yes        | Index         |
| `dict`  | Yes*    | Yes     | No (keys)  | Key           |
| `set`   | No      | Yes     | No         | Membership    |
| `tuple` | Yes     | No      | Yes        | Index         |

*Dicts preserve insertion order since Python 3.7.

---

## Key Concepts

### list — Ordered, Mutable Sequence

```python
items = [1, 2, 3, 4, 5]

# Access
items[0]        # 1     — first element
items[-1]       # 5     — last element
items[1:3]      # [2,3] — slice

# Mutate
items.append(6)         # add to end — O(1)
items.insert(0, 0)      # insert at index — O(n)
items.pop()             # remove and return last — O(1)
items.pop(2)            # remove by index — O(n)
items.remove(3)         # remove first occurrence by value — O(n)

# Search and sort
items.index(4)          # index of value 4
items.count(2)          # count occurrences
4 in items              # membership — O(n) for lists

items.sort()            # sort in place
items.sort(key=abs, reverse=True)
sorted(items, key=len)  # returns new list
```

### dict — Key-to-Value Mapping

```python
config = {"host": "localhost", "port": 5432, "name": "mydb"}

# Access
config["host"]                    # "localhost" — KeyError if missing
config.get("user", "postgres")    # "postgres"  — safe, with default

# Mutate
config["timeout"] = 30            # add or update
del config["name"]                # delete

# Iterate
for key in config:                # iterates over keys
for key, value in config.items(): # iterates over (key, value) pairs
config.keys()                     # dict_keys view
config.values()                   # dict_values view

# Update
config.update({"port": 5433, "ssl": True})  # merge in-place
merged = {**config, **overrides}             # merge into new dict (Python 3.5+)
```

### set — Unique Items, Fast Membership

```python
a = {1, 2, 3, 4, 5}
b = {4, 5, 6, 7, 8}

# Membership — O(1)
3 in a          # True

# Set operations
a | b           # union: {1,2,3,4,5,6,7,8}
a & b           # intersection: {4,5}
a - b           # difference: {1,2,3}
a ^ b           # symmetric difference: {1,2,3,6,7,8}

# Mutation
a.add(6)
a.discard(1)    # no error if not present
a.remove(2)     # KeyError if not present

# Remove duplicates from a list
unique = list(set([1, 2, 2, 3, 3, 3]))
```

### tuple — Immutable Sequence

```python
point = (3, 4)
rgb   = (255, 128, 0)

# Access same as list
point[0]     # 3
point[1:]    # (4,)

# Can be used as dict keys (lists cannot)
grid = {(0, 0): "start", (5, 5): "end"}

# Unpacking — extremely common
x, y = point
r, g, b = rgb
first, *rest = [1, 2, 3, 4, 5]   # rest = [2, 3, 4, 5]

# Single-element tuple needs a trailing comma
single = (42,)   # NOT (42) — that's just parentheses
```

### Choosing the Right Container

```
Need to maintain order AND allow duplicates?     → list
Need fast lookup by a key?                       → dict
Need to eliminate duplicates or test membership? → set
Data should not change after creation?           → tuple
Need to look up items in a list by value often?  → convert to set or dict
```

---

## Try It

```bash
python main.py
```

In the REPL, explore:

```python
>>> {1, 2, 3} & {2, 3, 4}
{2, 3}

>>> d = {"a": 1, "b": 2}
>>> {**d, "c": 3}          # merge with new key
{'a': 1, 'b': 2, 'c': 3}

>>> from collections import Counter
>>> Counter("abracadabra")
Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
```

---

## Summary

- **list**: ordered, mutable, allows duplicates — use for sequences that change
- **dict**: key-value pairs, O(1) lookup by key — use for named data
- **set**: unordered, unique items, O(1) membership — use for deduplication and set math
- **tuple**: ordered, immutable — use for fixed records and as dict keys
- Choosing the right container matters: `x in my_list` is O(n); `x in my_set` is O(1)
