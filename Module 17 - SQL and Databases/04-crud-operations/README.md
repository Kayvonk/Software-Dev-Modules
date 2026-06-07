# CRUD Operations in PostgreSQL

## What You'll Learn
- INSERT: adding single rows, multiple rows, and upserts
- SELECT: reading data with column selection
- UPDATE: modifying rows safely with WHERE
- DELETE: removing rows and cascade effects
- The RETURNING clause
- NULL handling with IS NULL, COALESCE, and NULLIF

## Explanation

CRUD stands for **Create, Read, Update, Delete** — the four fundamental operations on any data store. In SQL, these map directly to INSERT, SELECT, UPDATE, and DELETE. Mastering these is the foundation of all database work.

The golden rule: **always use WHERE on UPDATE and DELETE**. Without a WHERE clause, every row in the table is affected.

## Key Concepts

### INSERT — Create

```sql
-- Single row
INSERT INTO users (username, email, password_hash)
VALUES ('alice', 'alice@example.com', '$2b$12$hash')
RETURNING id, username, created_at;

-- Multiple rows — one round-trip
INSERT INTO users (username, email, password_hash) VALUES
    ('bob',   'bob@example.com',   '$2b$12$hash2'),
    ('carol', 'carol@example.com', '$2b$12$hash3');

-- Upsert: insert or do nothing on conflict
INSERT INTO users (username, email, password_hash)
VALUES ('alice', 'alice@example.com', 'hash')
ON CONFLICT (email) DO NOTHING;

-- Upsert: insert or update on conflict
INSERT INTO users (username, email, password_hash)
VALUES ('alice', 'new@example.com', 'hash')
ON CONFLICT (username) DO UPDATE
    SET email = EXCLUDED.email;  -- EXCLUDED = the row that was attempted
```

### RETURNING clause

PostgreSQL's `RETURNING` clause returns data from affected rows — no need for a second SELECT:

```sql
-- Get the generated UUID and timestamp immediately
INSERT INTO messages (channel_id, author_id, content)
VALUES ($1, $2, $3)
RETURNING id, created_at;

-- Confirm which row was updated
UPDATE users SET is_online = TRUE WHERE username = 'alice'
RETURNING id, is_online;

-- Get what was deleted
DELETE FROM messages WHERE id = $1
RETURNING id, content;
```

This is critical in application code — after an INSERT you need the generated `id` to proceed.

### SELECT — Read

```sql
-- All columns (avoid in production — fragile to schema changes)
SELECT * FROM users;

-- Specific columns
SELECT id, username, email FROM users;

-- With alias
SELECT username, NOW() - created_at AS account_age FROM users;

-- Filtering
SELECT * FROM users WHERE is_online = TRUE;
SELECT * FROM users WHERE username = 'alice' AND is_online = TRUE;
SELECT * FROM users WHERE username IN ('alice', 'bob');
SELECT * FROM users WHERE created_at > NOW() - INTERVAL '7 days';
```

### UPDATE — Modify

```sql
-- Always use WHERE — without it, every row is updated
UPDATE users
SET is_online = TRUE
WHERE username = 'alice'
RETURNING id, username, is_online;

-- Multiple columns
UPDATE users
SET is_online = TRUE, avatar_url = 'https://cdn.example.com/avatar.png'
WHERE id = $1;

-- Using a subquery in WHERE
UPDATE users SET is_online = FALSE
WHERE id NOT IN (SELECT user_id FROM active_sessions);
```

### DELETE — Remove

```sql
-- Delete specific row
DELETE FROM messages WHERE id = $1 RETURNING id;

-- Delete with condition
DELETE FROM messages WHERE created_at < NOW() - INTERVAL '1 year';

-- Cascade effects
-- When a user is deleted, ON DELETE CASCADE removes:
--   → their servers
--     → those servers' channels
--       → those channels' messages
-- One DELETE triggers a chain across four tables
DELETE FROM users WHERE id = $1;
```

### NULL semantics

NULL means "no value" — it is not zero, not empty string, not false.

```sql
-- WRONG: = NULL always returns NULL (not TRUE or FALSE)
WHERE avatar_url = NULL    -- never matches anything!

-- CORRECT
WHERE avatar_url IS NULL
WHERE avatar_url IS NOT NULL

-- COALESCE: first non-NULL value
SELECT COALESCE(avatar_url, 'https://cdn.example.com/default.png') AS avatar
FROM users;

-- COALESCE with multiple fallbacks
SELECT COALESCE(display_name, username, 'Unknown') AS name FROM users;

-- NULLIF: return NULL if values are equal (turn empty string into NULL)
SELECT NULLIF(bio, '') AS bio FROM users;
```

### Intervals and date arithmetic

```sql
-- Relative time conditions
WHERE created_at > NOW() - INTERVAL '24 hours'
WHERE created_at > NOW() - INTERVAL '7 days'
WHERE created_at BETWEEN NOW() - INTERVAL '30 days' AND NOW()

-- Date truncation
WHERE DATE_TRUNC('day', created_at) = CURRENT_DATE

-- Age calculation
SELECT username, AGE(created_at) AS account_age FROM users;
```

## Common Mistakes

**1. UPDATE or DELETE without WHERE**
```sql
UPDATE users SET is_online = FALSE;  -- updates ALL users!
DELETE FROM messages;                -- deletes ALL messages!
```
Always double-check your WHERE clause. In development, wrap in a transaction and check `RETURNING` before committing.

**2. Not using RETURNING**
```sql
-- Don't do this (two round-trips):
INSERT INTO messages (channel_id, author_id, content) VALUES ($1, $2, $3);
SELECT id FROM messages WHERE author_id = $2 ORDER BY created_at DESC LIMIT 1;

-- Do this instead:
INSERT INTO messages (channel_id, author_id, content) VALUES ($1, $2, $3)
RETURNING id;
```

**3. Comparing to NULL with =**
```sql
WHERE edited_at = NULL   -- wrong: never matches
WHERE edited_at IS NULL  -- correct
```

**4. INSERT without specifying columns**
```sql
-- Fragile: breaks if columns are added or reordered
INSERT INTO users VALUES (DEFAULT, 'alice', 'alice@example.com', 'hash', NULL, FALSE, DEFAULT);

-- Correct: explicit column list
INSERT INTO users (username, email, password_hash) VALUES ('alice', 'alice@example.com', 'hash');
```

## Try It

1. Insert 3 users, 1 server, 2 channels, and 5 messages into your chatapp database. Use subqueries to look up IDs.
2. Write an UPDATE that sets `is_online = TRUE` for all users who have posted a message in the last 10 minutes.
3. Write a DELETE that removes all messages with content shorter than 3 characters.
4. Use `ON CONFLICT (email) DO UPDATE` to write an upsert for users — if the email already exists, update the username and password_hash.

## Summary

CRUD = INSERT, SELECT, UPDATE, DELETE. Always use WHERE on UPDATE and DELETE. The RETURNING clause saves a round-trip by returning data from affected rows. NULL is not a value — use IS NULL / IS NOT NULL, never `= NULL`. COALESCE provides fallback values for NULL. ON CONFLICT handles upserts. One well-placed CASCADE on a foreign key can delete data across multiple related tables atomically.
