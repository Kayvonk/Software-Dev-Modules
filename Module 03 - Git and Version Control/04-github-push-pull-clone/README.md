# GitHub: Push, Pull, and Clone

## What You'll Learn

- What GitHub is and how it relates to Git
- How to connect a local repository to a remote on GitHub
- How to push your commits to GitHub and pull others' commits
- How to clone an existing repository to your machine
- How to set up SSH keys for passwordless authentication

---

## Explanation

**Git** is the version control system — the tool that runs on your computer and tracks your commits. **GitHub** is a website that hosts Git repositories in the cloud. They are separate things: Git is the engine, GitHub is a garage and showroom. You could use Git without GitHub (and many teams do, using private servers or alternatives like GitLab or Bitbucket), but GitHub is by far the most popular hosting platform and has become the de facto home of open-source software.

When you host a repository on GitHub, it becomes a **remote** — a version of your repo stored somewhere else. Your local repo and the remote stay in sync through two operations: **push** (uploading your new commits to the remote) and **pull** (downloading the remote's new commits to your local). Think of it like a shared Google Doc — you work locally, then sync. The key difference is that Git's sync is explicit: you control exactly when to push and when to pull, rather than it happening automatically.

**Cloning** is how you get a copy of someone else's repository (or your own, on a new machine). `git clone <url>` downloads the entire repository — all files, all branches, and the complete commit history — and sets up the remote connection automatically. Cloning is also the standard way to start contributing to an open-source project: clone it, create a branch, make changes, and eventually submit them for review.

Authentication is a critical topic. GitHub used to accept username and password for `git push`, but now requires more secure methods. The two main options are **HTTPS with a Personal Access Token (PAT)** or **SSH keys**. SSH keys are strongly preferred for daily development: you generate a key pair (public + private), upload the public key to GitHub, and from then on `git push` and `git pull` work silently without any password prompts.

---

## Key Concepts

### Git Remotes

```bash
# View configured remotes for the current repo
git remote -v

# Typical output after cloning or adding a remote:
# origin  git@github.com:alice/my-project.git (fetch)
# origin  git@github.com:alice/my-project.git (push)

# 'origin' is the conventional name for the primary remote

# Add a remote manually (for a repo initialized locally)
git remote add origin git@github.com:yourusername/my-project.git

# Change the URL of an existing remote
git remote set-url origin git@github.com:yourusername/new-name.git

# Remove a remote
git remote remove origin

# Add a second remote (e.g., a fork)
git remote add upstream git@github.com:original-author/project.git
```

### Pushing to GitHub

```bash
# Push the current branch to its remote tracking branch
git push

# Push and set the upstream (first push of a new branch)
git push -u origin main
git push -u origin feature-login    # first push of a feature branch

# After setting -u, subsequent pushes are just:
git push

# Push a specific branch
git push origin feature-login

# Push all local branches
git push --all origin

# Delete a remote branch
git push origin --delete old-branch

# Force push (DANGEROUS — rewrites remote history)
# Only use on branches that haven't been shared with others
git push --force-with-lease    # safer force push
```

### Pulling from GitHub

```bash
# Fetch remote changes AND merge into current branch
git pull

# Equivalent to:
git fetch origin
git merge origin/main

# Pull and rebase instead of merge (cleaner history)
git pull --rebase

# Pull a specific remote branch
git pull origin main

# Fetch without merging (safe — just updates remote-tracking branches)
git fetch origin

# After fetching, see what changed without merging:
git log HEAD..origin/main --oneline

# Then decide to merge:
git merge origin/main
```

### Cloning a Repository

```bash
# Clone via SSH (recommended if SSH keys are set up)
git clone git@github.com:username/repository.git

# Clone via HTTPS
git clone https://github.com/username/repository.git

# Clone into a specific directory name
git clone git@github.com:username/repository.git my-local-name

# Clone only the latest snapshot (shallow clone — no full history)
# Useful for very large repos when you just need the current code
git clone --depth 1 git@github.com:username/repository.git

# After cloning, the remote 'origin' is automatically configured
cd repository
git remote -v    # shows origin pointing to the cloned URL
```

### Setting Up SSH Keys

SSH keys are the recommended way to authenticate with GitHub. You create a key pair — private key stays on your machine, public key goes on GitHub.

```bash
# Step 1: Generate an SSH key pair (Ed25519 is modern and secure)
ssh-keygen -t ed25519 -C "your@email.com"
# Press Enter to accept the default file location (~/.ssh/id_ed25519)
# Optionally set a passphrase for extra security

# Step 2: Start the SSH agent and add your key
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# Step 3: Copy your PUBLIC key to the clipboard
# macOS:
cat ~/.ssh/id_ed25519.pub | pbcopy
# Linux:
cat ~/.ssh/id_ed25519.pub | xclip -selection clipboard
# Windows (Git Bash):
cat ~/.ssh/id_ed25519.pub | clip

# Step 4: Add to GitHub
# Go to: GitHub → Settings → SSH and GPG keys → New SSH key
# Paste your public key and give it a descriptive title

# Step 5: Test the connection
ssh -T git@github.com
# Expected: Hi username! You've successfully authenticated...
```

### Creating a New Repo on GitHub and Connecting It

**Scenario A: New local project, push to new GitHub repo:**
```bash
# 1. Create the repo on GitHub.com (via the web interface)
#    Check "Do NOT initialize with README" (we'll push our own)

# 2. Locally:
mkdir my-project && cd my-project
git init
echo "# My Project" > README.md
git add README.md
git commit -m "Initial commit"

# 3. Connect and push
git remote add origin git@github.com:yourusername/my-project.git
git push -u origin main
```

**Scenario B: Start from GitHub (clone then work):**
```bash
# 1. Create repo on GitHub (optionally initialize with README)
# 2. Clone it
git clone git@github.com:yourusername/my-project.git
cd my-project

# 3. Make changes, commit, push
echo "hello" > test.txt
git add test.txt
git commit -m "Add test file"
git push
```

### The Daily Push/Pull Workflow

```
Morning:
  git pull                  # get teammates' latest work

During the day:
  git add .                 # stage your work
  git commit -m "message"   # commit regularly

End of day / when ready to share:
  git push                  # share with the team

If a teammate pushed something new while you were working:
  git pull --rebase         # get their changes, replay yours on top
  git push                  # then push again
```

---

## Try It

### Exercise 1 — Set Up SSH and Connect to GitHub

1. Create a GitHub account at https://github.com if you don't have one
2. Follow the SSH key setup steps in the Key Concepts section above
3. Test the connection: `ssh -T git@github.com`
4. Create a new repository on GitHub called `git-learning` (leave it empty — no README)

---

### Exercise 2 — Push a Local Repo to GitHub

```bash
# Create a local project
mkdir ~/git-learning
cd ~/git-learning
git init

# Create some content
echo "# Git Learning Project" > README.md
echo "This repo tracks my Git learning progress." >> README.md
git add README.md
git commit -m "Add README"

echo "print('Hello, GitHub!')" > hello.py
git add hello.py
git commit -m "Add hello.py"

# Connect to GitHub (use YOUR GitHub username and repo name)
git remote add origin git@github.com:YOUR_USERNAME/git-learning.git

# Push to GitHub
git push -u origin main

# Open https://github.com/YOUR_USERNAME/git-learning in your browser
# Your files and commit history should be visible!
```

---

### Exercise 3 — Clone, Edit, and Push

Simulate the workflow of joining an existing project:

```bash
# Clone your own repo to a different directory (simulates a new machine)
cd ~
git clone git@github.com:YOUR_USERNAME/git-learning.git git-learning-copy
cd git-learning-copy

# Make a change
echo "## Progress Log" >> README.md
echo "- Learned git init, add, commit" >> README.md
echo "- Learned git push, pull, clone" >> README.md

git add README.md
git commit -m "Add progress log to README"
git push

# Now go back to the original directory and pull the changes
cd ~/git-learning
git pull

# Both directories should now have the same README
cat README.md
```

---

## Summary

GitHub is the remote hosting platform that makes Git collaborative and backed up. The three core remote operations are `git clone` (download a full copy of a repo), `git push` (upload your new commits), and `git pull` (download and merge others' new commits). Setting up SSH key authentication removes the friction of passwords and is the standard for professional development. Together, these commands form the backbone of distributed team development.
