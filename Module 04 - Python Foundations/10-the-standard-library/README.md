# The Standard Library

## What You'll Learn

- Python's "batteries included" philosophy
- `os`: working with the operating system and file paths
- `sys`: interacting with the Python interpreter
- `json`: serialising and deserialising structured data
- `datetime`: working with dates, times, and durations
- `pathlib`: modern object-oriented path handling
- `random`: generating random numbers and making random choices
- `collections`: Counter, defaultdict, deque, namedtuple

---

## Explanation

Python ships with approximately 300 standard library modules. They cover everything from file I/O and networking to cryptography, data structures, testing, and parsing. You never `pip install` them — they're ready the moment you install Python.

The philosophy: the standard library should handle the 80% of common tasks so you can focus on the 20% that's unique to your problem.

---

## Key Concepts

### os — Operating System Interface

```python
import os

os.getcwd()                           # current working directory
os.listdir(".")                       # list directory contents
os.path.join("src", "main.py")        # safe path construction
os.path.exists("file.txt")
os.path.basename("/a/b/c.txt")        # "c.txt"
os.path.dirname("/a/b/c.txt")         # "/a/b"
os.environ.get("HOME", "/tmp")        # environment variables (with default)
os.cpu_count()                        # number of CPU cores
```

### sys — Interpreter Interface

```python
import sys

sys.version                           # "3.12.0 ..."
sys.version_info                      # sys.version_info(major=3, minor=12, ...)
sys.platform                          # "linux", "darwin", "win32"
sys.argv                              # ["script.py", "arg1", "arg2"]
sys.path                              # module search path
sys.exit(0)                           # exit with success (0) or failure (1+)
```

### json — Data Serialisation

```python
import json

# Python → JSON string
json.dumps({"name": "Alice", "scores": [1, 2, 3]})
json.dumps(data, indent=2)            # pretty-printed

# JSON string → Python
json.loads('{"name": "Alice"}')

# File I/O
with open("data.json", "w") as f:
    json.dump(data, f, indent=2)

with open("data.json", "r") as f:
    data = json.load(f)
```

JSON type mapping: `null↔None`, `true/false↔True/False`, `number↔int/float`, `string↔str`, `array↔list`, `object↔dict`.

### datetime — Dates and Times

```python
from datetime import datetime, date, timedelta

datetime.now()                                      # current date and time
date.today()                                        # current date only
datetime.strptime("2024-01-15", "%Y-%m-%d")         # parse string → datetime
datetime.now().strftime("%Y-%m-%d %H:%M")           # format → string

# Arithmetic
date.today() + timedelta(days=7)                    # one week from now
end - start                                         # timedelta object
(end - start).days                                  # integer number of days

# Common format codes: %Y year, %m month, %d day, %H hour, %M minute, %S second
# %A weekday name, %B month name
```

### pathlib — Modern Paths

```python
from pathlib import Path

p = Path("src") / "main.py"          # / operator joins paths safely
p.exists()
p.read_text(encoding="utf-8")        # read entire file
p.write_text("content", encoding="utf-8")
p.stem, p.suffix, p.name, p.parent
p.unlink()                           # delete file
Path.home()                          # user's home directory
list(Path(".").glob("*.py"))         # find .py files
list(Path(".").rglob("*.py"))        # recursive search
```

### random — Randomness

```python
import random

random.randint(1, 6)                 # int in [1, 6] inclusive
random.random()                      # float in [0.0, 1.0)
random.uniform(0.5, 2.5)            # float in [a, b]
random.choice(["a", "b", "c"])      # one random item
random.sample(items, k=3)           # k unique items (no replacement)
random.shuffle(my_list)             # shuffle in place
random.choices(items, weights=[0.5, 0.3, 0.2], k=10)  # weighted, with replacement

random.seed(42)                     # set seed for reproducible results
```

### collections — Specialised Containers

```python
from collections import Counter, defaultdict, deque, namedtuple

# Counter: count occurrences
c = Counter(["a", "b", "a", "c", "a", "b"])   # {'a': 3, 'b': 2, 'c': 1}
c.most_common(2)                               # [('a', 3), ('b', 2)]

# defaultdict: dict with automatic default values
from collections import defaultdict
groups = defaultdict(list)
for name, score in data:
    groups[name].append(score)   # no KeyError on first access

# deque: double-ended queue, O(1) append/pop from both ends
q = deque(maxlen=5)   # fixed-size sliding window
q.append(1); q.appendleft(0)   # add to right/left
q.pop(); q.popleft()            # remove from right/left

# namedtuple: tuple with named fields
Point = namedtuple("Point", ["x", "y"])
p = Point(3, 4)
p.x, p.y          # named access
```

---

## Try It

```bash
python main.py
```

Explore in the REPL:

```python
>>> import this                      # the Zen of Python
>>> import calendar; calendar.prmonth(2025, 1)
>>> from collections import Counter
>>> Counter("mississippi")
Counter({'s': 4, 'i': 4, 'p': 2, 'm': 1})
```

---

## Summary

- Python's standard library covers OS access (`os`, `sys`), data exchange (`json`), time (`datetime`), paths (`pathlib`), randomness (`random`), and specialised containers (`collections`)
- No installation needed — these are built into Python
- `json.dumps/loads` for strings; `json.dump/load` for files
- `pathlib.Path` with the `/` operator is cleaner than `os.path.join`
- `datetime.strptime` parses strings; `strftime` formats datetimes
- `collections.Counter` counts, `defaultdict` auto-initialises, `deque` is an efficient queue
