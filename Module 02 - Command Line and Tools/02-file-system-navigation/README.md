# File System Navigation

## What You'll Learn

- How to navigate directories using `cd`, `ls`, and `pwd`
- How to create, move, copy, and delete files and directories
- The difference between absolute and relative paths
- What `.` and `..` mean and how to use them
- How to view file contents from the terminal

---

## Explanation

The file system is like a tree made of folders (called **directories** in Unix terminology). At the very top is the **root directory** — `/` on Linux and macOS, and `C:\` on Windows. Everything — every file, every program, every device — is somewhere in this tree. Navigating the file system from the terminal means learning to move through this tree using text commands instead of clicking through folder windows.

When you open a terminal, you're always "in" a specific directory — your **current working directory**. It's like standing in a room in a building: you can see what's in that room, you can walk to adjacent rooms, or you can give a full address (absolute path) to jump directly anywhere. The command `pwd` (**p**rint **w**orking **d**irectory) tells you exactly where you are. The command `cd` (**c**hange **d**irectory) moves you. The command `ls` (**l**i**s**t) shows you what's in the current room.

Paths are the addresses of files and directories. An **absolute path** starts from the root and gives the complete address: `/home/alice/projects/myapp/index.js`. A **relative path** starts from wherever you currently are: if you're in `/home/alice/projects`, then `myapp/index.js` refers to the same file. Two special relative paths exist in every directory: `.` (a single dot) refers to the current directory itself, and `..` (two dots) refers to the parent directory. So `cd ..` always moves you one level up in the tree.

---

## Key Concepts

### Navigation Commands

```bash
pwd                # Print Working Directory — where am I?
ls                 # List directory contents
ls -l              # Long format (permissions, size, date)
ls -a              # Show hidden files (names starting with .)
ls -lh             # Long format with human-readable sizes
ls -la             # Combine: long + all hidden files
cd /path/to/dir    # Change to an absolute path
cd projects        # Change to a relative path (subdirectory)
cd ..              # Go up one level (to parent directory)
cd ~               # Go to your home directory
cd -               # Go back to the previous directory
```

### Absolute vs. Relative Paths

```
File system tree:
/
└── home/
    └── alice/               ← current working directory
        ├── projects/
        │   ├── myapp/
        │   │   └── index.js
        │   └── website/
        └── documents/

Absolute path to index.js:
  /home/alice/projects/myapp/index.js

Relative paths from /home/alice:
  projects/myapp/index.js
  ./projects/myapp/index.js   (same — ./ is the current dir)

Relative paths from /home/alice/projects/myapp:
  index.js
  ../website/                 (up one, then into website)
  ../../documents/            (up two levels, then documents)
```

### Creating and Removing Files/Directories

```bash
# Create a new empty file
touch filename.txt

# Create a directory
mkdir my-folder

# Create nested directories all at once (-p = parents)
mkdir -p projects/myapp/src

# Remove a file
rm filename.txt

# Remove a directory and everything inside it (CAREFUL — no undo!)
rm -rf my-folder

# Remove an empty directory
rmdir empty-folder
```

### Copying and Moving

```bash
# Copy a file
cp source.txt destination.txt

# Copy a file into a directory
cp source.txt ./backup/

# Copy a directory and its contents recursively
cp -r my-folder/ backup-folder/

# Move (or rename) a file
mv old-name.txt new-name.txt

# Move a file into a directory
mv file.txt ./archive/

# Move (rename) a directory
mv old-folder/ new-folder/
```

### Viewing File Contents

```bash
# Print entire file to terminal
cat file.txt

# View file one screen at a time (press space for next page, q to quit)
less file.txt

# Show first N lines of a file (default 10)
head file.txt
head -n 20 file.txt

# Show last N lines of a file (default 10)
tail file.txt
tail -n 20 file.txt

# Follow a file in real-time as it grows (great for logs)
tail -f logfile.txt

# Count lines, words, and characters in a file
wc file.txt
wc -l file.txt    # lines only
```

### ls Long Format Explained

```bash
$ ls -lh
drwxr-xr-x  3 alice staff  96B Jan 15 10:22 projects
-rw-r--r--  1 alice staff 2.1K Jan 14 09:01 notes.txt
-rwxr-xr-x  1 alice staff 8.5K Jan 12 15:30 run.sh

│         │  │  │     │    │   │              └── name
│         │  │  │     │    │   └── date modified
│         │  │  │     │    └── size (human readable)
│         │  │  │     └── group owner
│         │  │  └── user owner
│         │  └── number of hard links
│         └── permissions (rwx for user, group, others)
└── d=directory, -=file, l=symbolic link
```

### Wildcards (Globbing)

```bash
# Match any sequence of characters
ls *.txt              # all .txt files
rm *.log              # delete all .log files
cp *.js ./backup/     # copy all .js files to backup

# Match exactly one character
ls file?.txt          # matches file1.txt, fileA.txt, etc.

# Match a set of characters
ls file[123].txt      # matches file1.txt, file2.txt, file3.txt
```

---

## Try It

### Exercise 1 — Build a Project Structure

Practice creating a realistic project directory tree from scratch:

```bash
# Start in your home directory
cd ~

# Create the project and its structure
mkdir -p dev-practice/src
mkdir -p dev-practice/tests
mkdir -p dev-practice/docs

# Create some files
touch dev-practice/README.txt
touch dev-practice/src/main.py
touch dev-practice/src/utils.py
touch dev-practice/tests/test_main.py

# Navigate into the project and verify
cd dev-practice
pwd
ls -lR     # List recursively to see the whole tree
```

---

### Exercise 2 — Navigate Using Relative Paths

Without using absolute paths or `cd ~`, navigate between directories using only `cd ..` and `cd subdirectory`:

```bash
# Start from dev-practice
cd ~/dev-practice

# Go into src
cd src

# Confirm location
pwd    # Should show .../dev-practice/src

# Go back up to dev-practice
cd ..

# Now go into tests using a relative path
cd tests
pwd

# Go up two levels (to the parent of dev-practice)
cd ../..
pwd    # Should show your home directory

# Get back to dev-practice/src in one command using relative path
cd dev-practice/src
pwd
```

---

### Exercise 3 — Copy, Move, and Clean Up

```bash
cd ~/dev-practice

# Add some text to a file
echo "# My Project" > README.txt
echo "This is main.py" > src/main.py

# Make a backup of the src directory
cp -r src src-backup

# List to confirm the backup exists
ls -la

# Rename the backup
mv src-backup src-old

# View the contents of main.py
cat src/main.py

# Clean up the old backup
rm -rf src-old

# Confirm it's gone
ls -la
```

---

## Summary

Navigating the file system from the command line is the most fundamental terminal skill — you'll use it every single day as a developer. The key commands are `pwd` (where am I), `ls` (what's here), `cd` (move around), `mkdir` and `touch` (create things), `cp` and `mv` (duplicate and relocate), and `rm` (delete). Mastering absolute vs. relative paths and the `.` / `..` shorthands will make all of these commands click together naturally.
