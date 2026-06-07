-- queries.sql: Filtering, sorting, and limiting results
-- Run after the schema and some seed data are in place

-- ══════════════════════════════════════════════════════════════════════════════
-- COMPARISON OPERATORS
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: Exact equality and inequality
-- Output: users where username is exactly 'alice'
SELECT id, username, email FROM users
WHERE username = 'alice';

-- Explanation: Not equal — find all users who are NOT alice
-- Output: all users except alice
SELECT username FROM users
WHERE username != 'alice';

-- Explanation: Greater than / less than on timestamps
-- Output: messages posted in the last 24 hours
SELECT id, content, created_at FROM messages
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;

-- Explanation: BETWEEN is inclusive on both ends (>= low AND <= high)
-- Output: messages posted between two specific timestamps
SELECT id, content, created_at FROM messages
WHERE created_at BETWEEN '2025-01-01' AND '2025-12-31'
ORDER BY created_at;

-- ══════════════════════════════════════════════════════════════════════════════
-- IN / NOT IN
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: IN matches any value in the list — cleaner than multiple OR conditions
-- Output: users named alice, bob, or carol
SELECT username, email FROM users
WHERE username IN ('alice', 'bob', 'carol');

-- Explanation: NOT IN excludes the listed values
-- Output: all channels except 'general' and 'announcements'
SELECT id, name, type FROM channels
WHERE name NOT IN ('general', 'announcements')
ORDER BY name;

-- Explanation: IN with a subquery — find users who have posted at least one message
-- Output: users who are authors of at least one message
SELECT id, username FROM users
WHERE id IN (
    SELECT DISTINCT author_id FROM messages WHERE author_id IS NOT NULL
);

-- ══════════════════════════════════════════════════════════════════════════════
-- LIKE / ILIKE — pattern matching
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: LIKE is case-sensitive pattern matching
-- % matches any sequence of characters; _ matches exactly one character
-- Output: usernames starting with 'a'
SELECT username FROM users
WHERE username LIKE 'a%';

-- Explanation: ILIKE is case-INsensitive LIKE (PostgreSQL-specific)
-- Output: usernames containing 'ali' in any case: ali, ALI, Alice, etc.
SELECT username FROM users
WHERE username ILIKE '%ali%';

-- Explanation: search message content for a keyword (case-insensitive)
-- Output: messages containing 'rust' anywhere in the content
SELECT author_id, content, created_at FROM messages
WHERE content ILIKE '%rust%'
ORDER BY created_at DESC;

-- Explanation: _ matches exactly one character
-- Output: usernames that are exactly 5 characters long
SELECT username FROM users
WHERE username LIKE '_____';

-- ══════════════════════════════════════════════════════════════════════════════
-- IS NULL / IS NOT NULL
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: find rows where a nullable column has no value
-- Output: users who have not set an avatar
SELECT id, username FROM users
WHERE avatar_url IS NULL;

-- Explanation: find messages that have been edited (edited_at is no longer NULL)
-- Output: all edited messages
SELECT id, content, created_at, edited_at FROM messages
WHERE edited_at IS NOT NULL
ORDER BY edited_at DESC;

-- Explanation: COALESCE in WHERE — treat NULL as a specific value for comparison
-- (less common in WHERE; more common in SELECT for display)
-- Output: effectively same as IS NULL check
SELECT username, COALESCE(avatar_url, '(no avatar)') AS avatar
FROM users
ORDER BY username;

-- ══════════════════════════════════════════════════════════════════════════════
-- AND / OR / NOT
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: AND requires both conditions to be true
-- Output: users who are online AND have an avatar
SELECT username FROM users
WHERE is_online = TRUE
  AND avatar_url IS NOT NULL;

-- Explanation: OR requires at least one condition to be true
-- Output: users who are online OR created within the last 7 days
SELECT username, is_online, created_at FROM users
WHERE is_online = TRUE
   OR created_at > NOW() - INTERVAL '7 days';

-- Explanation: NOT inverts a condition
-- Output: users who are NOT online
SELECT username FROM users
WHERE NOT is_online;

-- Explanation: Combining AND / OR — use parentheses to control precedence
-- AND binds tighter than OR; parentheses make intent explicit
-- Output: messages in the 'general' channel OR messages by alice, but only recent ones
SELECT m.content, m.created_at
FROM messages m
JOIN channels c ON m.channel_id = c.id
WHERE (c.name = 'general' OR m.author_id = (SELECT id FROM users WHERE username = 'alice'))
  AND m.created_at > NOW() - INTERVAL '7 days'
ORDER BY m.created_at DESC;

-- ══════════════════════════════════════════════════════════════════════════════
-- ORDER BY
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: ORDER BY sorts results. Default is ASC (ascending).
-- Output: users sorted A to Z by username
SELECT username, created_at FROM users
ORDER BY username ASC;

-- Explanation: DESC sorts Z to A (or newest to oldest for timestamps)
-- Output: most recently posted messages first
SELECT content, created_at FROM messages
ORDER BY created_at DESC;

-- Explanation: ORDER BY multiple columns — first by channel_id, then by time within each channel
-- Output: messages grouped by channel, newest first within each group
SELECT channel_id, content, created_at FROM messages
ORDER BY channel_id ASC, created_at DESC;

-- Explanation: ORDER BY with NULLS LAST — NULLs sort before other values by default in DESC
-- Output: messages sorted newest first; never-edited messages appear after edited ones
SELECT content, edited_at FROM messages
ORDER BY edited_at DESC NULLS LAST;

-- ══════════════════════════════════════════════════════════════════════════════
-- LIMIT / OFFSET — pagination
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: LIMIT caps the number of rows returned
-- Output: the 10 most recent messages
SELECT id, content, created_at FROM messages
ORDER BY created_at DESC
LIMIT 10;

-- Explanation: OFFSET skips rows — used for pagination
-- Page 1: LIMIT 20 OFFSET 0
-- Page 2: LIMIT 20 OFFSET 20
-- Page 3: LIMIT 20 OFFSET 40
-- Output: messages 21-40 (page 2 with 20 per page)
SELECT id, content, created_at FROM messages
ORDER BY created_at DESC
LIMIT 20
OFFSET 20;

-- Explanation: FETCH FIRST is the SQL standard equivalent of LIMIT
-- Output: the 5 newest users (same as LIMIT 5)
SELECT username, created_at FROM users
ORDER BY created_at DESC
FETCH FIRST 5 ROWS ONLY;

-- ══════════════════════════════════════════════════════════════════════════════
-- DISTINCT — remove duplicates
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: DISTINCT removes duplicate rows from the result set
-- Output: unique channel types (text, voice, announcement) — no duplicates
SELECT DISTINCT type FROM channels
ORDER BY type;

-- Explanation: DISTINCT ON (PostgreSQL-specific) — keep only the first row per group
-- Output: the most recent message from each author
SELECT DISTINCT ON (author_id)
    author_id,
    content,
    created_at
FROM messages
WHERE author_id IS NOT NULL
ORDER BY author_id, created_at DESC;
-- DISTINCT ON requires that the ORDER BY starts with the DISTINCT ON column
