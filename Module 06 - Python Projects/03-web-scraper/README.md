# Web Scraper — Hacker News

## What You'll Learn

- How HTTP GET requests work and how to make them with `requests`
- How to parse HTML with `BeautifulSoup`
- Web scraping ethics, robots.txt, and rate limiting
- Handling network errors, missing elements, and HTTP error codes
- Filtering and sorting scraped data
- Saving results to JSON

## Explanation

Web scraping is the process of downloading a web page (an HTTP GET request)
and extracting structured data from the HTML. It's useful when a site doesn't
offer an API. Most real-world scraping is messier than it looks — websites
change their HTML without notice, elements are sometimes missing, and servers
sometimes block automated requests.

This scraper fetches the Hacker News front page once, parses the story list,
and prints a filtered and sorted table.

## Key Concepts

**How HTTP GET works:**

```
Your script                         Hacker News server
    |                                       |
    |-- GET / HTTP/1.1 ------------------>  |
    |   Host: news.ycombinator.com          |
    |   User-Agent: ...                     |
    |                                       |
    |<-- 200 OK ---------------------------  |
    |   Content-Type: text/html             |
    |   <html>...</html>                    |
```

**Making a request with `requests`:**

```python
import requests

response = requests.get(
    "https://news.ycombinator.com",
    headers={"User-Agent": "MyBot/1.0"},
    timeout=10,                    # seconds before giving up
)

response.raise_for_status()        # raises HTTPError for 4xx/5xx
html = response.text               # response body as a string
```

**Checking important headers:**

```python
# Rate limiting — server tells you how long to wait
retry_after = response.headers.get("Retry-After")

# Content type — verify you got HTML, not JSON or a redirect page
content_type = response.headers.get("Content-Type", "")
```

**Parsing HTML with BeautifulSoup:**

```python
from bs4 import BeautifulSoup

soup = BeautifulSoup(html, "html.parser")

# Find by tag and class
title_links = soup.find_all("a", class_="titlelink")

# Navigate the tree
row   = soup.find("tr", class_="athing")
sibling = row.find_next_sibling("tr")      # the row immediately after

# Extract text and attributes
title = link.get_text(strip=True)
url   = link.get("href", "")             # .get() avoids KeyError
```

**Defensive parsing — always check for missing elements:**

```python
score_tag = subtext.find("span", class_="score")
if score_tag:                          # don't assume it's there
    score = int(score_tag.get_text().split()[0])
else:
    score = 0                          # safe default
```

HTML changes. A scraper that crashes on missing elements is brittle.

**Web scraping ethics:**

```python
# 1. Check robots.txt — it tells you what you're allowed to scrape
#    https://news.ycombinator.com/robots.txt  (allows / )

# 2. Set a descriptive User-Agent
headers = {"User-Agent": "MyBot/1.0 (educational project; contact@example.com)"}

# 3. Don't hammer the server — add delays between requests
import time
for url in urls_to_scrape:
    fetch(url)
    time.sleep(1)    # 1 second between requests

# 4. Use the official API if one exists
#    HN API: https://hacker-news.firebaseio.com/v0/
```

**Handling HTTP errors:**

```python
try:
    response = requests.get(url, timeout=10)
    if response.status_code == 429:
        print("Rate limited! Wait before retrying.")
    response.raise_for_status()     # 404, 500, etc.
except requests.exceptions.ConnectionError:
    print("Could not connect — check your network")
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.HTTPError as e:
    print(f"HTTP {e.response.status_code}: {e.response.reason}")
```

## Try It

Install dependencies:

```bash
pip install -r requirements.txt
```

Run with defaults (score >= 50):

```bash
python main.py
```

Adjust the filter:

```bash
python main.py --min-score 100
python main.py --limit 10
python main.py --output results.json
```

Inspect the saved JSON:

```bash
python -m json.tool results.json | head -40
```

## Summary

| Concept | Tool / technique |
|---|---|
| HTTP GET | `requests.get(url, headers=..., timeout=...)` |
| Error handling | `raise_for_status()`, `ConnectionError`, `Timeout` |
| Rate limit check | `response.headers.get("Retry-After")` |
| HTML parsing | `BeautifulSoup(html, "html.parser")` |
| Finding elements | `.find()`, `.find_all()`, `.find_next_sibling()` |
| Defensive parsing | Always check `if element:` before using it |
| Ethics | Check `robots.txt`, set User-Agent, add delays |

Scraping is a last resort — always check for an official API first.
When you do scrape, be a good citizen: slow down, identify yourself, and
don't cache-bust or hammer endpoints.
