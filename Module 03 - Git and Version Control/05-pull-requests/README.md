# Pull Requests

## What You'll Learn

- What a pull request (PR) is and why teams use them
- The complete pull request workflow from branch to merge
- How to write a good pull request description
- How to conduct and respond to code reviews
- What CI/CD checks on pull requests are and why they matter

---

## Explanation

A **pull request (PR)** — called a **merge request (MR)** on GitLab — is a formal proposal to merge changes from one branch into another. Despite the name, a pull request is not a Git command; it's a feature of GitHub (and similar platforms) built on top of Git. When you open a pull request, you're asking the repository's maintainers or your teammates to review your changes, discuss them, request modifications if needed, and ultimately approve and merge them.

Think of a pull request like submitting a paper for peer review before publication. You write the paper (write the code), then submit it for review (open the PR). Reviewers read it carefully, leave comments and suggestions (code review), and you respond by revising your work. Once the reviewers are satisfied, the paper is published (the PR is merged). This process catches bugs, improves code quality, spreads knowledge across the team, and maintains a clear record of why every change was made.

Pull requests are central to collaboration in open-source projects. The standard flow is: **fork** the repository (make your own copy on GitHub), clone your fork, create a branch, make changes, push to your fork, and then open a pull request from your fork's branch to the original repository's `main` branch. The project maintainers then review and decide whether to merge. For teams working within one organization, the flow is simpler: branch off the shared repo, push the branch, open a PR within the same repo.

Good pull requests are small, focused, and well-described. A PR that changes 50 lines of code in one logical unit is far easier to review than a PR that changes 2,000 lines across multiple concerns. Professional developers aim for pull requests that can be reviewed in under 30 minutes. The description should explain what the change does, why it was necessary, and how it was tested — giving reviewers the context they need to evaluate it fairly.

---

## Key Concepts

### The Pull Request Workflow

```
1. Create a feature branch
   git switch -c feature/user-profile

2. Do your work and commit
   git add .
   git commit -m "Add user profile page"

3. Push the branch to GitHub
   git push -u origin feature/user-profile

4. Open a Pull Request on GitHub
   GitHub.com → your repo → "Compare & pull request" button
   OR: the URL GitHub shows after pushing

5. Fill in the PR description
   - Title: clear summary of what this does
   - Body: WHY it's needed, WHAT it changes, HOW to test it

6. Request reviewers
   Assign teammates to review your code

7. Respond to review feedback
   Make commits on the same branch — they auto-appear in the PR

8. PR is approved → Merge
   Choose merge strategy (merge commit, squash, rebase)

9. Delete the feature branch
   GitHub offers a "Delete branch" button after merging
```

### Writing a Good PR Description

```markdown
## Summary
Adds a user profile page that displays the user's avatar, bio,
and recent activity feed.

## Motivation
Closes #87 — users have been requesting a way to view their profile.
This was identified as a high-priority feature in the Q1 roadmap.

## Changes
- Added `ProfilePage` component in `src/pages/Profile.jsx`
- Added `/api/users/:id` endpoint in `src/routes/users.js`
- Added `useProfile` custom hook for fetching profile data
- Updated navigation to include profile link when logged in

## How to Test
1. Log in as any test user
2. Click your avatar in the top-right corner
3. Verify the profile page loads with correct data
4. Test with user ID that has no activity (should show empty state)

## Screenshots
[Attach before/after screenshots if UI changed]

## Checklist
- [x] Tests pass locally
- [x] No new linting errors
- [x] Responsive on mobile
- [ ] Design review requested
```

### Merge Strategies

```
1. Merge Commit (--no-ff)
   - Creates a merge commit with two parents
   - Preserves full branch history
   - Good for: tracking when features were merged

   main: ... C1 ─── C4 ──── M (merge commit)
                      ↗
   feature:  C2 ─── C3

2. Squash and Merge
   - Combines ALL commits in the PR into ONE commit
   - Clean, linear main history
   - Good for: when branch has messy "WIP" commits

   main: ... C1 ─── C4 ─── S (squashed commit)
   (feature's C2, C3 combined into S)

3. Rebase and Merge
   - Replays each commit on top of main (no merge commit)
   - Linear history with all original commits preserved
   - Good for: when all individual commits are meaningful

   main: ... C1 ─── C4 ─── C2' ─── C3'
   (C2, C3 from feature replayed as C2', C3')
```

### Code Review Best Practices

**As a reviewer:**
```
DO:
  - Be specific and constructive ("Consider extracting this to a function
    because it's called in three places")
  - Distinguish required changes from suggestions ("Optional: could use
    map() here for clarity")
  - Acknowledge good work ("Nice approach on the caching here")
  - Ask questions to understand intent ("Why did you choose setTimeout
    here instead of setInterval?")
  - Approve when ready, even if minor notes remain

DON'T:
  - Leave vague comments ("this is bad")
  - Block a PR for stylistic preferences when a formatter should handle it
  - Review for more than 1-2 hours in one session (diminishing returns)
  - Nitpick on things that don't affect correctness or readability
```

**As a PR author:**
```
DO:
  - Keep PRs small (aim for under 400 lines changed)
  - Respond to every comment (even just "Fixed" or "Acknowledged")
  - Explain your reasoning if you disagree with a suggestion
  - Push fixes as new commits (don't force-push during review)
  - Mark conversations as resolved after addressing them

DON'T:
  - Take review comments personally — it's about the code
  - Open a PR late on a Friday with "quick fix" 500-line changes
  - Leave PRs open for weeks without attention
```

### GitHub CLI — PRs from the Terminal

If you prefer working from the terminal, the GitHub CLI (`gh`) lets you manage PRs without opening a browser:

```bash
# Install GitHub CLI
# macOS: brew install gh
# Windows: winget install GitHub.cli
# Linux: see https://cli.github.com

# Authenticate
gh auth login

# Create a pull request interactively
gh pr create

# Create a PR with title and body
gh pr create --title "Add user profile page" --body "Closes #87"

# List open PRs
gh pr list

# View a specific PR
gh pr view 42

# Check out a PR locally to test it
gh pr checkout 42

# Approve a PR
gh pr review 42 --approve

# Merge a PR
gh pr merge 42 --squash

# See PR status and CI checks
gh pr status
```

### Forks and Open-Source Contributions

```
Contribution workflow for open-source projects:

1. Fork the repository
   Click "Fork" on GitHub → creates your copy at github.com/YOU/project

2. Clone your fork
   git clone git@github.com:YOU/project.git
   cd project

3. Add upstream remote (the original)
   git remote add upstream git@github.com:ORIGINAL_AUTHOR/project.git

4. Create a feature branch
   git switch -c fix/typo-in-readme

5. Make changes and commit
   git add README.md
   git commit -m "Fix typo in installation section"

6. Keep your fork up to date
   git fetch upstream
   git rebase upstream/main

7. Push to your fork
   git push -u origin fix/typo-in-readme

8. Open a PR from your fork to the original repo
   GitHub will show a "Compare & pull request" banner

9. Wait for maintainer review and respond to feedback
```

---

## Try It

### Exercise 1 — Open Your First Pull Request

```bash
# Using the git-learning repo from the previous lesson

# 1. Create a feature branch
cd ~/git-learning
git switch -c feature/add-notes

# 2. Make some changes
mkdir notes
echo "# Learning Notes" > notes/day-01.md
echo "Today I learned about git init, add, and commit." >> notes/day-01.md

git add notes/
git commit -m "Add learning notes directory with day 1 notes"

# 3. Push the branch
git push -u origin feature/add-notes

# 4. Open GitHub in your browser
# Navigate to: https://github.com/YOUR_USERNAME/git-learning
# You should see a banner: "feature/add-notes had recent pushes"
# Click "Compare & pull request"

# 5. Fill in:
#    Title: "Add learning notes directory"
#    Body: Describe what this adds and why
#    Click "Create pull request"

# 6. Then merge it yourself (since you're the only reviewer):
#    Click "Merge pull request" → "Confirm merge"
#    Click "Delete branch"
```

---

### Exercise 2 — Review a Pull Request

For this exercise, you'll simulate both sides of a code review:

```bash
# Create a PR with a deliberate issue:
cd ~/git-learning
git switch -c feature/calculator

cat > calculator.py << 'EOF'
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    return a / b    # BUG: no check for division by zero!
EOF

git add calculator.py
git commit -m "Add calculator module"
git push -u origin feature/calculator
```

Open a PR on GitHub. Then review your own PR and leave a comment:
- Note the division by zero bug
- Request a fix before merging

Then fix it on the same branch:
```bash
# Fix the bug
cat > calculator.py << 'EOF'
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
EOF

git add calculator.py
git commit -m "Fix: add division by zero check in divide()"
git push
```

The new commit automatically appears in the PR. Now approve and merge.

---

### Exercise 3 — Practice the Fork Workflow

Fork a classmate's (or your own) repository and open a pull request to it:

1. Find a public GitHub repository (try: https://github.com/public-apis/public-apis)
2. Click "Fork" to create your own copy
3. Clone your fork: `git clone git@github.com:YOUR_USERNAME/public-apis.git`
4. Create a branch: `git switch -c practice-contribution`
5. Make a harmless change (fix a typo in the README)
6. Commit and push to your fork
7. Open a PR to the original repository
8. Read the project's CONTRIBUTING.md (if it exists) — most projects have contribution guidelines

Note: You don't need to get the PR merged. The goal is experiencing the workflow.

---

## Summary

Pull requests are the structured interface through which collaborative code review happens. They provide a space to discuss proposed changes before they land in the main branch, enabling teams to catch bugs, maintain code quality, and share knowledge. Whether working on an open-source project (fork → PR) or within a team (feature branch → PR), the pull request workflow is the professional standard for code collaboration in 2024 and beyond.
