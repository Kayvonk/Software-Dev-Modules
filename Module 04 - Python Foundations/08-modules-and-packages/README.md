# Modules and Packages

## What You'll Learn

- What a module is and how Python finds them
- Three import styles and when to use each
- Key standard library modules: `math`, `datetime`, `os`, `sys`, `json`, `pathlib`, `random`
- How to create and import your own module
- The `if __name__ == "__main__"` guard and why it matters

---

## Explanation

Python's slogan is "batteries included" — the standard library ships with Python and gives you tools for almost anything: file handling, networking, JSON parsing, date arithmetic, random numbers, data structures, testing, and much more.

A **module** is simply a `.py` file. A **package** is a directory of modules with an `__init__.py` file (though namespace packages don't even need that anymore). When you write `import json`, Python finds `json.py` (or the compiled equivalent) somewhere on `sys.path` and makes its contents available to you.

---

## Key Concepts

### Three Import Styles

```python
# Style 1: import the whole module — use as a namespace
import math
math.sqrt(16)     # clear: sqrt comes from math

# Style 2: import specific names — no prefix needed
from datetime import datetime, timedelta
datetime.now()

# Style 3: alias — rename to avoid conflicts or shorten long names
import numpy as np
import matplotlib.pyplot as plt
```

Prefer style 1 for clarity when a module's name is short and meaningful. Prefer style 2 for frequently used names. Avoid `from module import *` — it pollutes the namespace unpredictably.

### How Python Finds Modules

Python searches `sys.path` in order:
1. The directory containing the script (or current directory)
2. Standard library directories
3. Directories from `PYTHONPATH` environment variable
4. Third-party package directories (inside `site-packages`)

```python
import sys
print(sys.path)   # see the full search path
```

### Standard Library Highlights

```python
import math
math.pi           # 3.14159...
math.sqrt(25)     # 5.0
math.ceil(4.1)    # 5
math.floor(4.9)   # 4
math.log(math.e)  # 1.0

from datetime import datetime, timedelta
datetime.now()
datetime.now().strftime("%Y-%m-%d")
datetime.now() + timedelta(days=7)

import os
os.getcwd()                          # current working directory
os.path.join("src", "main.py")      # platform-safe path joining
os.path.exists("file.txt")

from pathlib import Path              # modern, OO path handling
p = Path("src") / "main.py"
p.exists(), p.suffix, p.stem, p.parent

import json
json.dumps({"key": "value"})          # dict → JSON string
json.loads('{"key": "value"}')        # JSON string → dict

import random
random.randint(1, 10)
random.choice(["a", "b", "c"])
random.shuffle(my_list)               # in-place
```

### Creating Your Own Module

Any `.py` file is a module. Put reusable functions in a separate file:

```python
# utils.py
def celsius_to_fahrenheit(c):
    return (c * 9/5) + 32
```

```python
# main.py — same directory
from utils import celsius_to_fahrenheit
print(celsius_to_fahrenheit(100))   # 212.0
```

### if __name__ == "__main__"

When Python runs a file **directly**, `__name__` is set to `"__main__"`.  
When Python **imports** a file, `__name__` is set to the module's name.

```python
# utils.py

def celsius_to_fahrenheit(c):
    return (c * 9/5) + 32

if __name__ == "__main__":
    # This block only runs when you do: python utils.py
    # It does NOT run when someone does: import utils
    print(celsius_to_fahrenheit(100))
```

This guard prevents your module's test/demo code from running when someone imports it.

---

## Try It

```bash
python main.py
python utils.py   # runs the self-test block
```

Explore the standard library:

```python
>>> import this           # The Zen of Python
>>> import antigravity    # an easter egg
>>> dir(math)             # see everything in the math module
>>> help(str.split)       # read the docs for any function
```

---

## Summary

- A module is any `.py` file; a package is a directory of modules
- `import module` (namespace), `from module import name` (direct), and aliases
- Python searches `sys.path` to find modules — the current directory is checked first
- The standard library has everything: `math`, `os`, `json`, `datetime`, `pathlib`, `random`, `sys`, and ~300 more
- Any `.py` file you create can be imported as a module
- `if __name__ == "__main__":` separates "importable library code" from "run this script" code
