# Lesson 06 — GitHub Actions CI/CD

## What You'll Learn
How to set up automated testing and deployment using GitHub Actions — the CI/CD system built into GitHub.

---

## 1. What Is CI/CD?

**Continuous Integration (CI):** Every time code is pushed, automatically run tests and checks. Catches bugs before they reach production.

**Continuous Deployment (CD):** If CI passes, automatically deploy to production (or staging). No manual deploy steps.

Together: push code → tests run → if green, deploy. Automatically.

---

## 2. GitHub Actions Concepts

| Term | Meaning |
|------|---------|
| **Workflow** | A YAML file defining automated steps |
| **Trigger** | What starts the workflow (`push`, `pull_request`, `schedule`) |
| **Job** | A group of steps that run on a single machine |
| **Step** | A single command or action |
| **Action** | A reusable step from the marketplace (`actions/checkout`, etc.) |
| **Runner** | The machine that runs jobs (GitHub-hosted: ubuntu, windows, macos) |

---

## 3. Your First Workflow: Python CI

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov

      - name: Run tests
        run: pytest --cov=. --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v4
```

Every PR now shows a green check or red X before merging.

---

## 4. Matrix Testing

Run tests against multiple Python versions simultaneously:

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.10", "3.11", "3.12"]

    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - run: pip install -r requirements.txt
      - run: pytest
```

---

## 5. Adding a Lint Step

```yaml
      - name: Lint with flake8
        run: |
          pip install flake8
          flake8 . --max-line-length=100 --exclude=.venv

      - name: Type check with mypy
        run: |
          pip install mypy
          mypy . --ignore-missing-imports
```

---

## 6. Continuous Deployment to Render

After tests pass, deploy automatically:

```yaml
  deploy:
    needs: test          # only runs if 'test' job passes
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'   # only on pushes to main

    steps:
      - name: Deploy to Render
        run: |
          curl -X POST "${{ secrets.RENDER_DEPLOY_HOOK_URL }}"
```

In your repository: Settings → Secrets → Add `RENDER_DEPLOY_HOOK_URL` (from Render's dashboard).

---

## 7. Deploy via SSH to a VPS

```yaml
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'

    steps:
      - name: Deploy to server
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: deploy
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            cd /home/deploy/app
            git pull origin main
            source .venv/bin/activate
            pip install -r requirements.txt
            alembic upgrade head
            systemctl restart myapp
```

---

## 8. Docker Build and Push

```yaml
  build-and-push:
    needs: test
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Log in to Docker Hub
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      - name: Build and push
        uses: docker/build-push-action@v5
        with:
          push: true
          tags: myusername/myapp:latest,myusername/myapp:${{ github.sha }}
```

---

## 9. Workflow Tips

- **Secrets** go in repo Settings → Secrets — never in YAML files
- Use `needs:` to make jobs depend on each other
- Use `if:` to run steps only on certain branches or events
- Cache dependencies to speed up workflows:

```yaml
      - name: Cache pip packages
        uses: actions/cache@v4
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
```

- Use `workflow_dispatch` to allow manual triggers from the GitHub UI

---

## 10. The Complete CI.yml in This Lesson

See `.github/workflows/ci.yml` for the full working example.

```bash
# To test locally before pushing (requires act)
brew install act
act push
```

---

## Key Takeaways

- GitHub Actions runs automatically on push/PR — no external CI server needed
- Workflows are YAML files in `.github/workflows/`
- Separate CI (test) and CD (deploy) jobs with `needs:` dependencies
- Store all secrets in GitHub repo settings — never in YAML files
- Matrix builds test against multiple language versions simultaneously
- CD should only run on the `main` branch after CI passes
