"""
Lesson 04: REST API Client — GitHub Repositories
Module 06 — Python Projects

A command-line GitHub API client that demonstrates:
  - Making authenticated and unauthenticated HTTP requests with httpx
  - Pydantic models for response validation and type safety
  - Handling rate limiting, 404 errors, and network failures
  - Pagination (fetching all pages of results)
  - Filtering and sorting by CLI arguments

Usage:
    python main.py octocat
    python main.py torvalds --language C
    python main.py python --language Python --limit 20
    python main.py nonexistentuser12345

Set a GitHub token to increase rate limit from 60 to 5000 req/hour:
    export GITHUB_TOKEN=ghp_your_token_here
    python main.py octocat
"""

import argparse
import os
import sys
from datetime import datetime, timezone

import httpx
from pydantic import BaseModel, Field, HttpUrl, field_validator


# ─────────────────────────────────────────────────────────────────────────────
# PYDANTIC MODELS — define the shape of the API response
# Pydantic validates that the JSON we receive has the fields we expect
# and converts types automatically (e.g. strings → datetime).
# ─────────────────────────────────────────────────────────────────────────────

class Repository(BaseModel):
    """A GitHub repository as returned by the API."""

    name:             str
    full_name:        str
    description:      str | None = None
    html_url:         str
    language:         str | None = None
    stargazers_count: int = Field(alias="stargazers_count", default=0)
    forks_count:      int = 0
    open_issues_count:int = 0
    updated_at:       datetime | None = None
    is_fork:          bool = Field(alias="fork", default=False)
    topics:           list[str] = []
    license_name:     str | None = None

    # Pydantic V2 uses model_config to allow population by alias
    model_config = {"populate_by_name": True}

    @field_validator("description", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        """Treat empty description strings as None."""
        if v == "":
            return None
        return v

    @property
    def updated_ago(self) -> str:
        """Human-readable 'X days ago' string."""
        if not self.updated_at:
            return "unknown"
        now   = datetime.now(timezone.utc)
        delta = now - self.updated_at
        days  = delta.days
        if days == 0:
            return "today"
        if days == 1:
            return "yesterday"
        if days < 30:
            return f"{days} days ago"
        if days < 365:
            return f"{days // 30} months ago"
        return f"{days // 365} years ago"


class GitHubUser(BaseModel):
    """Minimal GitHub user info."""
    login:       str
    name:        str | None = None
    public_repos:int = 0
    followers:   int = 0
    bio:         str | None = None


# ─────────────────────────────────────────────────────────────────────────────
# API CLIENT
# ─────────────────────────────────────────────────────────────────────────────

GITHUB_API = "https://api.github.com"

class GitHubClient:
    """Thin wrapper around the GitHub REST API v3.

    Uses httpx (a modern requests-compatible library with HTTP/2 support).
    Handles rate limiting, pagination, and authentication.
    """

    def __init__(self, token: str | None = None) -> None:
        self.token   = token
        self.headers = {
            "Accept":     "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "GitHub-API-Tutorial/1.0 (educational project)",
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def _get(self, url: str, params: dict | None = None) -> httpx.Response:
        """Make a single GET request with rate-limit awareness."""
        with httpx.Client(headers=self.headers, timeout=15.0) as client:
            response = client.get(url, params=params)

        self._check_rate_limit(response)

        if response.status_code == 404:
            raise ValueError(f"Not found: {url}")
        if response.status_code == 403:
            raise PermissionError(f"Forbidden (check your token): {url}")

        response.raise_for_status()
        return response

    def _check_rate_limit(self, response: httpx.Response) -> None:
        """Log remaining rate limit from response headers."""
        remaining = response.headers.get("X-RateLimit-Remaining")
        limit     = response.headers.get("X-RateLimit-Limit")
        reset_ts  = response.headers.get("X-RateLimit-Reset")

        if remaining is not None and int(remaining) < 5:
            reset_time = datetime.fromtimestamp(int(reset_ts), tz=timezone.utc)
            print(
                f"  Warning: only {remaining}/{limit} API calls remaining. "
                f"Resets at {reset_time.strftime('%H:%M:%S UTC')}",
                file=sys.stderr,
            )

    def get_user(self, username: str) -> GitHubUser:
        """Fetch public profile for a GitHub user."""
        url  = f"{GITHUB_API}/users/{username}"
        resp = self._get(url)
        return GitHubUser.model_validate(resp.json())

    def get_repos(
        self,
        username: str,
        per_page: int = 100,
        max_pages: int = 10,
    ) -> list[Repository]:
        """
        Fetch ALL public repositories for a user, following pagination.

        GitHub returns at most `per_page` (max 100) results per request.
        We keep fetching the next page until there's no more data.
        """
        repos: list[Repository] = []
        page  = 1

        while page <= max_pages:
            url    = f"{GITHUB_API}/users/{username}/repos"
            params = {"per_page": per_page, "page": page, "type": "public"}

            try:
                resp = self._get(url, params=params)
            except ValueError:
                break

            batch = resp.json()
            if not batch:
                break   # empty page → we're done

            for item in batch:
                try:
                    repos.append(Repository.model_validate(item))
                except Exception as e:
                    print(f"  Warning: skipped repo {item.get('name')}: {e}",
                          file=sys.stderr)

            # Check Link header for pagination
            # GitHub includes `Link: <...?page=2>; rel="next"` when there's more
            link_header = resp.headers.get("Link", "")
            if 'rel="next"' not in link_header:
                break   # no next page

            page += 1

        return repos


# ─────────────────────────────────────────────────────────────────────────────
# DISPLAY
# ─────────────────────────────────────────────────────────────────────────────

def print_user(user: GitHubUser) -> None:
    name_display = f" ({user.name})" if user.name else ""
    print(f"\n  GitHub: {user.login}{name_display}")
    if user.bio:
        print(f"  Bio:    {user.bio}")
    print(f"  Repos: {user.public_repos}  |  Followers: {user.followers}")

def print_repos(repos: list[Repository]) -> None:
    if not repos:
        print("  No repositories to display.")
        return

    name_w = min(max(len(r.name) for r in repos), 35)
    lang_w = max((len(r.language or "") for r in repos), default=8)
    lang_w = max(lang_w, 8)

    sep = "  " + "─" * (name_w + lang_w + 35)
    print(sep)
    print(
        f"  {'Repository':<{name_w}}  {'Stars':>5}  "
        f"{'Forks':>5}  {'Language':<{lang_w}}  Updated"
    )
    print(sep)

    for r in repos:
        name    = r.name if len(r.name) <= name_w else r.name[:name_w - 2] + ".."
        lang    = r.language or "—"
        desc    = (r.description or "")[:50]
        fork_flag = " [fork]" if r.is_fork else ""
        print(
            f"  {name:<{name_w}}  {r.stargazers_count:>5}  "
            f"{r.forks_count:>5}  {lang:<{lang_w}}  {r.updated_ago}{fork_flag}"
        )
        if desc:
            print(f"  {'':>{name_w}}  {desc}")

    print(sep)
    total_stars = sum(r.stargazers_count for r in repos)
    print(f"  {len(repos)} repositories  |  {total_stars:,} total stars")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch and display a GitHub user's public repositories.",
    )
    parser.add_argument("username", help="GitHub username")
    parser.add_argument(
        "--language", "-l",
        help="filter repositories by programming language (case-insensitive)",
    )
    parser.add_argument(
        "--limit", "-n",
        type=int, default=50, metavar="N",
        help="maximum repositories to show (default: 50)",
    )
    parser.add_argument(
        "--sort",
        choices=["stars", "updated", "forks", "name"],
        default="stars",
        help="sort order (default: stars)",
    )
    parser.add_argument(
        "--include-forks",
        action="store_true",
        help="include forked repositories (excluded by default)",
    )
    args = parser.parse_args()

    token  = os.environ.get("GITHUB_TOKEN")
    client = GitHubClient(token=token)

    if token:
        print("  Authenticated (5,000 requests/hour)")
    else:
        print("  Unauthenticated (60 requests/hour). Set GITHUB_TOKEN for more.")

    # ── Fetch user info ───────────────────────────────────────────────────────
    print(f"\n  Fetching profile for '{args.username}' ...")
    try:
        user = client.get_user(args.username)
    except ValueError:
        print(f"  Error: user '{args.username}' not found.", file=sys.stderr)
        sys.exit(1)
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        print(f"  Network error: {e}", file=sys.stderr)
        sys.exit(1)

    print_user(user)

    # ── Fetch repositories ────────────────────────────────────────────────────
    print(f"\n  Fetching repositories ...")
    try:
        repos = client.get_repos(args.username)
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        print(f"  Network error: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"  Retrieved {len(repos)} repositories.")

    # ── Filter ────────────────────────────────────────────────────────────────
    if not args.include_forks:
        repos = [r for r in repos if not r.is_fork]
        print(f"  {len(repos)} after excluding forks.")

    if args.language:
        lang_filter = args.language.lower()
        repos = [r for r in repos if (r.language or "").lower() == lang_filter]
        print(f"  {len(repos)} written in '{args.language}'.")

    # ── Sort ──────────────────────────────────────────────────────────────────
    sort_keys = {
        "stars":   lambda r: r.stargazers_count,
        "forks":   lambda r: r.forks_count,
        "updated": lambda r: r.updated_at or datetime.min.replace(tzinfo=timezone.utc),
        "name":    lambda r: r.name.lower(),
    }
    reverse = args.sort != "name"
    repos.sort(key=sort_keys[args.sort], reverse=reverse)

    # ── Display ───────────────────────────────────────────────────────────────
    displayed = repos[:args.limit]
    print()
    print_repos(displayed)

    if len(repos) > args.limit:
        print(f"\n  (showing {args.limit} of {len(repos)} — use --limit to see more)")


if __name__ == "__main__":
    main()


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a --json flag that outputs the result as pretty-printed JSON to stdout
#    instead of the formatted table. This makes the tool composable with jq.
#
# 2. Fetch each repository's contributors (GET /repos/{owner}/{repo}/contributors)
#    and add a "Top contributor" column to the table. Think about rate limits!
# ─────────────────────────────────────────────────────────────────────────────
