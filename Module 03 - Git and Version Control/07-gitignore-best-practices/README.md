# .gitignore and Best Practices

## What You'll Learn

- What `.gitignore` is and how it works
- Which files and directories should always be ignored
- How to write effective ignore patterns using wildcards and negations
- Git best practices for commit messages, branch naming, and workflow
- How to use `git stash` and other useful day-to-day commands

---

## Explanation

Not every file in your project folder belongs in Git. Configuration files with passwords, compiled binaries, log files, dependency directories, editor metadata, and operating system junk files should all stay out of your repository. The `.gitignore` file is a plain text file at the root of your repository that tells Git which files and directories to completely ignore — to act as if they don't exist.

The `.gitignore` file uses simple patterns, one per line, to specify what to exclude. A pattern like `*.log` ignores all files ending in `.log`. A pattern like `node_modules/` ignores the entire `node_modules` directory. Patterns can use wildcards (`*`, `?`, `**`) and negations (prefixed with `!` to "un-ignore" something that a broader pattern would have caught). Git evaluates patterns in order, with later patterns overriding earlier ones.

There are three important things to understand about `.gitignore`. First, it only works on **untracked** files. If you've already committed a file and then add it to `.gitignore`, Git will still track changes to it — you need to explicitly remove it from tracking with `git rm --cached`. Second, the `.gitignore` file itself should be committed to the repository, so everyone working on the project gets the same ignore rules. Third, you can have multiple `.gitignore` files in different directories — each applies to files in its directory and below.

Beyond `.gitignore`, there are broader Git best practices that separate good practitioners from great ones: writing clear, consistent commit messages; using descriptive branch names; committing small and often; never force-pushing to shared branches; and using `git stash` to save work-in-progress when you need to quickly switch context.

---

## Key Concepts

### .gitignore Pattern Syntax

```gitignore
# Lines starting with # are comments

# Ignore a specific file
secret.env
passwords.txt

# Ignore files by extension (glob pattern)
*.log
*.pyc
*.class
*.o
*.exe

# Ignore a directory (trailing slash means directory)
node_modules/
.venv/
dist/
build/
__pycache__/

# Ignore files in ANY subdirectory
**/*.log        # matches foo.log, src/foo.log, a/b/c/foo.log

# Ignore files only in the ROOT directory (leading slash)
/TODO.md        # ignores TODO.md at root, but not src/TODO.md

# Ignore a directory anywhere in the tree
**/logs/        # matches logs/ at any depth

# Negation: un-ignore a specific file within an ignored directory
*.log
!important.log  # but keep this one

# Ignore everything in a folder except one file type
config/*
!config/*.example   # keep the example files, ignore real configs
```

### What to Always Ignore

```gitignore
# ==========================
# Secrets and environment
# ==========================
.env
.env.local
.env.*.local
*.pem
*.key
config/secrets.yml
credentials.json

# ==========================
# Dependencies
# ==========================
node_modules/
.venv/
venv/
env/
.npm/
vendor/

# ==========================
# Build output
# ==========================
dist/
build/
out/
target/          # Rust/Java
*.class          # Java bytecode
*.pyc            # Python bytecode
__pycache__/
.cache/

# ==========================
# Logs and temporary files
# ==========================
*.log
*.tmp
*.temp
*.swp            # vim swap files
.DS_Store        # macOS folder metadata
Thumbs.db        # Windows thumbnail cache
desktop.ini      # Windows

# ==========================
# IDE and editor files
# ==========================
.vscode/         # (or keep with team settings — see note below)
.idea/           # JetBrains IDEs
*.suo            # Visual Studio
*.user
.project         # Eclipse
.classpath

# ==========================
# Testing and coverage
# ==========================
coverage/
.coverage
.pytest_cache/
htmlcov/
```

### Note on .vscode/ — Team vs. Personal Settings

```
The .vscode/ folder has two kinds of content:

COMMIT these (helpful for the whole team):
  .vscode/settings.json     → editor settings (tab size, etc.)
  .vscode/extensions.json   → recommended extensions list
  .vscode/launch.json       → debug configurations

IGNORE these (personal/machine-specific):
  .vscode/*.code-workspace
  .vscode/tasks.json        → (unless team-shared)

Approach: Commit settings.json and extensions.json.
Add workspace files to .gitignore.
```

### Removing a File Already Tracked by Git

```bash
# Check if a file is being tracked
git ls-files filename.txt

# Stop tracking a file WITHOUT deleting it from disk
git rm --cached filename.txt

# Stop tracking a directory
git rm -r --cached node_modules/

# Now add it to .gitignore and commit
echo "filename.txt" >> .gitignore
git add .gitignore
git commit -m "Stop tracking filename.txt and add to .gitignore"
```

### Global .gitignore (applies to all repos)

For machine-specific files (like `.DS_Store`), use a global gitignore:

```bash
# Create/edit the global gitignore
code ~/.gitignore_global

# Tell Git to use it
git config --global core.excludesFile ~/.gitignore_global

# Recommended contents for ~/.gitignore_global:
# .DS_Store           (macOS)
# Thumbs.db           (Windows)
# .env                (always)
# *.swp               (vim)
# .idea/              (JetBrains)
```

### Git Best Practices Summary

**Commit message format:**
```
<type>(<scope>): <subject>

<body>

<footer>

Types: feat, fix, docs, style, refactor, test, chore
Examples:
  feat(auth): add JWT refresh token support
  fix(api): handle null response from payment service
  docs(readme): update installation instructions
  refactor(db): extract connection pool to separate module
  test(auth): add tests for password reset flow
  chore(deps): upgrade dependencies to latest versions
```

**Branch naming conventions:**
```
feature/<short-description>      feature/user-authentication
fix/<short-description>          fix/login-redirect-loop
hotfix/<short-description>       hotfix/payment-null-crash
docs/<short-description>         docs/update-api-reference
refactor/<short-description>     refactor/extract-db-module
release/<version>                release/v2.1.0
```

**Golden rules:**
```
1. Commit early and often — small commits are easier to review and revert
2. Write descriptive commit messages — your future self will thank you
3. Never commit secrets, credentials, or personal data
4. Never force push to main or any shared branch
5. Always pull before starting new work
6. Test before committing — don't commit broken code to shared branches
7. Use branches for every feature, bug fix, and experiment
8. Keep node_modules/, .venv/, and build output out of Git always
```

### git stash — Saving Work in Progress

```bash
# You're in the middle of work but need to switch branches
# You can't commit yet (code is broken) — use stash!

# Stash current changes (creates a temporary save)
git stash

# Your working directory is now clean — switch freely
git switch main
# ... do urgent work ...

# Come back to your feature branch and restore your work
git switch feature/my-feature
git stash pop      # restore and remove from stash list

# OR restore without removing from stash
git stash apply

# List all stashes
git stash list

# View what's in a stash
git stash show -p stash@{0}

# Stash with a descriptive message
git stash push -m "WIP: refactoring user model, halfway through"

# Apply a specific stash from the list
git stash apply stash@{2}

# Discard a stash you no longer need
git stash drop stash@{0}

# Clear all stashes
git stash clear
```

### Other Useful Day-to-Day Commands

```bash
# See who last modified each line of a file
git blame filename.py
git blame -L 10,20 filename.py    # only lines 10-20

# Find the commit that introduced a bug (binary search)
git bisect start
git bisect bad               # current version is broken
git bisect good v1.0.0       # version 1.0.0 was fine
# Git checks out a commit halfway between — you test it
git bisect good              # or: git bisect bad
# Repeat until Git finds the breaking commit
git bisect reset             # return to normal

# Undo the last commit but keep the changes staged
git reset --soft HEAD~1

# Undo the last commit and unstage changes (but keep files)
git reset HEAD~1

# DANGER: Discard last commit AND all changes permanently
git reset --hard HEAD~1

# Apply a specific commit from another branch (cherry-pick)
git cherry-pick a3f4b9c

# Create a lightweight tag for a release
git tag v1.0.0
git push origin v1.0.0

# Create an annotated tag (recommended for releases)
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin --tags
```

---

## Try It

### Exercise 1 — Set Up a Complete .gitignore

```bash
# Start with a Python project
mkdir ~/gitignore-practice
cd ~/gitignore-practice
git init
python3 -m venv .venv
source .venv/bin/activate
pip install requests

# Create some project files
echo "print('Hello')" > main.py
echo "SECRET_KEY=abc123supersecret" > .env
echo "DEBUG=true" >> .env
pip freeze > requirements.txt

# Create build artifacts
mkdir -p dist __pycache__
echo "compiled" > dist/main.bin
echo "" > __pycache__/main.cpython-311.pyc

# WITHOUT .gitignore — see what Git would track
git status
# You'll see .env, .venv/, dist/, __pycache__/ all showing as untracked

# Now create .gitignore
cp ~/path/to/.gitignore .    # use the one provided in this folder
# or manually create it:
cat > .gitignore << 'EOF'
.env
.venv/
__pycache__/
*.pyc
dist/
build/
*.log
EOF

# Check git status again
git status
# .env, .venv/, __pycache__, dist/ should now be absent!

# Add and commit the safe files
git add main.py requirements.txt .gitignore
git commit -m "Initial Python project with gitignore"
```

---

### Exercise 2 — Rescue a Tracked Secret

Simulate the situation where `.env` was accidentally committed:

```bash
cd ~/gitignore-practice

# Pretend we forgot to have .gitignore and committed .env
git rm .gitignore
git add .env
git commit -m "Accidentally commit .env (demo only)"

git log --oneline     # .env is now in history!

# Fix it: stop tracking .env
git rm --cached .env
echo ".env" > .gitignore
git add .gitignore
git commit -m "Stop tracking .env and add to .gitignore"

git status            # .env is now ignored but still on disk
cat .env              # file still exists — just not in Git
```

**Important:** In a real scenario with truly sensitive secrets, you must also:
1. Rotate the credentials immediately (assume they were exposed)
2. Use `git filter-branch` or BFG Repo Cleaner to scrub history
3. Force-push the cleaned history (with team coordination)

---

### Exercise 3 — Practice git stash

```bash
cd ~/gitignore-practice

# Start working on a new feature
echo "def new_feature(): pass" >> main.py

# Simulate an urgent request: you need to switch branches NOW
# But your changes aren't ready to commit
git status       # shows main.py as modified

# Stash your work
git stash push -m "WIP: new_feature() skeleton"

git status       # clean working directory!

# Switch to main, do urgent work
git switch -c hotfix
echo "# hotfix applied" >> requirements.txt
git add requirements.txt
git commit -m "Apply urgent hotfix"
git switch main
git merge hotfix

# Come back to your feature
git stash list
git stash pop

# Your changes are restored!
cat main.py
```

---

## Summary

The `.gitignore` file is an essential part of every repository — it prevents secrets, dependencies, build artifacts, and editor junk from polluting your commit history. Write it before you make your first commit, commit it as part of your project, and share it with your team. Paired with best practices like descriptive commit messages, consistent branch naming, and regular small commits, a well-maintained `.gitignore` is a hallmark of a professional, maintainable codebase. Use `git stash` whenever you need to save work-in-progress without committing, and `git blame` / `git bisect` when you need to hunt down the source of a bug.
