"""
Lesson 01: CLI App — Task Manager
Module 06 — Python Projects

A complete command-line task manager that demonstrates:
  - argparse subcommands
  - Persistent JSON storage
  - pathlib.Path for cross-platform file handling
  - ANSI colour codes for readable terminal output (no third-party libs)

Usage:
    python main.py add "Buy groceries"
    python main.py list
    python main.py done 1
    python main.py delete 2
    python main.py clear
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


# ─────────────────────────────────────────────────────────────────────────────
# ANSI colour helpers — no third-party libraries needed
# These escape codes work on Linux, macOS, and Windows 10+ (with ANSI enabled).
# ─────────────────────────────────────────────────────────────────────────────

class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    CYAN    = "\033[36m"
    GREY    = "\033[90m"

def colored(text: str, *codes: str) -> str:
    """Wrap text in ANSI codes. On Windows, enable VT processing first."""
    return "".join(codes) + text + Color.RESET

def enable_windows_ansi() -> None:
    """Windows 10+ supports ANSI codes but they must be explicitly enabled."""
    if sys.platform == "win32":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)

enable_windows_ansi()


# ─────────────────────────────────────────────────────────────────────────────
# STORAGE — read and write tasks.json
# Using pathlib.Path instead of string paths: platform-independent, readable.
# ─────────────────────────────────────────────────────────────────────────────

# Store tasks.json next to this script, not wherever the user runs it from.
TASKS_FILE = Path(__file__).parent / "tasks.json"

def load_tasks() -> list[dict]:
    """Load tasks from disk. Return [] if the file doesn't exist yet."""
    if not TASKS_FILE.exists():
        return []
    try:
        return json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        print(colored(f"Warning: could not read tasks file: {e}", Color.YELLOW))
        return []

def save_tasks(tasks: list[dict]) -> None:
    """Persist tasks to disk as formatted JSON."""
    TASKS_FILE.write_text(
        json.dumps(tasks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

def next_id(tasks: list[dict]) -> int:
    """Return an ID one higher than the current maximum (always increasing)."""
    return max((t["id"] for t in tasks), default=0) + 1


# ─────────────────────────────────────────────────────────────────────────────
# DISPLAY
# ─────────────────────────────────────────────────────────────────────────────

def format_task(task: dict) -> str:
    """Render a single task as a human-readable line."""
    task_id   = colored(f"#{task['id']:>3}", Color.CYAN, Color.BOLD)
    if task["done"]:
        checkbox = colored("[x]", Color.GREEN, Color.BOLD)
        text     = colored(task["text"], Color.GREY)
    else:
        checkbox = colored("[ ]", Color.YELLOW)
        text     = task["text"]

    created = colored(task["created"][:10], Color.GREY)   # just the date part
    return f"  {task_id}  {checkbox}  {text}  {created}"

def print_task_list(tasks: list[dict]) -> None:
    """Print all tasks; show a helpful message if there are none."""
    if not tasks:
        print(colored("  No tasks yet. Add one with:  python main.py add \"your task\"",
                      Color.GREY))
        return

    pending  = [t for t in tasks if not t["done"]]
    done     = [t for t in tasks if t["done"]]

    if pending:
        print(colored("  Pending:", Color.BOLD))
        for task in pending:
            print(format_task(task))

    if done:
        print()
        print(colored("  Completed:", Color.BOLD))
        for task in done:
            print(format_task(task))

    total   = len(tasks)
    n_done  = len(done)
    summary = f"  {n_done}/{total} tasks complete"
    print()
    print(colored(summary, Color.GREEN if n_done == total and total > 0 else Color.CYAN))


# ─────────────────────────────────────────────────────────────────────────────
# COMMAND HANDLERS
# Each handler corresponds to one subcommand.
# ─────────────────────────────────────────────────────────────────────────────

def cmd_add(args) -> None:
    """Add a new task."""
    text = " ".join(args.text).strip()
    if not text:
        print(colored("Error: task text cannot be empty.", Color.RED))
        sys.exit(1)

    tasks = load_tasks()
    task  = {
        "id":      next_id(tasks),
        "text":    text,
        "done":    False,
        "created": datetime.now().isoformat(timespec="seconds"),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(colored(f"  Added ", Color.GREEN) +
          colored(f"#{task['id']}", Color.CYAN, Color.BOLD) +
          f"  {task['text']}")


def cmd_list(args) -> None:
    """List all tasks."""
    tasks = load_tasks()
    header = colored("  Task Manager", Color.BOLD, Color.BLUE)
    print(header)
    print(colored("  " + "─" * 50, Color.GREY))
    print_task_list(tasks)


def cmd_done(args) -> None:
    """Mark a task as done."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == args.id:
            if task["done"]:
                print(colored(f"  Task #{args.id} is already marked done.", Color.YELLOW))
            else:
                task["done"]      = True
                task["completed"] = datetime.now().isoformat(timespec="seconds")
                save_tasks(tasks)
                print(colored(f"  Done! ", Color.GREEN) +
                      colored(f"#{args.id}", Color.CYAN, Color.BOLD) +
                      f"  {task['text']}")
            return

    print(colored(f"  Error: task #{args.id} not found.", Color.RED))
    sys.exit(1)


def cmd_delete(args) -> None:
    """Delete a task by ID."""
    tasks = load_tasks()
    original_count = len(tasks)
    tasks = [t for t in tasks if t["id"] != args.id]

    if len(tasks) == original_count:
        print(colored(f"  Error: task #{args.id} not found.", Color.RED))
        sys.exit(1)

    save_tasks(tasks)
    print(colored(f"  Deleted task #{args.id}.", Color.RED))


def cmd_clear(args) -> None:
    """Remove all tasks after confirmation."""
    tasks = load_tasks()
    if not tasks:
        print(colored("  No tasks to clear.", Color.GREY))
        return

    print(colored(f"  This will permanently delete all {len(tasks)} tasks.", Color.YELLOW))
    answer = input("  Type 'yes' to confirm: ").strip().lower()
    if answer == "yes":
        save_tasks([])
        print(colored("  All tasks cleared.", Color.GREEN))
    else:
        print(colored("  Aborted.", Color.GREY))


def cmd_undone(args) -> None:
    """Mark a completed task as not done."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == args.id:
            task["done"] = False
            task.pop("completed", None)
            save_tasks(tasks)
            print(colored(f"  Marked task #{args.id} as not done.", Color.YELLOW))
            return
    print(colored(f"  Error: task #{args.id} not found.", Color.RED))
    sys.exit(1)


# ─────────────────────────────────────────────────────────────────────────────
# ARGUMENT PARSER
# argparse subcommands: each subcommand has its own parser with its own args.
# ─────────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tasks",
        description="A simple command-line task manager.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py add "Write the report"
  python main.py add "Buy coffee" "and milk"
  python main.py list
  python main.py done 3
  python main.py delete 3
  python main.py undone 2
  python main.py clear
        """,
    )

    # Subcommands are created via add_subparsers + add_parser
    subparsers = parser.add_subparsers(dest="command", metavar="command")
    subparsers.required = True   # show help if no command given

    # add
    p_add = subparsers.add_parser("add", help="add a new task")
    p_add.add_argument("text", nargs="+", help="task description (words are joined)")
    p_add.set_defaults(func=cmd_add)

    # list
    p_list = subparsers.add_parser("list", help="list all tasks")
    p_list.set_defaults(func=cmd_list)

    # done
    p_done = subparsers.add_parser("done", help="mark a task as complete")
    p_done.add_argument("id", type=int, help="task ID")
    p_done.set_defaults(func=cmd_done)

    # undone
    p_undone = subparsers.add_parser("undone", help="mark a task as incomplete")
    p_undone.add_argument("id", type=int, help="task ID")
    p_undone.set_defaults(func=cmd_undone)

    # delete
    p_del = subparsers.add_parser("delete", help="permanently remove a task")
    p_del.add_argument("id", type=int, help="task ID")
    p_del.set_defaults(func=cmd_delete)

    # clear
    p_clear = subparsers.add_parser("clear", help="remove all tasks")
    p_clear.set_defaults(func=cmd_clear)

    return parser


def main() -> None:
    parser = build_parser()
    args   = parser.parse_args()
    args.func(args)          # dispatch to the handler registered with set_defaults


if __name__ == "__main__":
    main()


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a `search <keyword>` subcommand that filters and displays tasks whose
#    text contains the keyword (case-insensitive). Highlight the match in the
#    output using a different ANSI colour.
#
# 2. Add a `--priority` flag to the `add` command (choices: low, medium, high).
#    Store priority in the JSON and show a coloured badge in the list output.
# ─────────────────────────────────────────────────────────────────────────────
