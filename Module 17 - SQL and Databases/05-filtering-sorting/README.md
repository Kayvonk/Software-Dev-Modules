# Filtering and Sorting in SQL

## What You'll Learn
- WHERE clause with comparison operators: =, !=, <, >, BETWEEN, IN, NOT IN
- Pattern matching with LIKE and ILIKE
- NULL checking with IS NULL / IS NOT NULL
- Combining conditions with AND, OR, NOT
- Sorting results with ORDER BY ASC/DESC
- Pagination with LIMIT and OFFSET
- Removing duplicates with DISTINCT

## Explanation

A database becomes useful when you can ask it specific questions — not "give me everything" but "give me the last 50 messages in the #general channel ordered by time." Filtering and sorting are what transform a raw table into an answer.

The mental model for SQL is **set operations**: you describe the set of rows you want (WHERE), how to order them (ORDER BY), and how many to return (LIMIT). The database engine figures out the most efficient way to retrieve that set.

## Key Concepts

### WHERE — filtering rows

```sql
-- Equality
WHERE username = 'alice'
WHERE is_online = TRUE
WHERE edited_at IS NULL

-- Inequality
WHERE username != 'alice'
WHERE message_count > 0

-- Range
WHERE created_at > NOW() - INTERVAL '24 hours'
WHERE char_length(content) BETWEEN 1 AND 4000  -- inclusive

-- List membership
WHERE username IN ('alice', 'bob', 'carol')
WHERE type NOT IN ('voice')

-- Pattern matching
WHERE username LIKE 'a%'        -- starts with 'a' (case-sensitive)
WHERE content ILIKE '%hello%'   -- contains 'hello' (case-insensitive)
```

Pattern wildcards:
- `%` — any sequence of zero or more characters
- `_` — exactly one character

```sql
'alice%'   -- starts with alice
'%alice'   -- ends with alice
'%alice%'  -- contains alice anywhere
'a____'    -- starts with 'a', then exactly 4 more characters
```

### IS NULL vs = NULL

```sql
-- WRONG — NULL comparisons with = always return NULL (unknown), never TRUE
WHERE avatar_url = NULL     -- never matches any row

-- CORRECT
WHERE avatar_url IS NULL    -- matches rows where avatar_url has no value
WHERE avatar_url IS NOT NULL

-- COALESCE provides a default for NULL values in SELECT
SELECT COALESCE(avatar_url, '/default.png') AS avatar FROM users;
```

### Boolean logic

```sql
-- AND: both must be true
WHERE is_online = TRUE AND avatar_url IS NOT NULL

-- OR: at least one must be true
WHERE username = 'alice' OR username = 'bob'

-- NOT: negation
WHERE NOT is_online
WHERE NOT (username = 'alice' OR username = 'bob')

-- Precedence: AND binds before OR — use parentheses
WHERE (status = 'active' OR status = 'pending') AND created_at > '2025-01-01'
-- Without parens: status = 'active' OR (status = 'pending' AND ...) — different meaning!
```

### ORDER BY

```sql
-- Ascending (default — A→Z, oldest→newest)
ORDER BY username ASC

-- Descending (Z→A, newest→oldest)
ORDER BY created_at DESC

-- Multiple columns — first sort by channel, then by time within each channel
ORDER BY channel_id ASC, created_at DESC

-- NULL handling in ORDER BY
ORDER BY edited_at DESC NULLS LAST   -- edited messages first, unedited at end
ORDER BY edited_at ASC NULLS FIRST   -- NULLs at the top
```

### LIMIT and OFFSET — pagination

```sql
-- Most recent 10 messages
SELECT * FROM messages ORDER BY created_at DESC LIMIT 10;

-- Page-based pagination (20 per page)
-- Page 1:  OFFSET 0
-- Page 2:  OFFSET 20
-- Page N:  OFFSET (N-1) * 20
SELECT * FROM messages
ORDER BY created_at DESC
LIMIT 20 OFFSET 40;  -- page 3

-- OFFSET pagination has a problem: it gets slower on large offsets.
-- Cursor-based pagination is better for large datasets:
-- "give me messages where created_at < last_seen_timestamp"
SELECT * FROM messages
WHERE created_at < '2025-05-21T10:00:00Z'   -- cursor = last seen timestamp
ORDER BY created_at DESC
LIMIT 20;
```

### DISTINCT

```sql
-- Remove duplicate rows
SELECT DISTINCT type FROM channels;

-- DISTINCT ON (PostgreSQL only) — first row per group
SELECT DISTINCT ON (author_id)
    author_id, content, created_at
FROM messages
ORDER BY author_id, created_at DESC;
-- Returns the most recent message from each author
```

### SQL as set operations — the mental model

SQL does not think in loops — it thinks in sets.

```sql
-- "Give me the set of users where..."
-- The database engine decides HOW to find this set (index scan, seq scan, hash join)
-- You describe WHAT, not HOW
SELECT username FROM users WHERE is_online = TRUE;
```

This is why SQL is declarative: you say what you want, not how to compute it. The query planner optimises execution automatically.

## Common Mistakes

**1. OFFSET-based pagination at scale**
`OFFSET 10000 LIMIT 20` still scans 10,020 rows and discards 10,000. Use cursor pagination for large datasets.

**2. LIKE with a leading wildcard defeats the index**
```sql
WHERE username LIKE '%alice'   -- cannot use index; scans full table
WHERE username LIKE 'alice%'   -- can use index; only scans matching prefix
```

**3. Case sensitivity surprises**
```sql
WHERE username = 'Alice'   -- does NOT match 'alice' (= is case-sensitive)
WHERE username ILIKE 'alice'  -- matches 'alice', 'Alice', 'ALICE'
-- For consistent behaviour: store usernames in lowercase at write time
```

**4. Forgetting ORDER BY with LIMIT**
Without ORDER BY, the database returns rows in an arbitrary order. You might get different rows on each query.

**5. OR can prevent index use**
```sql
WHERE username = 'alice' OR email = 'alice@example.com'
-- May not use indexes on either column efficiently
-- Consider: UNION (two indexed queries combined)
```

## Try It

1. Write a query to find all messages containing the word "help" (case-insensitive) posted in the last week, ordered newest first.
2. Implement pagination: write the query for page 1, page 2, and page 3 of the messages table (20 per page, ordered by `created_at DESC`).
3. Find all users who have NOT posted any message (use `NOT IN` with a subquery on `messages.author_id`).
4. Use `DISTINCT ON` to find the most recent message for each channel.

## Summary

WHERE filters rows by describing the set you want. Comparison operators (=, !=, <, >, BETWEEN, IN, LIKE/ILIKE) and boolean logic (AND, OR, NOT) combine to express any condition. NULL requires `IS NULL` / `IS NOT NULL` — never `= NULL`. ORDER BY controls the sort order; always use it with LIMIT. LIMIT and OFFSET enable pagination — but cursor pagination scales better. DISTINCT removes duplicate rows. SQL is declarative: you say what you want, the query planner decides how to get it.
