"""
Lesson 02: File Processor
Module 06 — Python Projects

A file analysis tool that recursively processes all .txt files in a directory
and produces a sorted summary table. Demonstrates:
  - pathlib.Path for directory traversal
  - Error handling for real-world edge cases (permissions, encoding)
  - collections.Counter for word frequency
  - String formatting for aligned table output
  - A progress indicator without third-party libraries

Usage:
    python main.py                     # analyse current directory
    python main.py /path/to/dir        # analyse specific directory
    python main.py . --top 10          # show top 10 most common words
    python main.py . --min-words 50    # only show files with >= 50 words
"""

import argparse
import sys
import os
from pathlib import Path
from collections import Counter
from dataclasses import dataclass, field


# ─────────────────────────────────────────────────────────────────────────────
# DATA MODEL
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class FileStats:
    """Statistics for a single text file."""
    path:         Path
    line_count:   int = 0
    word_count:   int = 0
    char_count:   int = 0
    top_words:    list[tuple[str, int]] = field(default_factory=list)
    error:        str | None = None   # set if the file couldn't be read

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def relative_path(self) -> str:
        return str(self.path)


# ─────────────────────────────────────────────────────────────────────────────
# FILE ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

# Words to skip when finding "most common" — not interesting on their own
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "is", "it", "was", "be", "are", "as", "by", "that",
    "this", "from", "not", "have", "had", "he", "she", "they", "we", "i",
    "you", "his", "her", "their", "its", "my", "our", "your", "were",
    "been", "has", "do", "did", "will", "would", "could", "should", "may",
    "can", "so", "if", "then", "than", "into", "up", "out", "about", "which",
}

def analyse_file(path: Path, top_n: int = 5) -> FileStats:
    """
    Read a .txt file and compute line count, word count, char count, and
    the top N most common non-stopword words.

    Handles:
        - UnicodeDecodeError (binary files disguised as .txt)
        - PermissionError (files we can't read)
        - OSError (other I/O problems)
    """
    stats = FileStats(path=path)

    try:
        # Try UTF-8 first; fall back to latin-1 which accepts any byte sequence
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="latin-1")

        lines = text.splitlines()
        words = text.lower().split()

        stats.line_count = len(lines)
        stats.char_count = len(text)
        stats.word_count = len(words)

        # Strip punctuation and remove stopwords for the word frequency count
        cleaned_words = [
            word.strip(".,!?;:\"'()[]{}—-")
            for word in words
        ]
        meaningful = [w for w in cleaned_words if w and w not in STOPWORDS and w.isalpha()]
        counter     = Counter(meaningful)
        stats.top_words = counter.most_common(top_n)

    except PermissionError:
        stats.error = "Permission denied"
    except OSError as e:
        stats.error = f"OS error: {e.strerror}"

    return stats


# ─────────────────────────────────────────────────────────────────────────────
# FILE DISCOVERY
# ─────────────────────────────────────────────────────────────────────────────

def find_txt_files(directory: Path) -> list[Path]:
    """Recursively find all .txt files under directory.
    Uses Path.rglob — cleaner than os.walk for simple cases."""
    try:
        return sorted(directory.rglob("*.txt"))
    except PermissionError:
        print(f"Warning: cannot access {directory} — permission denied",
              file=sys.stderr)
        return []


# ─────────────────────────────────────────────────────────────────────────────
# PROGRESS INDICATOR
# ─────────────────────────────────────────────────────────────────────────────

def show_progress(current: int, total: int, width: int = 30) -> None:
    """Print an in-place progress bar to stderr.

    Uses `\r` (carriage return without newline) to overwrite the same line.
    This is the simplest progress indicator that works without curses or rich.
    """
    if total == 0:
        return
    pct   = current / total
    filled = int(width * pct)
    bar   = "█" * filled + "░" * (width - filled)
    print(f"\r  [{bar}] {current}/{total}", end="", flush=True, file=sys.stderr)
    if current == total:
        print(file=sys.stderr)  # newline when done


# ─────────────────────────────────────────────────────────────────────────────
# TABLE FORMATTING
# ─────────────────────────────────────────────────────────────────────────────

def format_table(results: list[FileStats], top_n: int) -> str:
    """
    Render results as a fixed-width table sorted by word count (descending).
    Files with errors are shown at the bottom.
    """
    ok_files    = [r for r in results if r.error is None]
    error_files = [r for r in results if r.error is not None]

    # Sort good files by word count descending
    ok_files.sort(key=lambda r: r.word_count, reverse=True)

    lines = []

    if not ok_files and not error_files:
        return "  No .txt files found."

    if ok_files:
        # Determine column widths dynamically
        name_w  = max(len(r.name) for r in ok_files)
        name_w  = max(name_w, 8)    # minimum "Filename" header width

        header = (
            f"  {'Filename':<{name_w}}  {'Lines':>6}  {'Words':>7}  "
            f"{'Chars':>8}  Top words"
        )
        separator = "  " + "─" * (len(header) - 2 + 20)
        lines.append(separator)
        lines.append(header)
        lines.append(separator)

        for r in ok_files:
            top = ", ".join(f"{w}({c})" for w, c in r.top_words[:top_n])
            lines.append(
                f"  {r.name:<{name_w}}  {r.line_count:>6,}  "
                f"{r.word_count:>7,}  {r.char_count:>8,}  {top}"
            )

        lines.append(separator)

        # Summary row
        total_lines = sum(r.line_count for r in ok_files)
        total_words = sum(r.word_count for r in ok_files)
        total_chars = sum(r.char_count for r in ok_files)
        lines.append(
            f"  {'TOTAL':<{name_w}}  {total_lines:>6,}  "
            f"{total_words:>7,}  {total_chars:>8,}  ({len(ok_files)} files)"
        )
        lines.append(separator)

    if error_files:
        lines.append("")
        lines.append("  Files with errors:")
        for r in error_files:
            lines.append(f"    {r.path}  →  {r.error}")

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse all .txt files in a directory tree.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    Analyse current directory
  python main.py /tmp/docs          Analyse /tmp/docs recursively
  python main.py . --top 10         Show top 10 words per file
  python main.py . --min-words 100  Only show files with >= 100 words
        """,
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="directory to analyse (default: current directory)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        metavar="N",
        help="number of top words to show per file (default: 5)",
    )
    parser.add_argument(
        "--min-words",
        type=int,
        default=0,
        metavar="N",
        help="only include files with at least N words (default: 0)",
    )

    args      = parser.parse_args()
    directory = Path(args.directory).resolve()

    if not directory.exists():
        print(f"Error: directory not found: {directory}", file=sys.stderr)
        sys.exit(1)

    if not directory.is_dir():
        print(f"Error: not a directory: {directory}", file=sys.stderr)
        sys.exit(1)

    print(f"\n  Scanning {directory} ...", file=sys.stderr)
    txt_files = find_txt_files(directory)

    if not txt_files:
        print("  No .txt files found.\n")
        return

    print(f"  Found {len(txt_files)} .txt file(s). Analysing...", file=sys.stderr)

    results = []
    for i, path in enumerate(txt_files, start=1):
        show_progress(i, len(txt_files))
        stats = analyse_file(path, top_n=args.top)
        # Apply the --min-words filter (skip errors regardless)
        if stats.error is not None or stats.word_count >= args.min_words:
            results.append(stats)

    print()   # blank line after progress bar

    if not results:
        print(f"  No files had >= {args.min_words} words.")
        return

    print(format_table(results, args.top))
    print()


if __name__ == "__main__":
    main()


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a --extension flag so the tool can analyse .md or .py files too,
#    not just .txt. For Python files, count only comment lines (lines
#    starting with #).
#
# 2. Add a --output flag that writes the table to a CSV file instead of
#    (or in addition to) printing it to the console.
# ─────────────────────────────────────────────────────────────────────────────
