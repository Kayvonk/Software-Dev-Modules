# File Processor

## What You'll Learn

- How to traverse a directory tree with `pathlib.Path.rglob`
- How to handle real-world file errors gracefully (permissions, encoding)
- `collections.Counter` for word frequency analysis
- String formatting to produce aligned output tables
- A simple progress indicator using `\r` (no third-party libraries)
- `@dataclass` for structured result objects

## Explanation

File processing scripts are among the first "real" tools developers write at
a new job. The key skills are recursive directory traversal, defensive I/O
error handling, and turning raw data into readable output.

This tool finds every `.txt` file in a directory tree, measures it, and prints
a summary sorted by word count — the kind of quick analysis you might use to
understand a documentation corpus or a batch of exported notes.

## Key Concepts

**Recursive file discovery with `pathlib`:**

```python
from pathlib import Path

directory = Path("/path/to/docs")

# rglob("*.txt") recursively finds all .txt files — no os.walk needed
txt_files = sorted(directory.rglob("*.txt"))

# Resolve makes paths absolute, removing ../ and symlink ambiguity
directory = Path(args.directory).resolve()
```

**Reading files with encoding fallback:**

```python
try:
    text = path.read_text(encoding="utf-8")
except UnicodeDecodeError:
    # latin-1 (ISO 8859-1) accepts every possible byte, so it never fails
    text = path.read_text(encoding="latin-1")
```

**Graceful error handling:**

```python
try:
    text = path.read_text(encoding="utf-8")
except PermissionError:
    return FileStats(path=path, error="Permission denied")
except OSError as e:
    return FileStats(path=path, error=f"OS error: {e.strerror}")
```

Always catch specific exceptions, not bare `except:`. Store the error in
the result object rather than printing it immediately — this lets the
formatting layer decide how to present it.

**Word frequency with `collections.Counter`:**

```python
from collections import Counter

words   = text.lower().split()
counter = Counter(words)
top5    = counter.most_common(5)
# → [("the", 42), ("python", 31), ("data", 28), ...]
```

**Filtering stopwords:**

```python
STOPWORDS = {"the", "a", "an", "and", "or", ...}

meaningful = [
    word.strip(".,!?;:'\"")
    for word in words
    if word not in STOPWORDS and word.isalpha()
]
```

**In-place progress indicator:**

```python
def show_progress(current, total, width=30):
    pct    = current / total
    filled = int(width * pct)
    bar    = "█" * filled + "░" * (width - filled)
    # \r moves the cursor back to the start of the line — no newline
    print(f"\r  [{bar}] {current}/{total}", end="", flush=True)
    if current == total:
        print()   # newline to end the line
```

**Dynamic column-width table:**

```python
name_w = max(len(r.name) for r in results)   # widest filename
header = f"{'Filename':<{name_w}}  {'Lines':>6}  {'Words':>7}"

for r in results:
    print(f"{r.name:<{name_w}}  {r.line_count:>6,}  {r.word_count:>7,}")
```

The `:<{width}` format specifier left-aligns with a dynamic width.
The `:>6,` specifier right-aligns with a thousands separator.

**`@dataclass` for result objects:**

```python
from dataclasses import dataclass, field

@dataclass
class FileStats:
    path:       Path
    line_count: int = 0
    word_count: int = 0
    error:      str | None = None

# No __init__ needed — dataclass generates it automatically
stats = FileStats(path=p, line_count=10, word_count=50)
```

## Try It

Create some test files first:

```bash
echo "Hello world this is a test file with some words" > test1.txt
echo "Another file with different content and more words here" > test2.txt
```

Then run the tool:

```bash
python main.py .
python main.py . --top 3
python main.py . --min-words 10
```

## Summary

| Technique | Used for |
|---|---|
| `Path.rglob("*.txt")` | Recursive file discovery |
| `encoding="latin-1"` fallback | Handling binary or unknown-encoding files |
| `PermissionError` / `OSError` | Defensive I/O error handling |
| `collections.Counter` | Word frequency counting |
| `\r` in `print()` | In-place progress indicator |
| `@dataclass` | Structured result container |
| `f"{val:>{width},}"` | Right-aligned, comma-formatted numbers |

The pattern here — discover, process with error capture, format results —
applies to almost every file-processing script you'll ever write.
