# What Is Version Control?

## What You'll Learn

- What version control is and why every developer uses it
- The difference between centralized and distributed version control
- What Git is and why it became the industry standard
- Core vocabulary: repository, commit, history, diff, branch
- The problems that version control solves for solo and team development

---

## Explanation

Imagine you're writing a long essay. As you work, you periodically save the file. Then you make a big change that goes badly — you want to go back to how it was last Tuesday. If you only saved one file, you're stuck. Now imagine ten people are editing the same essay at the same time. How do you track who changed what, and when? How do you merge their changes without losing anyone's work? These are exactly the problems that **version control** solves.

Version control is a system that records every change made to a set of files over time. It maintains a complete **history** — not just the current state, but every previous state, who created it, when, and why (via commit messages). You can jump back to any point in history, compare two versions side-by-side (called a **diff**), and merge changes from multiple contributors. It's like having infinite undo, combined with a full audit trail, combined with a collaborative workspace — all at once.

There are two main approaches: **centralized** and **distributed**. In a centralized system (like SVN or CVS), there's one central server that holds the history. Developers check out files, make changes, and commit back to that single server. This has a critical weakness: if the server goes down, nobody can work. **Distributed** version control (DVCS) — which is what **Git** uses — gives every developer a complete copy of the entire repository, including its full history. There is no single point of failure. You can commit, branch, and review history entirely offline.

**Git** was created in 2005 by Linus Torvalds (the creator of Linux) specifically to manage the Linux kernel's development. It was designed to be fast, handle large projects, and support distributed workflows. Today, Git is used by virtually every software project in the world, from personal hobby projects to the Linux kernel (which has millions of commits). Combined with hosting platforms like **GitHub**, **GitLab**, and **Bitbucket**, Git has become the universal language of collaborative software development.

---

## Key Concepts

### Core Vocabulary

```
Repository (repo)
  The folder that contains your project AND its complete history.
  A .git/ directory at the root stores all the version data.

Commit
  A snapshot of all tracked files at a specific point in time.
  Has a unique ID (SHA hash), author, timestamp, and message.

History
  The chronological sequence of all commits in a repository.
  Visualized as a chain, each commit pointing to its parent.

Working Directory
  The files you actually see and edit in your project folder.
  These are not yet saved to Git history until you commit.

Staging Area (Index)
  A preparation zone. You add changes here before committing.
  Lets you choose exactly which changes go into a commit.

Branch
  A parallel line of development. The default is called 'main'
  (or 'master' in older repos). You create branches to work on
  features without affecting the main codebase.

Merge
  Combining changes from one branch into another.

Remote
  A version of the repository hosted elsewhere (GitHub, etc.).
  You push your commits to share them; pull to receive others'.

Clone
  Making a complete copy of a remote repository on your machine.

Diff
  A comparison showing exactly what changed between two versions.
```

### The Problems Git Solves

```
Problem: "I accidentally deleted code I needed"
  Git solution: Every commit is saved. Restore it with git checkout.

Problem: "My coworker's changes broke my code"
  Git solution: Each developer works on a branch. Test before merging.

Problem: "I don't know why this code was written this way"
  Git solution: git log and git blame show who wrote what and when.

Problem: "I want to experiment without breaking the main code"
  Git solution: Create a branch. Merge it if the experiment succeeds.

Problem: "We need to release a hotfix but a big feature is in progress"
  Git solution: Hotfix branch from main; feature branch runs separately.

Problem: "Our server caught fire and we lost everything"
  Git solution: Every developer has a full copy. Just push to a new server.
```

### What a Repository Looks Like

```
my-project/           ← your working directory
├── .git/             ← Git stores ALL history here (don't touch!)
│   ├── HEAD          ← points to current branch
│   ├── objects/      ← all commits, files, trees stored as blobs
│   ├── refs/         ← branch and tag pointers
│   └── config        ← repository-level git settings
├── src/
│   └── main.py
├── tests/
│   └── test_main.py
└── README.md
```

### What a Commit History Looks Like

```
Commit C3 (HEAD → main)
│   Author: Alice
│   Date: 2024-01-15
│   Message: "Add user authentication"
│
Commit C2
│   Author: Bob
│   Date: 2024-01-14
│   Message: "Fix bug in login form validation"
│
Commit C1
│   Author: Alice
│   Date: 2024-01-12
│   Message: "Initial commit: project structure"
│
(root)
```

### Centralized vs. Distributed Version Control

```
CENTRALIZED (SVN):
  Developer A ──┐
  Developer B ──┼──► Central Server (single copy of history)
  Developer C ──┘
  
  Weakness: server down = everyone is blocked.

DISTRIBUTED (Git):
  Developer A (full copy)  ←─┐
  Developer B (full copy)  ←─┼─► Remote (GitHub) (full copy)
  Developer C (full copy)  ←─┘

  Every copy is complete. Work offline. No single point of failure.
```

---

## Try It

### Exercise 1 — Think Through a Version Control Scenario

Before writing any Git commands, think through these scenarios. For each, write (in plain language) how version control helps:

1. You're building a personal website. You have a working version. You want to try a completely different navigation design, but you're not sure if it'll look good. How does version control help?

2. You and a classmate are both working on a Python script together. You're adding a `calculate_tax()` function while they're fixing the `load_csv()` function. How does version control let you both work simultaneously?

3. A bug was reported in production. You track it down and find the code was working three weeks ago but is broken now. You want to find exactly which change broke it. How does version control help?

4. Your hard drive dies. You lose everything. How does version control (with a remote like GitHub) help you recover?

---

### Exercise 2 — Explore a Real Repository's History

Look at the history of a real open-source project:

1. Go to https://github.com/torvalds/linux in your browser
2. Click "commits" to see the commit history
3. Click on any single commit — observe:
   - The commit message
   - The author and date
   - The diff (green = added, red = removed)
4. Go back and look at the branches: click the branch dropdown
5. Try https://github.com/python/cpython (Python's source code)

Alternatively, use the GitHub CLI or `git log` once you have a repo set up in later lessons.

---

### Exercise 3 — Install Git and Configure It

```bash
# Check if Git is already installed
git --version
# Expected: git version 2.x.x

# Install if needed:
# macOS: brew install git
# Ubuntu: sudo apt install git
# Windows: winget install Git.Git
#          (or download from https://git-scm.com)

# IMPORTANT: Configure your identity (used in every commit)
git config --global user.name "Your Full Name"
git config --global user.email "your@email.com"

# Set your preferred editor (for commit messages)
git config --global core.editor "code --wait"   # VSCode
# git config --global core.editor "nano"        # nano (simpler)
# git config --global core.editor "vim"         # vim

# Set the default branch name to 'main' (modern standard)
git config --global init.defaultBranch main

# Verify your configuration
git config --list

# Where is the config stored?
cat ~/.gitconfig
```

---

## Summary

Version control is the practice of systematically tracking every change to your codebase over time, along with who made the change and why. Git is the distributed version control system that has become the universal standard in software development. With Git, every developer holds a complete copy of the project's history, enabling offline work, fearless experimentation through branches, and powerful collaboration — all while maintaining a complete audit trail of every change ever made.
