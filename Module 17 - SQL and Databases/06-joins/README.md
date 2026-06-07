# Joins in SQL

## What You'll Learn
- INNER JOIN: only matching rows from both tables
- LEFT JOIN: all rows from the left table, NULL for non-matching right rows
- Joining multiple tables in one query
- Self-joins: a table joined to itself
- Table aliases (m, u, c, s) for readability
- Filtering joined results with WHERE

## Explanation

Joins are the most powerful concept in relational databases. They are how you combine data from multiple tables into a single result set — linking messages to their authors, channels to their servers, users to their memberships.

The key insight: **a JOIN matches rows from two tables based on a condition** (almost always equality on related key columns). Without a join, your queries are limited to one table at a time.

## Key Concepts

### INNER JOIN — rows that match in both tables

```
Table A               Table B
users                 messages
───────               ─────────
alice   ──────────►  "Hello!"   (author_id = alice.id)
bob     ──────────►  "World!"   (author_id = bob.id)
carol               (no messages)

INNER JOIN result:
alice | "Hello!"
bob   | "World!"
carol is excluded — no matching message
```

```sql
SELECT u.username, m.content
FROM messages m
INNER JOIN users u ON m.author_id = u.id;
```

### LEFT JOIN — all rows from the left, matched from the right

```
LEFT JOIN result (all users, even those with no messages):
alice | "Hello!"
bob   | "World!"
carol | NULL        ← carol is included; message columns are NULL
```

```sql
SELECT u.username, m.content
FROM users u
LEFT JOIN messages m ON m.author_id = u.id;
```

Find rows with NO match (the "anti-join" pattern):
```sql
-- Users who have never posted a message
SELECT u.username
FROM users u
LEFT JOIN messages m ON m.author_id = u.id
WHERE m.id IS NULL;   -- NULL on the right side = no matching message row
```

### RIGHT JOIN and FULL OUTER JOIN

```sql
-- RIGHT JOIN: all rows from right table (rarely needed — just swap table order and use LEFT JOIN)
SELECT u.username, m.content
FROM messages m
RIGHT JOIN users u ON m.author_id = u.id;
-- Same as the LEFT JOIN example above

-- FULL OUTER JOIN: all rows from both sides, NULL where no match
-- Rarely needed; useful for comparing two similar datasets
SELECT a.username, b.username
FROM users a
FULL OUTER JOIN users b ON a.id = b.id AND a.id != b.id;
```

### Multiple JOINs in one query

```sql
-- Chain as many JOINs as needed
SELECT
    m.content,
    u.username  AS author,
    c.name      AS channel,
    s.name      AS server
FROM messages m
INNER JOIN users    u ON m.author_id  = u.id
INNER JOIN channels c ON m.channel_id = c.id
INNER JOIN servers  s ON c.server_id  = s.id
ORDER BY m.created_at DESC;
```

Think of it as building up from a starting table: start with messages, bring in users, then channels, then servers.

### Self-join — a table joined to itself

Useful for hierarchical relationships or finding co-memberships:

```sql
-- Find users who belong to the same server
SELECT u1.username AS user1, u2.username AS user2, s.name AS shared_server
FROM server_members sm1
INNER JOIN server_members sm2
    ON sm1.server_id = sm2.server_id
    AND sm1.user_id < sm2.user_id   -- prevent (alice, bob) and (bob, alice)
INNER JOIN users u1 ON sm1.user_id = u1.id
INNER JOIN users u2 ON sm2.user_id = u2.id
INNER JOIN servers s ON sm1.server_id = s.id;
```

### JOIN performance

- JOIN conditions use indexes — make sure foreign key columns are indexed
- Prefer INNER JOIN when you know both sides have data (planner can reorder tables)
- Use LEFT JOIN only when you genuinely need unmatched rows
- Joining many tables on big datasets requires attention to indexes — EXPLAIN ANALYZE shows what the planner does

```sql
-- Check if your JOIN is using indexes:
EXPLAIN ANALYZE
SELECT m.content, u.username
FROM messages m
INNER JOIN users u ON m.author_id = u.id
WHERE u.username = 'alice';
-- Look for "Index Scan" — good. "Seq Scan" on a large table = missing index.
```

### JOIN vs subquery — when to use each

```sql
-- Subquery: find users who have posted in the last hour
SELECT username FROM users
WHERE id IN (
    SELECT DISTINCT author_id FROM messages
    WHERE created_at > NOW() - INTERVAL '1 hour'
);

-- JOIN equivalent (often same performance, sometimes faster)
SELECT DISTINCT u.username
FROM users u
INNER JOIN messages m ON m.author_id = u.id
WHERE m.created_at > NOW() - INTERVAL '1 hour';
```

The query planner often produces the same execution plan for both. Prefer whichever is more readable.

## Common Mistakes

**1. Forgetting the ON clause**
```sql
FROM messages m INNER JOIN users u   -- MISSING: ON m.author_id = u.id
-- This produces a Cartesian product: every message × every user
-- 1000 messages × 500 users = 500,000 rows!
```

**2. Ambiguous column name**
```sql
SELECT id, content FROM messages m INNER JOIN users u ON m.author_id = u.id
-- ERROR: column "id" is ambiguous — both tables have an id column
-- Fix: qualify with table alias
SELECT m.id, m.content, u.id AS user_id ...
```

**3. Using INNER JOIN when LEFT JOIN is needed**
If some rows legitimately have no match (e.g., channels with no messages), INNER JOIN silently excludes them. Use LEFT JOIN when unmatched rows matter.

**4. Slow JOINs due to missing indexes**
```sql
-- messages.author_id joins to users.id
-- users.id: indexed (primary key) ✓
-- messages.author_id: MUST have CREATE INDEX idx_messages_author_id ON messages(author_id)
```

**5. Multiplied rows from one-to-many joins**
```sql
-- If one user has 100 messages, SELECT u.username ... JOIN messages will return 100 rows
-- for that user. Use GROUP BY + COUNT, or a subquery, if you want one row per user.
```

## Try It

1. Write a query returning all messages with the author's username and the channel name. Order by created_at DESC, limit to 10.
2. Find all users who are NOT a member of any server (using LEFT JOIN + WHERE IS NULL).
3. List all servers with the count of channels they contain (even servers with 0 channels).
4. Write a query showing each channel, its server name, and the username of the server owner.

## Summary

JOINs link tables by matching rows on a condition — almost always a foreign key equals a primary key. INNER JOIN returns only matched rows. LEFT JOIN returns all rows from the left table, NULL on the right when no match exists. Multiple JOINs chain from a starting table. Self-joins let a table reference itself (co-memberships, hierarchies). Always alias tables (m, u, c, s) when joining multiple tables. Always index foreign key columns or JOINs will be slow. Joins are the most powerful SQL concept — they turn a normalised schema into rich, multi-dimensional query results.
