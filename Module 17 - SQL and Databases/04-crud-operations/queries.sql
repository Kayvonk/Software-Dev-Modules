-- queries.sql: CRUD operations — Create, Read, Update, Delete
-- Run after schema.sql has been applied
-- psql postgresql://chatuser:secret@localhost:5432/chatapp -f queries.sql

-- ══════════════════════════════════════════════════════════════════════════════
-- CREATE (INSERT)
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: INSERT a single user. RETURNING gives back the generated values
-- without needing a second SELECT.
INSERT INTO users (username, email, password_hash)
VALUES ('alice', 'alice@example.com', '$2b$12$hashedpassword')
RETURNING id, username, created_at;
-- Output: one row
-- id                                   | username | created_at
-- a1b2c3d4-...                         | alice    | 2025-05-21 10:00:00+00

-- Explanation: INSERT multiple rows in one statement — more efficient than
-- separate INSERTs (one round-trip instead of N).
INSERT INTO users (username, email, password_hash) VALUES
    ('bob',   'bob@example.com',   '$2b$12$hash2'),
    ('carol', 'carol@example.com', '$2b$12$hash3')
RETURNING id, username;
-- Output: two rows, one per inserted user

-- Explanation: INSERT with ON CONFLICT DO NOTHING — idempotent insert.
-- Safe to run multiple times; does nothing if the email already exists.
INSERT INTO users (username, email, password_hash)
VALUES ('alice', 'alice@example.com', '$2b$12$newhash')
ON CONFLICT (email) DO NOTHING;
-- Output: INSERT 0 0  (0 rows inserted, no error)

-- Explanation: INSERT with ON CONFLICT DO UPDATE — upsert pattern.
-- If the username already exists, update the email instead.
INSERT INTO users (username, email, password_hash)
VALUES ('alice', 'alice2@example.com', '$2b$12$hash')
ON CONFLICT (username) DO UPDATE
    SET email = EXCLUDED.email,
        -- EXCLUDED refers to the row that was attempted to be inserted
        password_hash = EXCLUDED.password_hash
RETURNING id, username, email;
-- Output: alice's row with updated email

-- Explanation: INSERT a server (owner_id references alice's UUID)
-- In practice, you would use the UUID returned from the users INSERT above.
-- Here we use a subquery to look up alice's ID.
INSERT INTO servers (name, owner_id, description)
VALUES (
    'Rust Developers',
    (SELECT id FROM users WHERE username = 'alice'),
    'A community for Rust programming'
)
RETURNING id, name;
-- Output: one row with the generated server UUID

-- Explanation: INSERT a channel in the server we just created
INSERT INTO channels (server_id, name, type, topic)
VALUES (
    (SELECT id FROM servers WHERE name = 'Rust Developers'),
    'general',
    'text',
    'General discussion about Rust'
)
RETURNING id, name, type;
-- Output: id | name    | type
--        ... | general | text

-- Explanation: INSERT a message
INSERT INTO messages (channel_id, author_id, content)
VALUES (
    (SELECT id FROM channels WHERE name = 'general' LIMIT 1),
    (SELECT id FROM users WHERE username = 'alice'),
    'Hello everyone! Welcome to the Rust Developers server!'
)
RETURNING id, content, created_at;
-- Output: id | content | created_at

-- ══════════════════════════════════════════════════════════════════════════════
-- READ (SELECT)
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: SELECT all columns from users — useful for exploration,
-- but avoid SELECT * in production code (fragile to schema changes).
SELECT * FROM users;
-- Output: all rows, all columns

-- Explanation: SELECT specific columns — preferred in production.
SELECT id, username, email, is_online, created_at FROM users;
-- Output: all users, only the listed columns

-- Explanation: SELECT with WHERE clause — filter to a specific user.
SELECT id, username, email
FROM users
WHERE username = 'alice';
-- Output: exactly one row (username is UNIQUE)

-- Explanation: SELECT with multiple conditions using AND.
SELECT id, username, email
FROM users
WHERE is_online = TRUE
  AND created_at > NOW() - INTERVAL '30 days';
-- Output: users who are online AND created their account within the last 30 days

-- Explanation: SELECT with calculated column and alias.
SELECT
    username,
    created_at,
    NOW() - created_at AS account_age   -- interval = how long since account was created
FROM users
ORDER BY created_at ASC;
-- Output: username | created_at | account_age
--        alice    | 2025-...   | 00:05:32.123

-- ══════════════════════════════════════════════════════════════════════════════
-- UPDATE
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: UPDATE a single column. Always use WHERE to avoid updating
-- every row. RETURNING shows the new values without a second SELECT.
UPDATE users
SET is_online = TRUE
WHERE username = 'alice'
RETURNING id, username, is_online;
-- Output: alice's row with is_online = true

-- Explanation: UPDATE multiple columns at once.
UPDATE users
SET
    is_online  = TRUE,
    avatar_url = 'https://cdn.example.com/alice.png'
WHERE username = 'alice'
RETURNING id, username, is_online, avatar_url;
-- Output: alice's updated row

-- Explanation: UPDATE with a subquery — mark all members of a server as online.
UPDATE users
SET is_online = TRUE
WHERE id IN (
    SELECT user_id
    FROM server_members
    WHERE server_id = (SELECT id FROM servers WHERE name = 'Rust Developers')
);
-- Output: UPDATE N  (N = number of rows updated)

-- Explanation: UPDATE marking a message as edited — set edited_at to NOW().
UPDATE messages
SET
    content   = 'Hello everyone! (edited)',
    edited_at = NOW()
WHERE id = (SELECT id FROM messages ORDER BY created_at LIMIT 1)
RETURNING id, content, edited_at;
-- Output: the edited message row

-- ══════════════════════════════════════════════════════════════════════════════
-- DELETE
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: DELETE a specific row by ID. RETURNING confirms which row was deleted.
DELETE FROM messages
WHERE id = (SELECT id FROM messages ORDER BY created_at DESC LIMIT 1)
RETURNING id, content;
-- Output: the deleted message's data

-- Explanation: DELETE with a condition — remove all messages older than 1 year.
-- In production, batch this in smaller chunks to avoid locking the table.
DELETE FROM messages
WHERE created_at < NOW() - INTERVAL '1 year'
RETURNING id;
-- Output: ids of deleted messages (empty if no old messages exist)

-- Explanation: DELETE a user — because of ON DELETE CASCADE, this also
-- deletes their servers, memberships, and all related messages in one atomic operation.
-- WARNING: this is destructive and irreversible. Use with caution.
-- DELETE FROM users WHERE username = 'carol' RETURNING id, username;

-- ══════════════════════════════════════════════════════════════════════════════
-- NULL HANDLING
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: NULL is not a value — it represents the ABSENCE of a value.
-- You cannot compare with = ; you must use IS NULL or IS NOT NULL.
SELECT username, avatar_url
FROM users
WHERE avatar_url IS NULL;
-- Output: users without an avatar

-- Explanation: COALESCE returns the first non-NULL argument.
-- Useful for providing defaults in SELECT output.
SELECT
    username,
    COALESCE(avatar_url, 'https://cdn.example.com/default-avatar.png') AS avatar
FROM users;
-- Output: alice gets her avatar; others get the default

-- Explanation: NULLIF returns NULL if both arguments are equal.
-- Useful for turning sentinel values (empty string, 0) back into NULL.
SELECT NULLIF(content, '') AS content FROM messages;
-- Explanation: if content is an empty string, treat it as NULL
