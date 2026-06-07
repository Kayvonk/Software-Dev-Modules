# REST API Client — GitHub Repositories

## What You'll Learn

- How REST APIs work (endpoints, methods, headers, status codes)
- Making HTTP requests with `httpx`
- Validating API responses with Pydantic models
- Handling rate limiting by checking response headers
- Pagination — fetching all pages of results
- Authentication with a Bearer token

## Explanation

REST (Representational State Transfer) APIs are the standard way web services
expose data. You send an HTTP request to a URL (the *endpoint*) with specific
headers, and the server returns JSON. The GitHub API is one of the best-documented
public APIs, making it ideal for learning.

This client fetches a user's repositories, validates the response shape with
Pydantic, and lets you filter and sort the results from the command line.

## Key Concepts

**REST conventions:**

```
GET    /users/{username}           → fetch a user's profile
GET    /users/{username}/repos     → fetch their repositories
GET    /repos/{owner}/{repo}       → fetch one specific repo
POST   /user/repos                 → create a repository (requires auth)
DELETE /repos/{owner}/{repo}       → delete a repository (requires auth)
```

Status codes:
- `200 OK` — success
- `404 Not Found` — resource doesn't exist
- `403 Forbidden` — authenticated but not allowed
- `401 Unauthorized` — authentication required
- `429 Too Many Requests` — rate limited

**Making requests with `httpx`:**

```python
import httpx

headers = {
    "Accept": "application/vnd.github+json",
    "Authorization": "Bearer ghp_your_token",
}

with httpx.Client(headers=headers, timeout=15.0) as client:
    response = client.get("https://api.github.com/users/octocat/repos")

response.raise_for_status()   # raises on 4xx/5xx
data = response.json()        # parse JSON body
```

`httpx` is similar to `requests` but supports async and HTTP/2 natively.

**Pydantic models — validate the response shape:**

```python
from pydantic import BaseModel

class Repository(BaseModel):
    name:             str
    description:      str | None = None
    stargazers_count: int = 0
    language:         str | None = None
    updated_at:       datetime | None = None

# Pydantic validates types, sets defaults, raises on missing required fields
repo = Repository.model_validate(response.json()[0])
print(repo.name, repo.stargazers_count)
```

Without Pydantic you'd write `data["name"]` everywhere and crash on missing keys.
With Pydantic, you define the contract once and get auto-validation everywhere.

**Checking rate limit headers:**

```python
remaining = response.headers.get("X-RateLimit-Remaining")
reset_ts  = response.headers.get("X-RateLimit-Reset")   # Unix timestamp

if int(remaining) < 5:
    reset_time = datetime.fromtimestamp(int(reset_ts))
    print(f"Only {remaining} calls left. Resets at {reset_time}")
```

GitHub's rate limits:
- Unauthenticated: **60 requests/hour** (shared per IP)
- Authenticated: **5,000 requests/hour**

Always check rate limits in production code.

**Pagination — following the Link header:**

```python
page = 1
all_repos = []

while True:
    response = client.get(url, params={"per_page": 100, "page": page})
    batch = response.json()

    if not batch:
        break   # empty page = done

    all_repos.extend(batch)

    # GitHub adds Link header with "next" when there are more pages
    if 'rel="next"' not in response.headers.get("Link", ""):
        break

    page += 1
```

**Bearer token authentication:**

```python
# Set an environment variable — don't hard-code tokens in source code!
import os
token = os.environ.get("GITHUB_TOKEN")

headers = {}
if token:
    headers["Authorization"] = f"Bearer {token}"
```

Generate a token at: GitHub → Settings → Developer Settings → Personal Access Tokens

## Try It

Install dependencies:

```bash
pip install -r requirements.txt
```

Basic usage (no token needed for public data, up to 60 req/hour):

```bash
python main.py octocat
python main.py torvalds --language C --limit 10
python main.py python --sort updated
```

With authentication (5,000 requests/hour):

```bash
# Linux/macOS
export GITHUB_TOKEN=ghp_your_token_here
python main.py your_username

# Windows PowerShell
$env:GITHUB_TOKEN = "ghp_your_token_here"
python main.py your_username
```

## Summary

| Concept | How it's used |
|---|---|
| HTTP GET | `httpx.Client.get(url, params=..., headers=...)` |
| Status codes | `response.raise_for_status()` + specific checks for 404/403 |
| Rate limiting | Read `X-RateLimit-Remaining` header |
| Pagination | Follow `Link: <url>; rel="next"` header |
| Authentication | `Authorization: Bearer <token>` header |
| Response validation | `pydantic.BaseModel.model_validate(response.json())` |
| Secrets management | `os.environ.get("GITHUB_TOKEN")` — never hard-code tokens |

The pattern here — make request, validate response, handle errors — is the same
whether you're calling GitHub, Stripe, Twilio, or any other REST API.
