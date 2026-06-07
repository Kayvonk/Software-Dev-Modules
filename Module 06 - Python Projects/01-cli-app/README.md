# CLI App — Task Manager

## What You'll Learn

- How to structure a real command-line application
- `argparse` subcommands (`add`, `list`, `done`, `delete`)
- Persistent storage with JSON files
- `pathlib.Path` for cross-platform file handling
- ANSI escape codes for coloured terminal output (no third-party libraries)

## Explanation

Most scripts grow into CLI tools. The key to keeping them maintainable is
separating concerns from the start:

1. **Argument parsing** — `argparse` validates user input and routes to handlers
2. **Storage** — pure functions that read and write JSON
3. **Command handlers** — one function per subcommand, each focused on one job
4. **Display** — formatting functions that turn data into readable output

`argparse` subcommands let users write `python main.py add "task"` instead of
`python main.py --command add --text "task"`. Each subcommand has its own
argument definition and its own handler function.

## Key Concepts

**Subcommand structure:**

```python
import argparse

parser = argparse.ArgumentParser(prog="tasks")
subparsers = parser.add_subparsers(dest="command")
subparsers.required = True

# Each subcommand gets its own sub-parser
p_add = subparsers.add_parser("add", help="add a new task")
p_add.add_argument("text", nargs="+")    # one or more words
p_add.set_defaults(func=cmd_add)         # register the handler

args = parser.parse_args()
args.func(args)      # dispatch: calls cmd_add(args) or whichever subcommand
```

**Persistent JSON storage:**

```python
from pathlib import Path
import json

TASKS_FILE = Path(__file__).parent / "tasks.json"
# __file__ is the script's own path — storage is relative to the script,
# not to wherever the user runs it from.

def load_tasks() -> list[dict]:
    if not TASKS_FILE.exists():
        return []
    return json.loads(TASKS_FILE.read_text(encoding="utf-8"))

def save_tasks(tasks: list[dict]) -> None:
    TASKS_FILE.write_text(
        json.dumps(tasks, indent=2),
        encoding="utf-8",
    )
```

**ANSI colour codes:**

```python
class Color:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    RED    = "\033[31m"
    GREEN  = "\033[32m"
    YELLOW = "\033[33m"
    CYAN   = "\033[36m"

def colored(text, *codes):
    return "".join(codes) + text + Color.RESET

print(colored("Done!", Color.GREEN, Color.BOLD))
```

ANSI codes are supported natively on Linux and macOS. On Windows 10+,
call `SetConsoleMode` via `ctypes` to enable VT processing (see `main.py`).

**Defensive data handling:**

```python
def load_tasks():
    try:
        return json.loads(TASKS_FILE.read_text())
    except (json.JSONDecodeError, OSError) as e:
        print(f"Warning: {e}")
        return []         # graceful fallback rather than a crash
```

**Unique, always-increasing IDs:**

```python
def next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1
```

Using `default=0` handles the empty list case. IDs never decrease even if you
delete tasks — this prevents confusion about which ID referred to which task.

## Try It

```bash
python main.py add "Buy groceries"
python main.py add "Write the report"
python main.py add "Call dentist"
python main.py list
python main.py done 1
python main.py list
python main.py delete 2
python main.py list
python main.py clear
```

Inspect `tasks.json` after each command to see what the storage looks like.

## Summary

| Component | Tool used | Why |
|---|---|---|
| Argument parsing | `argparse` | Built-in, handles validation and help text |
| Storage format | `json` | Human-readable, no external library |
| File paths | `pathlib.Path` | Cross-platform, object-oriented |
| Colour output | ANSI codes | No dependencies, works everywhere modern |
| Dispatch | `set_defaults(func=...)` | Routes subcommands without a long if/elif chain |

Real CLI tools in production use the same structure — the `git`, `docker`, and
`aws` CLIs all use subcommand dispatch with per-command argument definitions.
