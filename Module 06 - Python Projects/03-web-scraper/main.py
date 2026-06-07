"""
Lesson 03: Web Scraper — Hacker News
Module 06 — Python Projects

Scrapes the Hacker News front page and displays a filtered, sorted summary.
Demonstrates:
  - HTTP GET with requests (error handling, timeouts, headers)
  - HTML parsing with BeautifulSoup
  - Filtering and sorting scraped data
  - Formatted console output
  - Saving results to JSON

Usage:
    python main.py
    python main.py --min-score 100
    python main.py --limit 20
    python main.py --output hn_results.json

ETHICS NOTE:
    This script scrapes a public website. Always:
      - Check robots.txt before scraping  (https://news.ycombinator.com/robots.txt)
      - Add delays between requests (this script makes only ONE request)
      - Identify yourself in the User-Agent header
      - Use the official API if one exists (HN has one at hacker-news.firebaseio.com)
    Hacker News's robots.txt allows scraping the front page.
"""

import argparse
import json
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup


# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

HN_URL     = "https://news.ycombinator.com"
USER_AGENT = (
    "Mozilla/5.0 (compatible; HN-Scraper-Tutorial/1.0; "
    "educational project — github.com/example)"
)


# ─────────────────────────────────────────────────────────────────────────────
# DATA MODEL
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Story:
    rank:           int
    title:          str
    url:            str
    score:          int
    comment_count:  int
    hn_discussion:  str   # link to HN comments page

    def to_dict(self) -> dict:
        return asdict(self)


# ─────────────────────────────────────────────────────────────────────────────
# HTTP FETCH
# ─────────────────────────────────────────────────────────────────────────────

def fetch_page(url: str, timeout: int = 10) -> str:
    """
    Fetch a URL and return the response body as a string.

    Handles:
        - Connection errors (DNS failure, refused connection)
        - Timeouts
        - HTTP error status codes (4xx, 5xx)
        - Rate limiting (429 Too Many Requests)
    """
    headers = {
        "User-Agent": USER_AGENT,
        # Tell the server we accept HTML
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        response = requests.get(url, headers=headers, timeout=timeout)

        if response.status_code == 429:
            # Rate limited — report how long to wait
            retry_after = response.headers.get("Retry-After", "unknown")
            raise RuntimeError(
                f"Rate limited (429). Retry after {retry_after} seconds."
            )

        # raise_for_status raises requests.HTTPError for 4xx and 5xx responses
        response.raise_for_status()

        return response.text

    except requests.exceptions.ConnectionError as e:
        raise RuntimeError(f"Could not connect to {url}: {e}") from e
    except requests.exceptions.Timeout:
        raise RuntimeError(f"Request to {url} timed out after {timeout}s")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"HTTP error: {e.response.status_code} {e.response.reason}")


# ─────────────────────────────────────────────────────────────────────────────
# HTML PARSING
# ─────────────────────────────────────────────────────────────────────────────

def parse_stories(html: str) -> list[Story]:
    """
    Parse Hacker News HTML and extract story data.

    HN's HTML structure (as of 2024):
      <tr class="athing" id="<item_id>">
        <td class="title"><span class="rank">1.</span>
          <a class="titlelink" href="...">Title</a>
        </td>
      </tr>
      <tr>  (the "subtext" row directly below)
        <td class="subtext">
          <span class="score">123 points</span>
          ... <a href="item?id=...">456 comments</a>
        </td>
      </tr>

    BeautifulSoup makes navigating this structure straightforward.
    We check for missing elements at every step — HTML changes without notice.
    """
    soup   = BeautifulSoup(html, "html.parser")
    stories: list[Story] = []

    # Each story occupies TWO <tr> rows: the title row and the subtext row
    story_rows = soup.find_all("tr", class_="athing")

    for rank, row in enumerate(story_rows, start=1):
        try:
            item_id = row.get("id", "")

            # ── Title and URL ────────────────────────────────────────────────
            title_cell = row.find("td", class_="title")
            if not title_cell:
                continue

            # Look for the title link — class changed over the years
            link = title_cell.find("a", class_="titlelink")
            if not link:
                link = title_cell.find("a")   # fallback
            if not link:
                continue

            title     = link.get_text(strip=True)
            story_url = link.get("href", "")

            # Some HN posts are "Ask HN" or "Show HN" with relative URLs
            if story_url.startswith("item?"):
                story_url = f"{HN_URL}/{story_url}"

            # ── Subtext row (score, comments) ────────────────────────────────
            subtext_row = row.find_next_sibling("tr")
            score         = 0
            comment_count = 0

            if subtext_row:
                subtext = subtext_row.find("td", class_="subtext")
                if not subtext:
                    # older fallback class name
                    subtext = subtext_row.find("td", class_="subline")

                if subtext:
                    # Score: <span class="score">123 points</span>
                    score_tag = subtext.find("span", class_="score")
                    if score_tag:
                        score_text = score_tag.get_text(strip=True)
                        score = int(score_text.split()[0])   # "123 points" → 123

                    # Comments: the last <a> that contains "comment"
                    links_in_subtext = subtext.find_all("a")
                    for a in reversed(links_in_subtext):
                        text = a.get_text(strip=True).lower()
                        if "comment" in text or "discuss" in text:
                            comment_text = text.split()[0]
                            if comment_text.isdigit():
                                comment_count = int(comment_text)
                            break

            hn_discussion = f"{HN_URL}/item?id={item_id}"

            stories.append(Story(
                rank=rank,
                title=title,
                url=story_url,
                score=score,
                comment_count=comment_count,
                hn_discussion=hn_discussion,
            ))

        except (ValueError, AttributeError, TypeError) as e:
            # Skip malformed entries rather than crashing the whole run
            print(f"  Warning: skipped story #{rank}: {e}", file=sys.stderr)
            continue

    return stories


# ─────────────────────────────────────────────────────────────────────────────
# DISPLAY
# ─────────────────────────────────────────────────────────────────────────────

def print_stories(stories: list[Story]) -> None:
    """Print a formatted table of stories."""
    if not stories:
        print("  No stories to display.")
        return

    # Dynamic column widths
    title_w = min(max(len(s.title) for s in stories), 60)

    sep = "  " + "─" * (title_w + 35)
    print(sep)
    print(f"  {'#':>3}  {'Score':>5}  {'Comments':>8}  {'Title':<{title_w}}")
    print(sep)

    for s in stories:
        title = s.title if len(s.title) <= title_w else s.title[:title_w - 3] + "..."
        print(
            f"  {s.rank:>3}  {s.score:>5}  {s.comment_count:>8}  {title:<{title_w}}"
        )

    print(sep)
    print(f"  {len(stories)} stories shown")
    print()

    # Print URLs separately so the table stays clean
    print("  URLs:")
    for s in stories:
        url_display = s.url if len(s.url) <= 70 else s.url[:67] + "..."
        print(f"  [{s.rank:>2}] {url_display}")


# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────

def save_results(stories: list[Story], output_path: Path) -> None:
    """Save stories to a JSON file with metadata."""
    data = {
        "scraped_at": datetime.now().isoformat(timespec="seconds"),
        "source":     HN_URL,
        "count":      len(stories),
        "stories":    [s.to_dict() for s in stories],
    }
    output_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"  Saved {len(stories)} stories to {output_path}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scrape Hacker News front page and display top stories.",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=50,
        metavar="N",
        help="only show stories with score >= N (default: 50)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=30,
        metavar="N",
        help="maximum number of stories to show (default: 30)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        metavar="FILE",
        help="save results to this JSON file",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="HTTP request timeout in seconds (default: 10)",
    )

    args = parser.parse_args()

    print(f"\n  Fetching {HN_URL} ...")

    try:
        html = fetch_page(HN_URL, timeout=args.timeout)
    except RuntimeError as e:
        print(f"  Error: {e}", file=sys.stderr)
        sys.exit(1)

    print("  Parsing stories ...")
    all_stories = parse_stories(html)
    print(f"  Found {len(all_stories)} stories on the front page.")

    # Filter by score
    filtered = [s for s in all_stories if s.score >= args.min_score]
    print(f"  {len(filtered)} stories have score >= {args.min_score}")

    # Sort by score descending
    filtered.sort(key=lambda s: s.score, reverse=True)

    # Apply limit
    displayed = filtered[:args.limit]

    print()
    print_stories(displayed)

    if args.output:
        save_results(displayed, args.output)


if __name__ == "__main__":
    main()


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a --sort flag with options: score (default), comments, rank.
#    When --sort comments is passed, sort by comment count instead.
#
# 2. Add a --search keyword flag that filters stories to only those whose
#    title contains the keyword (case-insensitive).
# ─────────────────────────────────────────────────────────────────────────────
