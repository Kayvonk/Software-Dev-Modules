-- queries.sql: Aggregations, GROUP BY, HAVING, and Window Functions
-- Assumes seed data from lesson 06 is loaded

-- ══════════════════════════════════════════════════════════════════════════════
-- BASIC AGGREGATE FUNCTIONS
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: COUNT(*) counts all rows. COUNT(column) ignores NULLs.
-- Output: total number of messages in the database
SELECT COUNT(*) AS total_messages FROM messages;
-- Output: total_messages = 10

-- Explanation: COUNT with DISTINCT — unique values only
-- Output: number of users who have posted at least one message
SELECT COUNT(DISTINCT author_id) AS active_users FROM messages;
-- Output: active_users = 3

-- Explanation: SUM, AVG, MIN, MAX on numeric columns
-- Output: statistics about message content lengths
SELECT
    COUNT(*)                        AS message_count,
    AVG(char_length(content))::INT  AS avg_length,
    MIN(char_length(content))       AS min_length,
    MAX(char_length(content))       AS max_length,
    SUM(char_length(content))       AS total_chars
FROM messages;
-- Output:
-- message_count | avg_length | min_length | max_length | total_chars
-- 10            | 48         | 29         | 55         | 483

-- ══════════════════════════════════════════════════════════════════════════════
-- GROUP BY — "for each X, compute Y"
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: COUNT messages per channel.
-- GROUP BY collapses all rows with the same channel_id into one summary row.
-- Output: one row per channel, showing message count
SELECT
    channel_id,
    COUNT(*) AS message_count
FROM messages
GROUP BY channel_id
ORDER BY message_count DESC;
-- Output:
-- channel_id | message_count
-- cccc...001 | 4
-- cccc...003 | 3
-- cccc...004 | 2
-- cccc...002 | 1

-- Explanation: JOIN to get channel name instead of UUID
-- Output: channel name + message count
SELECT
    c.name          AS channel,
    s.name          AS server,
    COUNT(m.id)     AS message_count
FROM channels c
INNER JOIN servers  s ON c.server_id  = s.id
LEFT JOIN  messages m ON m.channel_id = c.id   -- LEFT JOIN includes channels with 0 messages
GROUP BY c.id, c.name, s.name
ORDER BY message_count DESC;
-- Output:
-- channel       | server          | message_count
-- general       | Rust Developers | 4
-- general       | Web Dev Hub     | 3
-- js-framework  | Web Dev Hub     | 2
-- announcements | Rust Developers | 1

-- Explanation: COUNT messages per user — "how many messages has each user sent?"
-- Output: one row per user with their message count
SELECT
    u.username,
    COUNT(m.id) AS messages_sent
FROM users u
LEFT JOIN messages m ON m.author_id = u.id
GROUP BY u.id, u.username
ORDER BY messages_sent DESC;
-- Output:
-- username | messages_sent
-- alice    | 4
-- carol    | 3
-- bob      | 3

-- Explanation: Most active channels — messages per channel with channel + server names
-- Output: channels ranked by activity
SELECT
    s.name    AS server,
    c.name    AS channel,
    c.type,
    COUNT(m.id) AS message_count,
    MAX(m.created_at) AS last_activity
FROM channels c
INNER JOIN servers  s ON c.server_id  = s.id
LEFT JOIN  messages m ON m.channel_id = c.id
GROUP BY s.id, s.name, c.id, c.name, c.type
ORDER BY message_count DESC, last_activity DESC;

-- Explanation: Messages per user per server
-- Output: how many messages each user sent in each server
SELECT
    u.username,
    s.name    AS server,
    COUNT(m.id) AS message_count
FROM users u
CROSS JOIN servers s   -- every user × every server combination
LEFT JOIN server_members sm ON sm.user_id = u.id AND sm.server_id = s.id
LEFT JOIN channels c ON c.server_id = s.id
LEFT JOIN messages m ON m.channel_id = c.id AND m.author_id = u.id
WHERE sm.user_id IS NOT NULL   -- only where user is a member
GROUP BY u.id, u.username, s.id, s.name
ORDER BY s.name, message_count DESC;

-- ══════════════════════════════════════════════════════════════════════════════
-- HAVING — filter on aggregated values
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: HAVING filters groups AFTER aggregation (WHERE filters rows BEFORE).
-- Think: WHERE is for rows, HAVING is for groups.
-- Output: only channels with more than 1 message
SELECT
    c.name      AS channel,
    COUNT(m.id) AS message_count
FROM channels c
LEFT JOIN messages m ON m.channel_id = c.id
GROUP BY c.id, c.name
HAVING COUNT(m.id) > 1
ORDER BY message_count DESC;
-- Output:
-- channel      | message_count
-- general      | 4     ← Rust Developers general
-- general      | 3     ← Web Dev Hub general
-- js-framework | 2

-- Explanation: HAVING with multiple conditions
-- Output: users who sent more than 2 messages AND have an avatar
SELECT
    u.username,
    u.avatar_url,
    COUNT(m.id) AS message_count
FROM users u
LEFT JOIN messages m ON m.author_id = u.id
WHERE u.avatar_url IS NOT NULL     -- WHERE filters users BEFORE grouping
GROUP BY u.id, u.username, u.avatar_url
HAVING COUNT(m.id) > 2            -- HAVING filters groups AFTER aggregation
ORDER BY message_count DESC;
-- Output: alice (4 messages, has avatar), carol (3 messages, has avatar)

-- ══════════════════════════════════════════════════════════════════════════════
-- WINDOW FUNCTIONS — aggregate without collapsing rows
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)
-- Numbers rows within a partition. Unlike GROUP BY, ALL rows are preserved.
-- Here: number messages within each channel by time.
-- Output: each message with its sequential number within its channel
SELECT
    c.name                                                          AS channel,
    u.username                                                      AS author,
    m.content,
    m.created_at,
    ROW_NUMBER() OVER (
        PARTITION BY m.channel_id          -- restart counter for each channel
        ORDER BY m.created_at ASC          -- number by time order within channel
    )                                                               AS message_number
FROM messages m
INNER JOIN users    u ON m.author_id  = u.id
INNER JOIN channels c ON m.channel_id = c.id
ORDER BY c.name, message_number;
-- Output:
-- channel      | author | content                           | message_number
-- announcements| alice  | Rust 2.0 announced!...            | 1
-- general      | alice  | Welcome to the Rust Developers... | 1
-- general      | bob    | Thanks alice!...                  | 2
-- general      | carol  | Ownership and borrowing...        | 3
-- ...

-- Explanation: LAG() — access the previous row's value within a partition.
-- Useful for: "time since last message", "compare to previous value".
-- Output: each message with the time delta since the previous message in that channel
SELECT
    c.name      AS channel,
    u.username  AS author,
    m.created_at,
    LAG(m.created_at) OVER (
        PARTITION BY m.channel_id
        ORDER BY m.created_at ASC
    )           AS prev_message_at,
    m.created_at - LAG(m.created_at) OVER (
        PARTITION BY m.channel_id
        ORDER BY m.created_at ASC
    )           AS time_since_prev
FROM messages m
INNER JOIN users    u ON m.author_id  = u.id
INNER JOIN channels c ON m.channel_id = c.id
ORDER BY c.name, m.created_at;
-- Output: time_since_prev is NULL for the first message in each channel (no previous)

-- Explanation: RANK() vs DENSE_RANK() — for ranking with possible ties
-- RANK: 1,1,3 (gap after tie)   DENSE_RANK: 1,1,2 (no gap)
-- Output: rank each user by message count
SELECT
    u.username,
    COUNT(m.id) AS message_count,
    RANK()       OVER (ORDER BY COUNT(m.id) DESC) AS rank,
    DENSE_RANK() OVER (ORDER BY COUNT(m.id) DESC) AS dense_rank
FROM users u
LEFT JOIN messages m ON m.author_id = u.id
GROUP BY u.id, u.username
ORDER BY message_count DESC;

-- Explanation: SUM() as a running total (cumulative sum)
-- Output: cumulative message count over time
SELECT
    DATE_TRUNC('day', created_at)  AS day,
    COUNT(*)                       AS messages_that_day,
    SUM(COUNT(*)) OVER (
        ORDER BY DATE_TRUNC('day', created_at)
    )                              AS cumulative_total
FROM messages
GROUP BY DATE_TRUNC('day', created_at)
ORDER BY day;
