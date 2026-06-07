# Aggregations and Window Functions

## What You'll Learn
- Aggregate functions: COUNT, SUM, AVG, MAX, MIN
- GROUP BY: summarising data by category
- HAVING: filtering on aggregated values
- The difference between WHERE and HAVING
- Window functions: ROW_NUMBER, RANK, LAG, running totals
- PARTITION BY and ORDER BY inside OVER()

## Explanation

Aggregate functions collapse many rows into one summary value. GROUP BY controls which groups are collapsed together. HAVING filters those groups. Window functions do aggregation without collapsing — every input row still produces an output row.

The mental model for GROUP BY: **"for each X, what is the Y?"**
- "For each channel, how many messages?"
- "For each user, what is their most recent post?"
- "For each day, how many new users?"

## Key Concepts

### Aggregate functions

```sql
-- COUNT(*) — count all rows including NULLs
SELECT COUNT(*) FROM messages;                      -- all messages

-- COUNT(column) — count non-NULL values only
SELECT COUNT(author_id) FROM messages;              -- excludes orphaned messages
SELECT COUNT(DISTINCT author_id) FROM messages;     -- unique authors

-- SUM, AVG, MIN, MAX
SELECT
    SUM(char_length(content))  AS total_chars,
    AVG(char_length(content))  AS avg_length,
    MIN(char_length(content))  AS shortest,
    MAX(char_length(content))  AS longest
FROM messages;
```

### GROUP BY

```sql
-- For each channel, how many messages?
SELECT channel_id, COUNT(*) AS message_count
FROM messages
GROUP BY channel_id;

-- For each user, count their messages
SELECT author_id, COUNT(*) AS sent
FROM messages
GROUP BY author_id
ORDER BY sent DESC;

-- GROUP BY with JOIN — replace UUIDs with readable names
SELECT
    c.name      AS channel,
    COUNT(m.id) AS message_count
FROM channels c
LEFT JOIN messages m ON m.channel_id = c.id
GROUP BY c.id, c.name        -- must GROUP BY all non-aggregated columns in SELECT
ORDER BY message_count DESC;
```

**Rule:** Every column in SELECT must be either:
1. Inside an aggregate function (COUNT, SUM, etc.), OR
2. Listed in the GROUP BY clause

### WHERE vs HAVING

```sql
-- WHERE filters ROWS before grouping
-- HAVING filters GROUPS after aggregation

SELECT channel_id, COUNT(*) AS cnt
FROM messages
WHERE created_at > NOW() - INTERVAL '7 days'  -- filter individual messages first
GROUP BY channel_id
HAVING COUNT(*) > 5;                           -- then filter groups with few messages
```

```
Data flow:
Rows → WHERE filter → GROUP BY aggregation → HAVING filter → ORDER BY → LIMIT → Result
```

### Window functions

Window functions perform calculations across a set of rows related to the current row — without collapsing them into groups.

```sql
FUNCTION() OVER (
    PARTITION BY column    -- divide rows into groups (like GROUP BY but keeps all rows)
    ORDER BY column        -- order within each partition
    ROWS BETWEEN ...       -- optional: define the window frame
)
```

**ROW_NUMBER() — sequential number within partition**

```sql
SELECT
    channel_id,
    content,
    created_at,
    ROW_NUMBER() OVER (PARTITION BY channel_id ORDER BY created_at ASC) AS msg_num
FROM messages;
-- Message #1, #2, #3... within each channel
```

**RANK() and DENSE_RANK() — ranking with tie handling**

```sql
-- RANK:       1, 1, 3  (gap after tie)
-- DENSE_RANK: 1, 1, 2  (no gap)
SELECT username, message_count,
    RANK()       OVER (ORDER BY message_count DESC),
    DENSE_RANK() OVER (ORDER BY message_count DESC)
FROM user_message_counts;
```

**LAG() and LEAD() — access adjacent rows**

```sql
-- LAG: previous row's value in the partition
-- LEAD: next row's value
SELECT
    created_at,
    content,
    LAG(created_at) OVER (PARTITION BY channel_id ORDER BY created_at) AS prev_at,
    created_at - LAG(created_at) OVER (PARTITION BY channel_id ORDER BY created_at) AS gap
FROM messages;
```

**Running total with SUM() OVER**

```sql
SELECT
    created_at::date AS day,
    COUNT(*)         AS new_messages,
    SUM(COUNT(*)) OVER (ORDER BY created_at::date) AS running_total
FROM messages
GROUP BY created_at::date
ORDER BY day;
```

**NTILE() — divide into N buckets**

```sql
-- Divide users into 4 quartiles by message count
SELECT username, message_count,
    NTILE(4) OVER (ORDER BY message_count) AS quartile
FROM user_message_counts;
```

### Common aggregation patterns

```sql
-- Most active channel
SELECT channel_id, COUNT(*) AS cnt
FROM messages
GROUP BY channel_id
ORDER BY cnt DESC
LIMIT 1;

-- Average messages per user
SELECT AVG(msg_count) FROM (
    SELECT author_id, COUNT(*) AS msg_count
    FROM messages
    GROUP BY author_id
) subq;

-- First message in each channel (using window function)
SELECT * FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY channel_id ORDER BY created_at) AS rn
    FROM messages
) sub
WHERE rn = 1;

-- Count per day
SELECT created_at::date AS day, COUNT(*) AS messages
FROM messages
GROUP BY created_at::date
ORDER BY day;
```

## Common Mistakes

**1. Selecting non-grouped columns**
```sql
SELECT channel_id, content, COUNT(*)  -- ERROR: content not in GROUP BY
FROM messages GROUP BY channel_id;

-- Fix: group by content too, or use an aggregate/window function
SELECT channel_id, COUNT(*) FROM messages GROUP BY channel_id;
```

**2. Using WHERE instead of HAVING for aggregated conditions**
```sql
WHERE COUNT(*) > 5    -- ERROR: aggregates not allowed in WHERE
HAVING COUNT(*) > 5   -- correct
```

**3. COUNT(*) vs COUNT(column) confusion**
```sql
COUNT(*)          -- counts rows (including NULLs)
COUNT(author_id)  -- counts non-NULL author_ids (excludes orphaned messages)
```

**4. Forgetting PARTITION BY — window runs over the whole table**
```sql
-- Without PARTITION BY: ROW_NUMBER counts across ALL messages
ROW_NUMBER() OVER (ORDER BY created_at)

-- With PARTITION BY: ROW_NUMBER restarts per channel
ROW_NUMBER() OVER (PARTITION BY channel_id ORDER BY created_at)
```

## Try It

1. Write a query showing the number of channels per server. Include servers with 0 channels (use LEFT JOIN).
2. Find the user who sent the most messages. Use GROUP BY + ORDER BY + LIMIT 1.
3. Write a HAVING query to find all channels where the average message length exceeds 40 characters.
4. Use `ROW_NUMBER() OVER (PARTITION BY channel_id ORDER BY created_at DESC)` to number messages within each channel, newest first. Then wrap it in a subquery to get only the latest 3 messages per channel.

## Summary

Aggregate functions (COUNT, SUM, AVG, MIN, MAX) summarise many rows into one number. GROUP BY groups rows before aggregating — "for each X, what is the Y?" Every non-aggregated column in SELECT must appear in GROUP BY. WHERE filters rows before grouping; HAVING filters groups after aggregation. Window functions (`OVER`) compute aggregates without collapsing rows — essential for numbering, ranking, running totals, and comparing to adjacent rows. ROW_NUMBER, LAG, LEAD, RANK are the most commonly used window functions.
