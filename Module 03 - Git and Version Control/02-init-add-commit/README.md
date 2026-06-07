# Init, Add, and Commit

## What You'll Learn

- How to create a new Git repository with `git init`
- The three-stage workflow: Working Directory → Staging Area → Repository
- How to stage changes with `git add` and save snapshots with `git commit`
- How to inspect repository status and history with `git status` and `git log`
- How to write good commit messages

---

## Explanation

Open `index.html` in this folder to see a visual diagram of the Git workflow described below.

The core of daily Git usage is a three-step rhythm: edit your files, stage your changes, commit the snapshot. Understanding these three zones is the key to understanding everything else in Git. Think of it like preparing and mailing a package: you first gather items (edit files), then pack the box (stage with `git add`), then seal and send it (commit with `git commit`). You can repack the box as many times as you want before sealing it — this is why the staging area exists.

**The Working Directory** is your project folder as you see it in your file manager or editor. When you create, edit, or delete a file, you're working in this zone. Git is aware of these files (if the repo has been initialized), but it hasn't recorded any of these changes yet. Git calls these changes "untracked" (brand new files) or "modified" (changed files Git already knows about).

**The Staging Area** (also called the "index") is a preparation zone between your edits and the repository. When you run `git add filename`, you're telling Git: "include this change in the next commit." This lets you be selective — you might have modified three files, but only want to commit two of them right now. The staging area gives you precise control over what goes into each commit.

**The Repository** (the `.git` directory) is where Git permanently stores your committed snapshots. When you run `git commit`, Git takes everything in the staging area, creates a snapshot, records your name, email, timestamp, and message, and stores it permanently. Every commit has a unique 40-character SHA-1 hash (like `a3f4b9c...`) that identifies it forever. You can always return to any commit.

---

## Key Concepts

### Initializing a Repository

```bash
# Create a new directory and initialize Git
mkdir my-project
cd my-project
git init

# Output:
# Initialized empty Git repository in /home/alice/my-project/.git/

# The .git directory now exists (hidden — start with .)
ls -la
# drwxr-xr-x  .git/
# (your project files will appear here)

# Initialize Git in an existing project directory
cd existing-project
git init
```

### git status — Your Dashboard

```bash
git status

# SCENARIO 1: Clean working directory
# On branch main
# nothing to commit, working tree clean

# SCENARIO 2: New untracked file
# On branch main
# Untracked files:
#   (use "git add <file>..." to include in what will be committed)
#         index.html

# SCENARIO 3: After git add (staged, ready to commit)
# On branch main
# Changes to be committed:
#   (use "git restore --staged <file>..." to unstage)
#         new file:   index.html

# SCENARIO 4: File staged + more changes made after staging
# Changes to be committed:
#         modified:   index.html
# Changes not staged for commit:
#         modified:   index.html
```

### git add — Moving to the Staging Area

```bash
# Stage a specific file
git add index.html

# Stage multiple specific files
git add index.html style.css app.js

# Stage all changes in the current directory
git add .

# Stage all changes everywhere in the project
git add -A

# Stage parts of a file interactively (choose which hunks to stage)
git add -p filename.txt

# Unstage a file (remove from staging without losing changes)
git restore --staged filename.txt
```

### git commit — Saving a Snapshot

```bash
# Commit with a message (opens editor if -m is omitted)
git commit -m "Add homepage HTML structure"

# Stage all tracked (modified) files AND commit in one step
# (Note: this does NOT add untracked/new files)
git commit -am "Fix typo in navigation links"

# Amend the most recent commit (if you forgot something)
# WARNING: only do this before pushing to a remote!
git commit --amend -m "Corrected commit message"

# Output after a successful commit:
# [main (root-commit) a3f4b9c] Add homepage HTML structure
#  1 file changed, 25 insertions(+)
#  create mode 100644 index.html
```

### The Three-Zone Workflow (Summary)

```
┌────────────────────┐   git add    ┌────────────────────┐   git commit  ┌─────────────────┐
│  Working Directory │ ───────────► │   Staging Area     │ ────────────► │   Repository    │
│                    │              │   (Index)          │               │   (.git/)       │
│  Files you edit    │              │  Selected changes  │               │  Permanent      │
│  in your editor    │              │  ready to commit   │               │  snapshots      │
└────────────────────┘              └────────────────────┘               └─────────────────┘
         ▲                                                                        │
         └────────────────────── git checkout / git restore ────────────────────┘
```

### git log — Viewing History

```bash
# Show full commit history
git log

# Compact one-line format
git log --oneline

# Show with a graph of branches
git log --oneline --graph --all

# Show last N commits
git log -5

# Show what changed in each commit
git log -p

# Show commits by a specific author
git log --author="Alice"

# Show commits since/until a date
git log --since="2024-01-01"

# Search commit messages
git log --grep="homepage"

# Example output of git log --oneline:
# a3f4b9c (HEAD -> main) Add contact page
# 7d2e1f0 Add CSS styling for navigation
# 3b8a0c5 Add homepage HTML structure
# c1d9e2a Initial commit
```

### Writing Good Commit Messages

```
BAD commit messages:
  "fix"
  "update stuff"
  "wip"
  "asdfgh"
  "changes"

GOOD commit messages:
  "Fix null pointer error in user login validation"
  "Add responsive layout for mobile navigation menu"
  "Refactor database connection to use connection pool"
  "Remove deprecated API calls from payment module"

Rules:
  1. Start with a capital letter
  2. Use imperative mood: "Add X", "Fix Y", "Remove Z" (not "Added", "Fixed")
  3. Keep the subject under 72 characters
  4. Describe WHAT and WHY, not HOW (the code shows how)

Multi-line messages (for complex changes):
  git commit -m "Add user authentication system

  Implements JWT-based login and logout flow. Includes
  password hashing with bcrypt and session management.
  Closes issue #42."
```

---

## Try It

### Exercise 1 — Your First Repository

```bash
# Create and initialize a new project
mkdir ~/git-practice
cd ~/git-practice
git init

# Check the initial status
git status

# Create some files
echo "# Git Practice Project" > README.md
echo "print('Hello, Git!')" > hello.py

# Check status again — Git sees the new untracked files
git status

# Stage just README.md
git add README.md
git status    # README is staged, hello.py is still untracked

# Make your first commit
git commit -m "Add README"

# Now stage and commit the Python file
git add hello.py
git commit -m "Add hello.py greeting script"

# View the history
git log --oneline
```

---

### Exercise 2 — Modify, Stage, and Commit

```bash
cd ~/git-practice

# Edit an existing file
echo "print('Version 2!')" >> hello.py

# Check what changed
git status           # shows hello.py as modified
git diff             # shows the exact lines changed

# Stage and commit
git add hello.py
git commit -m "Update greeting to version 2"

# Now make two separate changes and commit them separately
echo "# Author: Your Name" >> README.md
echo "print('Goodbye!')" >> hello.py

# Stage only the README change
git add README.md
git commit -m "Add author info to README"

# Stage and commit the Python change
git add hello.py
git commit -m "Add goodbye message to script"

# View the full history
git log --oneline
```

---

### Exercise 3 — Explore the Staging Area

The staging area lets you be selective. Practice staging parts of your work:

```bash
cd ~/git-practice

# Create three files at once
echo "body { margin: 0; }" > style.css
echo "<html><body>Hello</body></html>" > index.html
echo "console.log('ready');" > app.js

# Simulate only wanting to commit two of them
git add style.css index.html
git status
# index.html and style.css are staged
# app.js is still untracked

git commit -m "Add initial HTML and CSS"

# Now commit the JavaScript file separately
git add app.js
git commit -m "Add JavaScript initialization"

# The final history should show 6+ commits
git log --oneline

# Bonus: view the full diff for a specific commit
git show HEAD          # most recent commit
git show HEAD~1        # second-most-recent commit
```

---

## Summary

The core Git workflow — `git init`, `git add`, `git commit` — is the daily heartbeat of software development. The three-zone model (Working Directory → Staging Area → Repository) gives you precise control: you edit freely, choose what to stage, and then lock in a permanent, descriptive snapshot. Every commit you make becomes part of an immutable history that you can always return to, making fearless experimentation and reliable collaboration possible.
