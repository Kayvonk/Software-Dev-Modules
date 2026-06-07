# Text Manipulation

## What You'll Learn

- How to search file contents using `grep`
- How to redirect output to files and pipe output between commands
- How to use `sort`, `uniq`, `cut`, `wc`, and `sed` for text processing
- What stdin, stdout, and stderr are
- How to chain commands together with pipes to solve real problems

---

## Explanation

One of the most powerful ideas in Unix is that programs should do one thing well and output plain text. This philosophy enables an incredibly useful technique: **piping** — connecting the output of one command to the input of another. It's like an assembly line where each station does a small, focused job and passes its output to the next station. You can chain together simple tools like `grep`, `sort`, `cut`, and `wc` to perform sophisticated data analysis without writing any code.

Every program that runs in a shell has three standard channels: **stdin** (standard input — where the program reads from), **stdout** (standard output — where the program writes normal results), and **stderr** (standard error — where the program writes error messages). By default, stdin comes from your keyboard, and stdout and stderr go to your terminal screen. But you can **redirect** these: `>` sends stdout to a file, `>>` appends stdout to a file, `<` sends a file's contents to stdin, and `2>` redirects stderr to a file. The pipe character `|` connects stdout of one command to stdin of the next.

**grep** is one of the most-used developer tools in existence. It searches files (or piped input) for lines matching a pattern, using **regular expressions** — a powerful pattern-matching language. `grep "error" logfile.txt` prints every line in `logfile.txt` that contains the word "error". Add `-i` to ignore case, `-n` to show line numbers, `-r` to search recursively through directories, and `-v` to show lines that do NOT match. As a developer, you'll use grep constantly to search codebases, analyze logs, and filter data.

---

## Key Concepts

### stdin, stdout, stderr and Redirection

```bash
# stdout (>) — write output to a file (overwrites)
ls -la > file-list.txt

# stdout (>>) — append output to a file
echo "new line" >> file-list.txt

# stderr (2>) — redirect errors to a file
ls /nonexistent 2> errors.txt

# Redirect both stdout and stderr to same file
command > output.txt 2>&1

# stdin (<) — read input from a file
sort < unsorted.txt

# /dev/null — the trash can (discard output)
noisy-command > /dev/null        # discard stdout
noisy-command 2> /dev/null       # discard stderr
noisy-command > /dev/null 2>&1   # discard both
```

### Pipes

```bash
# Basic pipe: stdout of left → stdin of right
command1 | command2

# Chain multiple pipes
command1 | command2 | command3 | command4

# Real examples:
ls -la | less                         # page through a long listing
cat access.log | grep "404" | wc -l   # count 404 errors in a log
ps aux | grep python                  # find Python processes
history | grep git                    # find past git commands
```

### grep — Searching Text

```bash
# Basic search
grep "pattern" file.txt

# Case-insensitive
grep -i "error" logfile.txt

# Show line numbers
grep -n "TODO" code.py

# Recursive search (through all files in a directory tree)
grep -r "function main" ./src/

# Invert match — show lines that do NOT match
grep -v "DEBUG" app.log

# Show count of matching lines
grep -c "GET" access.log

# Extended regex (supports + ? | {} etc.)
grep -E "error|warning|critical" app.log

# Show N lines before/after match
grep -B 2 -A 3 "exception" error.log

# Match whole words only
grep -w "log" code.py     # won't match "logger" or "login"
```

### sort, uniq, wc

```bash
# Sort lines alphabetically
sort names.txt

# Sort numerically
sort -n numbers.txt

# Sort in reverse order
sort -r names.txt

# Remove duplicate adjacent lines (use after sort)
sort names.txt | uniq

# Count occurrences of each unique line
sort names.txt | uniq -c

# Sort by count, most frequent first
sort names.txt | uniq -c | sort -rn

# Count lines / words / characters
wc file.txt          # lines, words, chars
wc -l file.txt       # lines only
wc -w file.txt       # words only
ls *.py | wc -l      # count how many .py files exist
```

### cut — Extract Fields

```bash
# Cut by delimiter (-d) and select field (-f)
# Given: user:password:uid:gid:info:home:shell
cut -d: -f1 /etc/passwd        # extract usernames
cut -d: -f1,7 /etc/passwd      # extract username and shell
cut -d, -f2 data.csv           # extract column 2 from CSV

# Cut by character position
cut -c1-10 file.txt            # first 10 characters of each line
```

### sed — Stream Editor

```bash
# Replace first occurrence of pattern on each line
sed 's/old/new/' file.txt

# Replace all occurrences (global flag)
sed 's/old/new/g' file.txt

# Case-insensitive replace (GNU sed)
sed 's/old/new/gi' file.txt

# Edit file in-place (modifies the actual file)
sed -i 's/localhost/127.0.0.1/g' config.txt

# Delete lines matching a pattern
sed '/^#/d' config.txt       # remove comment lines starting with #
sed '/^$/d' file.txt         # remove blank lines

# Print only lines matching a pattern
sed -n '/error/p' logfile.txt
```

### Combining Tools — Real Workflows

```bash
# Find the top 5 most common IPs in a web access log
cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -5

# Count all TODO comments in your codebase
grep -r "TODO" ./src/ | wc -l

# Find all unique file extensions in a directory
ls | grep -E '\.' | sed 's/.*\.//' | sort | uniq

# Show the 10 largest files in the current directory tree
du -ah . | sort -rh | head -10

# Find all Python files modified in the last 7 days
find . -name "*.py" -mtime -7

# Search for a pattern and show matching filename + line
grep -rn "import requests" ./src/
```

---

## Try It

### Exercise 1 — Build a Word Frequency Counter

Create a text file and analyze it with pipes:

```bash
# Create a sample text file
cat > sample.txt << 'EOF'
the quick brown fox jumps over the lazy dog
the dog barked at the fox
the fox ran away quickly
a quick brown dog outpaces a lazy fox
EOF

# Count total words
cat sample.txt | wc -w

# Find all occurrences of "the"
grep -o "the" sample.txt | wc -l

# List every word, one per line, then find top 5 most frequent
tr ' ' '\n' < sample.txt | sort | uniq -c | sort -rn | head -5
```

The `tr ' ' '\n'` command replaces every space with a newline, putting each word on its own line — perfect for counting with `sort | uniq -c`.

---

### Exercise 2 — Analyze a Log File

Generate a fake log file and then mine it for information:

```bash
# Generate a sample log
cat > app.log << 'EOF'
2024-01-15 09:01:02 INFO  Server started on port 8080
2024-01-15 09:01:05 DEBUG Database connection established
2024-01-15 09:02:11 INFO  GET /api/users 200 OK
2024-01-15 09:02:15 INFO  GET /api/products 200 OK
2024-01-15 09:02:19 ERROR GET /api/orders 500 Internal Server Error
2024-01-15 09:02:22 INFO  POST /api/users 201 Created
2024-01-15 09:02:30 WARN  High memory usage: 87%
2024-01-15 09:02:45 ERROR Database timeout after 30s
2024-01-15 09:03:01 INFO  GET /api/users 200 OK
2024-01-15 09:03:15 DEBUG Cache miss for key: user_42
2024-01-15 09:03:22 ERROR GET /api/products 503 Service Unavailable
EOF

# Count each log level
grep -o "INFO\|WARN\|ERROR\|DEBUG" app.log | sort | uniq -c

# Show only errors
grep "ERROR" app.log

# Show errors with context (1 line before, 1 line after)
grep -B1 -A1 "ERROR" app.log

# Extract just the timestamps
cut -d' ' -f1,2 app.log
```

---

### Exercise 3 — Redirect and Combine

```bash
# Redirect grep output to a file
grep "ERROR" app.log > errors-only.txt
cat errors-only.txt

# Append more content
echo "--- end of report ---" >> errors-only.txt

# Combine commands: find errors, count them, save the count
grep -c "ERROR" app.log > error-count.txt
cat error-count.txt

# Discard errors from a command (like if a program is noisy)
grep -r "pattern" /etc/ 2>/dev/null | head -10
```

---

## Summary

Text manipulation tools are among the most valuable skills a developer can have. `grep` searches, `sort` and `uniq` find patterns and frequencies, `cut` extracts fields, `sed` transforms text, and the pipe `|` chains these tools into powerful one-line data pipelines. Together, they let you analyze logs, search codebases, transform data files, and automate tasks — all without writing a full program. Mastering these tools will dramatically increase your productivity at the command line.
