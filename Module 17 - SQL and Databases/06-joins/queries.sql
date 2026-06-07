-- queries.sql: JOIN queries on the chat app schema
-- Assumes seed data from schema.sql in this directory has been loaded

-- ══════════════════════════════════════════════════════════════════════════════
-- INNER JOIN — only rows that match in BOTH tables
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: INNER JOIN links messages to their authors.
-- Only messages with a non-NULL author_id that exists in users are returned.
-- Messages with author_id = NULL (deleted users) are excluded.
-- Output: content + author's username for all 10 messages
SELECT
    m.id,
    m.content,
    u.username AS author,
    m.created_at
FROM messages m
INNER JOIN users u ON m.author_id = u.id
ORDER BY m.created_at DESC;
-- Output:
-- id    | content                              | author | created_at
-- ddd10 | The composition API...               | carol  | 2025-05-21 ...
-- ddd9  | Vue 4 is looking...                  | bob    | 2025-05-20 ...
-- ...

-- Explanation: Multiple JOINs — messages with their author AND their channel name
-- Output: content, author username, channel name, and server name in one row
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
-- Output:
-- content                        | author | channel    | server
-- The composition API...         | carol  | js-framework | Web Dev Hub
-- Vue 4 is looking...            | bob    | js-framework | Web Dev Hub
-- ...

-- Explanation: JOIN with WHERE — filter to a specific channel after joining
-- Output: messages in the 'general' channel of 'Rust Developers', with author names
SELECT
    m.content,
    u.username  AS author,
    m.created_at
FROM messages m
INNER JOIN users    u ON m.author_id  = u.id
INNER JOIN channels c ON m.channel_id = c.id
INNER JOIN servers  s ON c.server_id  = s.id
WHERE s.name = 'Rust Developers'
  AND c.name = 'general'
ORDER BY m.created_at ASC;
-- Output: 4 messages from the Rust Developers #general channel

-- ══════════════════════════════════════════════════════════════════════════════
-- LEFT JOIN — all rows from the left table, matched rows from the right (or NULL)
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: LEFT JOIN shows ALL users, even those with no messages.
-- For users with no messages, the message columns are NULL.
-- Output: all 3 users; message count per user (0 if they have none)
SELECT
    u.username,
    COUNT(m.id) AS message_count
FROM users u
LEFT JOIN messages m ON m.author_id = u.id
GROUP BY u.id, u.username
ORDER BY message_count DESC;
-- Output:
-- username | message_count
-- alice    | 4
-- carol    | 3
-- bob      | 3

-- Explanation: LEFT JOIN to find users who have posted NO messages.
-- The "IS NULL after LEFT JOIN" trick identifies non-matching rows.
-- Output: usernames with no messages (empty set with our seed data)
SELECT u.username
FROM users u
LEFT JOIN messages m ON m.author_id = u.id
WHERE m.id IS NULL;
-- Output: (empty — all our seed users have at least one message)

-- Explanation: LEFT JOIN all channels with their latest message
-- Even channels with no messages are included (latest_message = NULL)
-- Output: channel name, server name, and most recent message content
SELECT
    c.name       AS channel,
    s.name       AS server,
    MAX(m.created_at) AS latest_message_at
FROM channels c
INNER JOIN servers s ON c.server_id = s.id
LEFT JOIN  messages m ON m.channel_id = c.id
GROUP BY c.id, c.name, s.name
ORDER BY latest_message_at DESC NULLS LAST;
-- Output:
-- channel      | server          | latest_message_at
-- js-framework | Web Dev Hub     | 2025-05-21 ...
-- general      | Web Dev Hub     | ...
-- general      | Rust Developers | ...
-- announcements| Rust Developers | ...

-- ══════════════════════════════════════════════════════════════════════════════
-- JOIN with aliases — standard practice for readability
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: Aliases (m, u, c, s) are essential when joining multiple tables
-- that may share column names (e.g., both have 'id', 'name', 'created_at').
-- Output: full message detail with aliases
SELECT
    m.id         AS message_id,
    m.content,
    m.created_at AS posted_at,
    m.edited_at,
    u.id         AS user_id,
    u.username,
    u.avatar_url,
    c.name       AS channel_name,
    s.name       AS server_name
FROM       messages m
INNER JOIN users    u ON m.author_id  = u.id
INNER JOIN channels c ON m.channel_id = c.id
INNER JOIN servers  s ON c.server_id  = s.id
ORDER BY m.created_at DESC
LIMIT 5;

-- ══════════════════════════════════════════════════════════════════════════════
-- Self-join — a table joined to itself
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: Find pairs of users who are members of the same server.
-- We join server_members to itself on server_id, requiring different user_ids.
-- u1.id < u2.id prevents duplicate pairs (alice-bob and bob-alice).
-- Output: pairs of users sharing at least one server
SELECT DISTINCT
    u1.username AS user1,
    u2.username AS user2,
    s.name      AS shared_server
FROM server_members sm1
INNER JOIN server_members sm2 ON sm1.server_id = sm2.server_id
                              AND sm1.user_id < sm2.user_id   -- avoid duplicates
INNER JOIN users u1 ON sm1.user_id = u1.id
INNER JOIN users u2 ON sm2.user_id = u2.id
INNER JOIN servers s ON sm1.server_id = s.id
ORDER BY u1.username, u2.username;
-- Output:
-- user1 | user2 | shared_server
-- alice | bob   | Rust Developers
-- alice | bob   | Web Dev Hub
-- alice | carol | Rust Developers
-- alice | carol | Web Dev Hub
-- bob   | carol | Rust Developers
-- bob   | carol | Web Dev Hub

-- ══════════════════════════════════════════════════════════════════════════════
-- JOIN with WHERE — filter after joining
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: Find admin and owner members with their user info.
-- Filter applied AFTER the join.
-- Output: users with elevated roles and which servers they administer
SELECT
    u.username,
    sm.role,
    s.name AS server
FROM server_members sm
INNER JOIN users   u ON sm.user_id   = u.id
INNER JOIN servers s ON sm.server_id = s.id
WHERE sm.role IN ('owner', 'admin')
ORDER BY s.name, sm.role, u.username;
-- Output:
-- username | role  | server
-- alice    | owner | Rust Developers
-- carol    | admin | Rust Developers
-- bob      | owner | Web Dev Hub
