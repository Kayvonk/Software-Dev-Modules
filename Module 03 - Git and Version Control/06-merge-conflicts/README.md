# Merge Conflicts

## What You'll Learn

- What a merge conflict is and exactly why it happens
- How to read and interpret conflict markers in files
- How to resolve conflicts manually and with tools
- Strategies for preventing conflicts before they occur
- How to abort a merge and start over if needed

---

## Explanation

A **merge conflict** occurs when Git tries to combine changes from two different branches and finds that both branches modified the same part of the same file in different ways. Git can automatically handle most merges — if you added a function in one branch and your colleague fixed a bug in a different function in another branch, Git merges those changes without any trouble. Conflicts only arise when the exact same lines were changed differently by two different people (or by you on two different branches).

Think of two people editing the same paragraph of a shared document simultaneously and saving different versions. When you try to merge the two saved versions, a human needs to decide: use version A, use version B, or write a new combined version? Git faces the same problem. Rather than guessing, it stops, marks the conflicting sections in the file with special markers, and waits for you to decide. This is the right behavior — Git is being honest about a decision it cannot make for you.

When a conflict occurs, Git inserts **conflict markers** directly into the affected file:
- `<<<<<<< HEAD` marks the start of your version (current branch)
- `=======` separates your version from the incoming version
- `>>>>>>> branch-name` marks the end of the incoming version (the branch being merged)

Your job is to edit the file to the correct final state, removing all conflict markers, then stage the file and complete the commit. The resolved file can contain either version, both versions combined, or a completely new version — whatever is correct for your project.

Preventing conflicts is better than resolving them. The most effective prevention strategies are: keep branches short-lived (merge frequently), communicate with teammates about what areas of code each person is working on, and decompose changes into small, focused PRs. The longer a branch lives and the more the main branch diverges, the more painful the eventual merge will be.

---

## Key Concepts

### When Conflicts Happen

```
Scenario that CAUSES a conflict:

Main branch:
  Line 5: "The background color is blue."

Feature branch (changed line 5):
  Line 5: "The background color is red."

Hotfix branch (also changed line 5):
  Line 5: "The background color is green."

When you try to merge hotfix into main after feature is already merged:
  Git cannot decide: red or green?  → CONFLICT!

Scenario that does NOT cause a conflict:

Main:     added function foo() at line 10
Feature:  added function bar() at line 50

No overlap → Git merges automatically, no conflict.
```

### Conflict Markers Explained

```python
# calculator.py after a conflict

def divide(a, b):
<<<<<<< HEAD
    # My version: simple check
    if b == 0:
        return None
    return a / b
=======
    # Incoming version: raise an error
    if b == 0:
        raise ValueError("Division by zero is not allowed")
    return a / b
>>>>>>> feature/error-handling

```

```
<<<<<<< HEAD
  Everything between here and ======= is YOUR version
  (what exists in the branch you're merging INTO)

=======
  Divider

>>>>>>> feature/error-handling
  Everything between ======= and here is the INCOMING version
  (what's in the branch you're merging FROM)
```

### Resolving a Conflict (Step by Step)

```bash
# Step 1: Attempt the merge — conflict is detected
git merge feature/error-handling
# Auto-merging calculator.py
# CONFLICT (content): Merge conflict in calculator.py
# Automatic merge failed; fix conflicts and then commit the result.

# Step 2: See which files have conflicts
git status
# Both modified:   calculator.py

# Step 3: Open the conflicted file and decide
# Edit calculator.py — remove ALL conflict markers
# Choose the correct final content:
```

```python
# Resolved calculator.py (chose the better error-handling approach):
def divide(a, b):
    # Raise a clear error — don't silently return None
    if b == 0:
        raise ValueError("Division by zero is not allowed")
    return a / b
```

```bash
# Step 4: Stage the resolved file
git add calculator.py

# Step 5: Verify no more conflicts
git status
# All conflicts fixed but you are still merging.
# (use "git commit" to conclude merge)

# Step 6: Complete the merge with a commit
git commit
# Git pre-fills the message: "Merge branch 'feature/error-handling'"
# Save and close the editor to confirm
```

### Aborting a Merge

```bash
# If the conflict is too complex and you want to start over:
git merge --abort

# This returns your working directory to the state before
# you started the merge. You lose nothing — the branches
# are still there, unchanged.

# You can also abort a rebase:
git rebase --abort
```

### Merge Conflict Tools

**VSCode (built-in merge editor):**

When you open a conflicted file in VSCode, it shows:
- "Accept Current Change" (keep HEAD version)
- "Accept Incoming Change" (keep incoming branch version)
- "Accept Both Changes" (keep both, one after the other)
- "Compare Changes" (side-by-side diff view)

Click the appropriate option above each conflict marker.

**Command-line tools:**
```bash
# Use vimdiff as merge tool
git config --global merge.tool vimdiff
git mergetool

# Use VS Code as merge tool
git config --global merge.tool vscode
git config --global mergetool.vscode.cmd 'code --wait $MERGED'
git mergetool

# Show a 3-way diff (base, ours, theirs) in terminal
git diff
```

**Third-party tools:** Beyond Compare, Meld, KDiff3, P4Merge

### git diff — Seeing Changes Before Merging

```bash
# See what will change when you merge (before merging)
git diff main..feature/error-handling

# See what's different between two branches for a specific file
git diff main..feature/error-handling -- calculator.py

# After a conflict, see the diff relative to the merge base
git diff --merge-base feature/error-handling

# Show only which files differ (not the content)
git diff --name-only main..feature/error-handling
```

### Conflict Prevention Strategies

```
1. Merge main into your branch OFTEN
   git fetch origin
   git merge origin/main    # while on your feature branch
   (or: git pull --rebase)

2. Keep branches short-lived
   Aim to merge feature branches within 1–3 days.
   The longer you wait, the more main diverges.

3. Communicate with teammates
   "I'm refactoring utils.py today — avoid that file."
   Use a team chat/standup to coordinate.

4. Break up large changes
   Instead of one PR that rewrites 10 files, do 10 PRs
   that each change 1 file.

5. Use the strangler fig pattern for big refactors
   Add the new system alongside the old one.
   Gradually redirect traffic.
   Remove the old system last.
   This avoids long-lived branches entirely.
```

### Special Conflict Scenarios

```bash
# CONFLICT: Both branches deleted the same file
# Git asks: was it intentionally deleted on both? Keep either version?

# CONFLICT: One branch modified a file, another deleted it
git status
# deleted by us:    filename.txt
# or:
# deleted by them:  filename.txt

# If you want to keep the file:
git add filename.txt

# If you want to delete it:
git rm filename.txt

# Then commit to resolve.

# CONFLICT during rebase (each commit is applied individually)
git rebase main
# ... CONFLICT (content): Merge conflict in file.py
# Fix the conflict, then:
git add file.py
git rebase --continue
# (NOT git commit — for rebase, use --continue)
```

---

## Try It

### Exercise 1 — Create and Resolve a Conflict

```bash
# Set up the scenario
mkdir ~/conflict-practice
cd ~/conflict-practice
git init

# Create the initial file
cat > story.txt << 'EOF'
Once upon a time, there was a developer.
She loved writing code.
The end.
EOF

git add story.txt
git commit -m "Initial story"

# Create two branches that will conflict
git switch -c branch-a
# Change line 2 on branch-a
sed -i 's/She loved writing code./She loved writing Python code./' story.txt
git add story.txt
git commit -m "branch-a: specify Python"

# Go back to main and create branch-b
git switch main
git switch -c branch-b
# Change the SAME line on branch-b
sed -i 's/She loved writing code./She loved writing Rust code./' story.txt
git add story.txt
git commit -m "branch-b: specify Rust"

# Merge branch-a into main first (no conflict)
git switch main
git merge branch-a

# Now try to merge branch-b (this WILL conflict)
git merge branch-b
# CONFLICT!

# Open story.txt and resolve it
cat story.txt    # see the conflict markers

# Edit the file to a good resolution, e.g.:
cat > story.txt << 'EOF'
Once upon a time, there was a developer.
She loved writing both Python and Rust code.
The end.
EOF

# Complete the merge
git add story.txt
git commit
git log --oneline --graph --all
```

---

### Exercise 2 — Conflict in Code

```bash
cd ~/conflict-practice

# Create a Python file on main
cat > app.py << 'EOF'
def greet(name):
    return "Hello, " + name

def main():
    print(greet("World"))

main()
EOF

git add app.py
git commit -m "Add greeting app"

# Branch A: change the greeting format
git switch -c feature/formal-greeting
sed -i 's/return "Hello, " + name/return "Good day, " + name + "."/' app.py
git add app.py
git commit -m "Use formal greeting"

# Branch B: also change the greeting format (different)
git switch main
git switch -c feature/friendly-greeting
sed -i 's/return "Hello, " + name/return "Hey there, " + name + "!"/' app.py
git add app.py
git commit -m "Use friendly greeting"

# Merge formal into main
git switch main
git merge feature/formal-greeting

# Now merge friendly — conflict!
git merge feature/friendly-greeting

# Resolve: pick one, or create a configurable version
# Edit app.py manually, then:
git add app.py
git commit
```

---

### Exercise 3 — Practice Abort and Redo

```bash
cd ~/conflict-practice

# Create a conflict scenario and then abort
git switch -c experimental
echo "experimental feature" >> story.txt
git add story.txt
git commit -m "Add experimental content"

git switch main
echo "main branch update" >> story.txt
git add story.txt
git commit -m "Update main independently"

# Start merge — it will conflict
git merge experimental
git status    # see the conflict

# Decide you're not ready — abort cleanly
git merge --abort
git status    # back to clean state, merge never happened

# Now you can merge when you're actually ready
```

---

## Summary

Merge conflicts are a normal, expected part of collaborative development — not a failure or an emergency. They occur when two branches modify the same lines of a file, and Git correctly refuses to guess which version is correct. Resolving a conflict is a three-step process: find the conflicted files, edit them to the correct final state (removing all conflict markers), and then stage and commit. The best conflict is one that never happens — keep branches small, merge frequently, and communicate with your team about who is working in which areas of the codebase.
