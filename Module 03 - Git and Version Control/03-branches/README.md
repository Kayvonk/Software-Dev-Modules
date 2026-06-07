# Branches

## What You'll Learn

- What a branch is and why branching is central to Git workflows
- How to create, switch between, and delete branches
- How to merge a branch back into main
- What fast-forward vs. three-way merges are
- Common branching strategies used in real development teams

---

## Explanation

One of Git's most powerful features is **branching**. A branch is an independent line of development — a lightweight, movable pointer to a specific commit. When you create a branch, you're essentially saying "I want to work on something without touching the main codebase until I'm ready." You can have multiple branches active simultaneously, each exploring a different idea or feature, all without interfering with each other.

Think of the main branch (`main`) as the trunk of a tree. When you want to add a new feature, you grow a new branch off the trunk. You can work on that branch, break things, experiment, and iterate — the trunk is completely unaffected. When the feature is ready and tested, you merge your branch back into the trunk. If the experiment fails, you simply delete the branch and nothing in the trunk ever changed. This is why Git branches are described as "cheap" — creating a branch is instantaneous and nearly free in terms of disk space.

**HEAD** is a special pointer in Git that always points to the commit you're currently on. In most cases, HEAD points to the tip of the current branch. When you switch branches with `git checkout` or `git switch`, HEAD moves to point at the new branch. When you make a new commit, both HEAD and the current branch pointer advance to the new commit. This is how branches "grow" — they're just a named pointer that moves forward with each new commit you make.

Merging brings changes from one branch into another. If the target branch (usually `main`) hasn't changed since you branched off, Git can do a **fast-forward merge** — it simply moves the main pointer forward to your branch's latest commit, as if you'd been working directly on main all along. If both branches have new commits, Git performs a **three-way merge**: it finds the common ancestor commit, compares both branches' changes from that point, and combines them into a new merge commit.

---

## Key Concepts

### How Branches Work Internally

```
Initial state (one commit):
  main → C1

Create a feature branch:
  git branch feature-login

State: two branch pointers at the same commit:
  main    → C1
  feature-login → C1
  HEAD    → main (you're still on main)

Switch to the feature branch:
  git switch feature-login
  (or: git checkout feature-login)

  HEAD → feature-login → C1

Make two commits on feature-login:
  HEAD → feature-login → C3 → C2 → C1
  main → C1  (unchanged)

Switch back to main and make a commit there:
  HEAD → main → C4 → C1
  feature-login → C3 → C2 → C1
```

### Creating and Switching Branches

```bash
# List all local branches (* marks the current branch)
git branch

# List all branches including remote-tracking branches
git branch -a

# Create a new branch (stays on current branch)
git branch feature-login

# Switch to an existing branch
git switch feature-login
# (older syntax, still works):
git checkout feature-login

# Create a new branch AND switch to it in one step
git switch -c feature-login
# (older syntax):
git checkout -b feature-login

# Create a branch from a specific commit or tag
git switch -c hotfix-v1 v1.2.0

# Delete a branch (only if it's been merged)
git branch -d feature-login

# Force delete a branch (even if unmerged — use carefully!)
git branch -D abandoned-experiment

# Rename a branch
git branch -m old-name new-name
```

### Merging Branches

```bash
# Merge feature-login INTO main:
# 1. First switch to the branch you want to merge INTO
git switch main

# 2. Merge the feature branch
git merge feature-login

# Fast-forward merge (no diverging history):
# Updating a3f4b9c..7d2e1f0
# Fast-forward
#  login.py | 45 ++++++++++++++++++++
#  1 file changed, 45 insertions(+)

# Three-way merge (both branches have new commits):
# Merge made by the 'ort' strategy.
#  login.py | 45 +++++++++
#  1 file changed, 45 insertions(+)

# Merge with a descriptive commit message (no fast-forward)
git merge --no-ff feature-login -m "Merge feature-login into main"

# Abort a merge that's in progress (if there are conflicts you can't resolve)
git merge --abort
```

### Fast-Forward vs. Three-Way Merge

```
FAST-FORWARD (clean, linear history):
  Before:
    main:         C1
    feature-nav:  C1 → C2 → C3

  After git merge feature-nav:
    main:         C1 → C2 → C3
    (main pointer just moved forward, no merge commit)

THREE-WAY MERGE (parallel history):
  Before:
    main:         C1 → C4
    feature-nav:  C1 → C2 → C3

  After git merge feature-nav:
    main:         C1 → C4 → M1  (M1 is the merge commit)
                    ↗
              C2 → C3
    (merge commit M1 has two parents: C4 and C3)
```

### Viewing Branch History

```bash
# Graph view of all branches
git log --oneline --graph --all

# Example output:
# *   a1b2c3d (HEAD -> main) Merge feature-login into main
# |\
# | * 7e8f9a0 (feature-login) Add password validation
# | * 4b5c6d1 Add login form HTML
# * | 2d3e4f5 Update homepage banner
# |/
# * 1c2d3e4 Initial commit

# List branches with their latest commit
git branch -v

# Show which branches have been merged into current branch
git branch --merged

# Show branches NOT yet merged
git branch --no-merged
```

### Common Branching Strategies

**Feature Branch Workflow (most common for small teams):**
```
main          ─────────────────────────────────── (always stable)
                   ↗       ↘   ↗        ↘
feature/login ────           fix/nav ─────
```

**Git Flow (larger teams with releases):**
```
main         ─────────────────────────────────── (production releases)
develop      ──────────────────────────────────  (integration branch)
feature/*        ────    ────                    (individual features)
release/*              ────                      (release preparation)
hotfix/*                      ────               (urgent production fixes)
```

**GitHub Flow (simple, CI/CD friendly):**
```
1. Branch off main for every change
2. Open a Pull Request
3. Review and CI checks pass
4. Merge to main
5. Deploy immediately
```

---

## Try It

### Exercise 1 — Create and Work on a Feature Branch

```bash
# Set up a fresh practice repo
mkdir ~/branch-practice
cd ~/branch-practice
git init
echo "# My App" > README.md
git add README.md
git commit -m "Initial commit"

# Check current state
git log --oneline --graph --all

# Create and switch to a feature branch
git switch -c feature-about-page

# Do some work on this branch
echo "<h1>About Us</h1>" > about.html
git add about.html
git commit -m "Add about page HTML"

echo "body { font-family: sans-serif; }" > style.css
git add style.css
git commit -m "Add basic CSS styles"

# View the branch graph
git log --oneline --graph --all

# Switch back to main and make a different commit
git switch main
echo "print('App started')" > app.py
git add app.py
git commit -m "Add app entry point"

# View the diverged history
git log --oneline --graph --all
```

---

### Exercise 2 — Merge the Feature Branch

```bash
cd ~/branch-practice

# Merge the feature branch into main
git switch main
git merge feature-about-page

# View the merged history
git log --oneline --graph --all

# Clean up: delete the merged branch
git branch -d feature-about-page

# Verify it's gone
git branch
```

---

### Exercise 3 — Parallel Branches

Practice working on two feature branches simultaneously, simulating a team:

```bash
cd ~/branch-practice

# Create two branches from main
git switch -c feature-header
echo "<header><h1>My App</h1></header>" > header.html
git add header.html
git commit -m "Add site header"

# Switch to main, branch again
git switch main
git switch -c feature-footer
echo "<footer><p>Copyright 2024</p></footer>" > footer.html
git add footer.html
git commit -m "Add site footer"

# Go back to main and view both branches
git switch main
git log --oneline --graph --all

# Merge both (in sequence)
git merge feature-header
git merge feature-footer
git log --oneline --graph --all

# Clean up
git branch -d feature-header
git branch -d feature-footer
git log --oneline --graph --all
```

---

## Summary

Branches are Git's mechanism for parallel, isolated development. Each branch is a lightweight pointer to a commit, costing almost nothing to create or delete. The standard workflow is to create a feature branch off `main`, develop and commit on that branch, then merge it back when ready. Fast-forward merges keep history linear when possible; three-way merges create a merge commit that records the convergence of parallel work. Branching is the foundation of almost all professional Git workflows, enabling teams to work simultaneously on multiple features and fixes without stepping on each other's code.
