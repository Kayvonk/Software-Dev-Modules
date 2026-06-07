# Documentation

## What You'll Learn
- Writing effective docstrings in Google style
- Structuring a project README that actually gets read
- Architecture Decision Records (ADRs) — capturing the "why"
- CHANGELOG format and semantic versioning
- The bus factor and documentation as team infrastructure

---

## Explanation

Code explains *what* the machine does. Documentation explains *why* the humans made the decisions they did. In six months, you will not remember why you chose PostgreSQL over MongoDB, why a particular function is structured oddly, or why a seemingly obvious approach was tried and abandoned. Documentation is the answer.

---

## Key Concepts

### Docstrings (Google Style)

A docstring is a string literal immediately after a function, class, or module definition. Python's `help()` function, IDEs, and documentation generators read it automatically.

**The Google style docstring** is the most readable for humans and is well-supported by documentation tools:

```python
def create_message(channel_id: str, content: str, author_id: str) -> "Message":
    """Create and persist a new message in a channel.

    Args:
        channel_id: The UUID of the channel to post in.
        content: The message text (1–4000 characters).
        author_id: The UUID of the message author.

    Returns:
        The newly created Message object with generated ID and timestamp.

    Raises:
        ChannelNotFoundError: If channel_id does not exist.
        PermissionError: If the author does not have send permission in this channel.
        ValueError: If content is empty or exceeds 4000 characters.

    Example:
        >>> msg = create_message("ch-123", "Hello!", "user-456")
        >>> print(msg.id)
        'msg-789abc'
    """
    ...
```

**Rules:**
1. First line: one sentence, imperative mood ("Create a message", not "Creates a message" or "This function creates a message").
2. Leave a blank line between the summary and the Args section.
3. Each arg: `name: description.` — note the period at the end.
4. Describe the *meaning* of arguments, not their type (the type annotation already has the type).
5. Document *all* exceptions that a caller might need to handle. Do not document internal implementation details.

**When NOT to write a docstring:**

```python
# No docstring needed — the name and type annotations say everything
def is_palindrome(s: str) -> bool:
    clean = s.lower().replace(" ", "")
    return clean == clean[::-1]

# No docstring needed — a one-liner property
@property
def full_name(self) -> str:
    return f"{self.first_name} {self.last_name}"
```

Write docstrings for public API functions, complex algorithms, and anything where the *why* is not obvious.

**Class docstrings:**
```python
class RateLimiter:
    """Limits API requests per user using a token bucket algorithm.

    Each user starts with max_tokens tokens. One token is consumed per
    request. Tokens refill at refill_rate tokens per second, up to max_tokens.

    Attributes:
        max_tokens: Maximum tokens a user can accumulate.
        refill_rate: Tokens added per second.

    Example:
        >>> limiter = RateLimiter(max_tokens=5, refill_rate=1.0)
        >>> limiter.consume("user-123")  # returns True if allowed
        True
    """

    def __init__(self, max_tokens: int, refill_rate: float):
        ...
```

**Module docstrings** go at the very top of the file:
```python
"""Message service for the Discord-like API.

This module provides the core message creation, retrieval, and deletion
operations. All database access goes through the MessageRepository class.

Typical usage:
    from myapp.services.message import MessageService
    svc = MessageService(db_session)
    msg = svc.create(channel_id="ch-1", content="Hello", author_id="u-1")
"""
```

---

### README Structure for a Project

The README is the front page of your project. Most people decide in 30 seconds whether to invest time in a project — your README must answer: what is it, why should I care, and how do I run it?

```markdown
# project-name

[![CI](https://github.com/username/project/actions/workflows/ci.yml/badge.svg)](...)
[![Coverage](https://codecov.io/gh/username/project/badge.svg)](...)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue)](...)

> One-line description: A real-time messaging API built with FastAPI and PostgreSQL.

[Screenshot or GIF of the running application]

## Features

- WebSocket-based real-time messaging
- JWT authentication with refresh tokens
- Cursor-based pagination for message history
- Rate limiting per user and per route

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 16
- Redis 7

### Setup

    git clone https://github.com/username/project.git
    cd project
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env          # edit .env with your DB credentials
    alembic upgrade head          # run database migrations
    uvicorn app.main:app --reload

## Usage

    # Create a user
    curl -X POST http://localhost:8000/users \
      -H "Content-Type: application/json" \
      -d '{"username": "alice", "email": "alice@example.com"}'

    # Send a message
    curl -X POST http://localhost:8000/channels/ch-123/messages \
      -H "Authorization: Bearer <token>" \
      -d '{"content": "Hello!"}'

## API Reference

Full OpenAPI documentation available at `http://localhost:8000/docs`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | /users   | Create a user |
| GET    | /users/{id} | Get a user |
| POST   | /channels/{id}/messages | Send a message |
| GET    | /channels/{id}/messages | List messages |

## Running Tests

    pytest                          # run all tests
    pytest --cov=app tests/         # with coverage report
    pytest -x -v tests/unit/        # stop on first failure, verbose

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Write tests for your changes
4. Run `pre-commit run --all-files` — all checks must pass
5. Submit a pull request

## License

MIT — see [LICENSE](LICENSE).
```

**The most important rule:** keep the README accurate. An inaccurate README is worse than no README — it wastes the reader's time.

---

### Architecture Decision Records (ADRs)

An ADR is a short document capturing a significant architectural decision: what was decided, why, and what the consequences are.

**Why ADRs matter:** in 18 months, when a new team member asks "why are we using Cassandra instead of PostgreSQL for messages?", the answer should not be "no one remembers." The ADR is the answer.

**Standard format:**

```markdown
# ADR 001: Use PostgreSQL for User and Guild Data

**Status:** Accepted
**Date:** 2024-01-15
**Deciders:** Alice, Bob, Carol

## Context

We need to store relational data: users, guilds (servers), channels, and
their relationships (membership, roles, permissions). This data is highly
relational — a guild has many channels, a user is a member of many guilds
with different roles in each.

We evaluated:
- **PostgreSQL** — relational, ACID, excellent for relational data
- **MongoDB** — document store, flexible schema, no native joins
- **MySQL** — similar to PostgreSQL, fewer advanced features

## Decision

We will use **PostgreSQL**.

## Rationale

- Our data is highly relational. Joins between users, guilds, channels,
  and membership tables are natural in SQL.
- ACID transactions ensure that "create guild" operations (which must
  create a guild, a default channel, and add the creator as owner)
  either fully succeed or fully fail.
- PostgreSQL's JSONB column type handles the few cases where we need
  flexible schema (e.g., user preferences).
- The team has strong PostgreSQL experience.

## Consequences

**Positive:**
- Strong consistency guarantees
- Familiar SQL querying
- Excellent tooling (pg_dump, pgAdmin, psycopg2, SQLAlchemy)

**Negative:**
- Horizontal scaling is harder than MongoDB (requires read replicas,
  connection pooling via PgBouncer)
- Schema changes require migrations (Alembic)

## Alternatives Considered

**MongoDB:** Rejected because joins across collections are awkward and
require application-side joins. Our data is too relational for a document
store.
```

**More ADR examples:**
- ADR 002: Use Cassandra for Message Storage (write-heavy, time-series, massive scale)
- ADR 003: Use Redis for Rate Limiting (in-memory, atomic increment, TTL support)
- ADR 004: Use JWT over Session Cookies (stateless, works for mobile and browser)
- ADR 005: Reject GraphQL — REST is sufficient for our use case

**Store ADRs in the repository** under `docs/adr/` or `adr/`. Number them sequentially. Never delete or modify an accepted ADR — if the decision changes, write a new ADR that supersedes it.

---

### CHANGELOG

A changelog is a chronological list of notable changes to a project, maintained by humans for humans (not generated from git log).

**The format (keepachangelog.com):**

```markdown
# Changelog

All notable changes to this project will be documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Cursor-based pagination for message history (#112)

### Fixed
- Rate limiter did not reset after ban expiry (#118)

---

## [2.1.0] — 2024-03-10

### Added
- Thread replies: messages can now be posted as replies to another message
- Message reactions: up to 20 unique reactions per message

### Changed
- Increased maximum message length from 2000 to 4000 characters
- Rate limit window changed from 1s to 5s for message creation

### Deprecated
- `GET /messages?page=` offset pagination is deprecated. Use `?after=` cursor pagination.
  Will be removed in v3.0.

---

## [2.0.0] — 2024-01-15

### BREAKING CHANGES
- Renamed `POST /message` to `POST /messages` (plural)
- `author` field in message response renamed to `author_id`
- Removed `GET /user/{id}/messages` — use `GET /channels/{id}/messages?author_id=` instead

### Added
- WebSocket support for real-time message delivery
- JWT authentication replacing session cookies
```

**Semantic Versioning (semver):** `MAJOR.MINOR.PATCH`
- **MAJOR** — breaking changes (existing API clients will break)
- **MINOR** — new backwards-compatible features (existing clients still work)
- **PATCH** — backwards-compatible bug fixes

Examples:
- Add a new optional field to a response body → MINOR
- Rename a required field → MAJOR
- Fix a calculation bug that returned wrong totals → PATCH

**Pre-release versions:** `1.0.0-alpha.1`, `1.0.0-beta.3`, `1.0.0-rc.1`

---

### The Bus Factor

**Bus factor (also: truck factor, lottery factor):** the number of team members who, if suddenly unavailable (hit by a bus, won the lottery), would cripple the project.

A bus factor of 1 means one person knows how the whole system works. If they leave, development stops.

**Documentation is how you raise the bus factor.**

Concrete practices:
- Every module has a docstring explaining its purpose
- Every non-obvious design decision has an ADR
- The README explains how to set up, run, and test the project from scratch
- Architecture diagrams are kept in the repository and kept up to date
- Onboarding takes less than 1 day for a new team member to be productive

**Signs of low bus factor:**
- "You have to ask Dave about that"
- "Only Sarah knows how the deployment works"
- Critical code with no tests, no docstrings, and no comments
- A process that lives only in someone's head

**Pair programming and code review** also raise the bus factor — knowledge spreads when two people work on the same problem.

---

## Try It

1. Pick any function you wrote in a previous module. Write a Google-style docstring for it, including Args, Returns, Raises, and an Example.
2. Write a README for your Module 18 FastAPI project. Include setup instructions, a usage example, and a link to the `/docs` endpoint.
3. Write an ADR for a technical decision you made in any previous module. Use the template above.
4. Start a CHANGELOG for a project. Add one entry for a change you made this week.
5. Calculate the bus factor for a codebase you work in (or your capstone project). What would happen if you were unavailable for a week?

---

## Summary

| Artifact | Purpose | When to write it |
|----------|---------|------------------|
| **Docstring** | Explain function/class contract | All public API functions |
| **README** | Onboard a new developer | Day 1 of a project |
| **ADR** | Record *why* a decision was made | When a significant architectural decision is made |
| **CHANGELOG** | Track notable changes for users | With every release |
| **Architecture diagram** | Show how components connect | When the system has 3+ components |

Documentation is not a tax you pay at the end of a project — it is an investment that reduces the cost of every future change. The best time to write documentation is right now, while the context is fresh.
