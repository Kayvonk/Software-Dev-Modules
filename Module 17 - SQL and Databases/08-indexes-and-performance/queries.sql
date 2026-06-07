-- queries.sql: Indexes and query performance
-- Demonstrates EXPLAIN ANALYZE, index creation, and maintenance commands

-- ══════════════════════════════════════════════════════════════════════════════
-- EXPLAIN ANALYZE — understand how PostgreSQL executes a query
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: EXPLAIN shows the query plan (what PostgreSQL WOULD do).
-- ANALYZE actually executes and shows real timing. Use both together.
-- Output: a query plan tree with cost estimates and actual row counts

-- Without index (if you temporarily drop idx_messages_author_id):
-- Seq Scan on messages (cost=0.00..1.XX rows=N width=N) (actual time=... rows=N loops=1)
-- With index:
-- Index Scan using idx_messages_author_id on messages (cost=0.00..... rows=N)
EXPLAIN ANALYZE
SELECT id, content, created_at
FROM messages
WHERE author_id = 'aaaaaaaa-0000-0000-0000-000000000001'
ORDER BY created_at DESC;

-- Explanation: EXPLAIN ANALYZE on a JOIN query
-- Output: shows nested loop vs hash join vs merge join selection
EXPLAIN ANALYZE
SELECT m.content, u.username
FROM messages m
INNER JOIN users u ON m.author_id = u.id
WHERE u.username = 'alice'
ORDER BY m.created_at DESC;

-- Explanation: EXPLAIN (BUFFERS, ANALYZE) — also shows cache hit/miss statistics
-- Output: shared hit=N shows rows served from PostgreSQL's buffer cache (good!)
-- shared read=N shows rows read from disk (potentially slow)
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT COUNT(*) FROM messages WHERE channel_id = 'cccccccc-0000-0000-0000-000000000001';

-- ══════════════════════════════════════════════════════════════════════════════
-- CREATE INDEX — standard B-tree index
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: Standard index on a column used in WHERE and JOIN ON clauses.
-- PostgreSQL uses a B-tree by default — good for =, <, >, BETWEEN, IN, ORDER BY.
-- The schema from lesson 03 already creates these; shown here for reference.
CREATE INDEX IF NOT EXISTS idx_messages_channel_id ON messages(channel_id);
CREATE INDEX IF NOT EXISTS idx_messages_author_id  ON messages(author_id);
CREATE INDEX IF NOT EXISTS idx_channels_server_id  ON channels(server_id);

-- Explanation: Index on created_at DESC — sorted descending matches ORDER BY DESC queries.
-- "Get the latest messages" queries use this without an additional sort step.
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at DESC);

-- Explanation: CONCURRENTLY builds the index without locking the table for writes.
-- Safe to run in production on a live database.
-- Note: cannot be run inside a transaction block.
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_email ON users(email);
-- (Commented because email already has a UNIQUE constraint which creates an index)

-- ══════════════════════════════════════════════════════════════════════════════
-- CREATE UNIQUE INDEX
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: UNIQUE index enforces uniqueness AND allows fast lookups.
-- Already implied by UNIQUE constraint on users.username and users.email.
-- Shown here explicitly to demonstrate the syntax.
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username_unique ON users(username);
-- (If the UNIQUE constraint already exists, this will succeed because IF NOT EXISTS)

-- ══════════════════════════════════════════════════════════════════════════════
-- PARTIAL INDEX — index only a subset of rows
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: A partial index only indexes rows matching a WHERE clause.
-- Much smaller than a full index. Queries MUST include the same WHERE condition
-- to use the partial index.
-- Use case: index only unread/recent/active records (most queries filter on status).

-- Example: index only unread messages (hypothetical 'read' column)
-- CREATE INDEX idx_messages_unread ON messages(channel_id, created_at)
-- WHERE read = FALSE;
-- This index is tiny (only unread rows) vs indexing every message ever.

-- Practical example with our schema: index only edited messages
CREATE INDEX IF NOT EXISTS idx_messages_edited
    ON messages(channel_id, edited_at)
    WHERE edited_at IS NOT NULL;
-- This index only contains rows where edited_at IS NOT NULL.
-- Query: "get all edited messages in a channel" — tiny, fast index scan.
EXPLAIN ANALYZE
SELECT id, content, edited_at
FROM messages
WHERE channel_id = 'cccccccc-0000-0000-0000-000000000001'
  AND edited_at IS NOT NULL;

-- ══════════════════════════════════════════════════════════════════════════════
-- COMPOSITE INDEX (multi-column)
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: A composite index covers multiple columns.
-- Order matters: (a, b) index helps queries filtering on a alone, or a+b together.
-- It does NOT help queries filtering on b alone.
-- Use case: "get messages in a channel ordered by time" — both columns in WHERE + ORDER BY
CREATE INDEX IF NOT EXISTS idx_messages_channel_created
    ON messages(channel_id, created_at DESC);
-- This single index covers: WHERE channel_id = X ORDER BY created_at DESC
-- Better than two separate indexes for this specific query pattern.

EXPLAIN ANALYZE
SELECT id, content, created_at
FROM messages
WHERE channel_id = 'cccccccc-0000-0000-0000-000000000001'
ORDER BY created_at DESC
LIMIT 20;

-- Explanation: Expression index — index on a function of a column.
-- Use case: case-insensitive username search without ILIKE (which can't use a standard index).
CREATE INDEX IF NOT EXISTS idx_users_username_lower
    ON users(LOWER(username));
-- Query must use the same expression:
-- WHERE LOWER(username) = LOWER('Alice')   ← uses index
-- WHERE username ILIKE 'alice'              ← does NOT use this index

EXPLAIN ANALYZE
SELECT id, username FROM users WHERE LOWER(username) = 'alice';

-- ══════════════════════════════════════════════════════════════════════════════
-- VACUUM and ANALYZE — maintenance commands
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: PostgreSQL uses MVCC (Multi-Version Concurrency Control).
-- Deleted/updated rows are not physically removed — they become "dead tuples".
-- VACUUM reclaims space from dead tuples so it can be reused.
-- PostgreSQL runs autovacuum automatically, but manual VACUUM is useful after
-- bulk deletes/updates.
VACUUM messages;
-- Output: VACUUM (no rows returned)

-- Explanation: VACUUM ANALYZE combines space reclaim + statistics update.
-- PostgreSQL's query planner uses statistics (row counts, value distributions)
-- to choose the optimal query plan. Stale statistics → bad plans.
VACUUM ANALYZE messages;
VACUUM ANALYZE users;

-- Explanation: VACUUM FULL rewrites the table entirely, reclaiming all dead space.
-- Locks the table — only use during maintenance windows, not on live databases.
-- VACUUM FULL messages;  -- commented: locks table, only for maintenance

-- Explanation: ANALYZE alone — just update statistics without vacuuming.
-- Run this after bulk imports to help the planner.
ANALYZE messages;
ANALYZE users;

-- ══════════════════════════════════════════════════════════════════════════════
-- Checking existing indexes
-- ══════════════════════════════════════════════════════════════════════════════

-- Explanation: View all indexes on the messages table
-- Output: index names, columns, uniqueness
SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'messages'
ORDER BY indexname;

-- Explanation: Check index usage statistics — is your index actually being used?
-- Output: seq_scan vs idx_scan counts; high seq_scan on a large table = missing index
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan,       -- how many times this index was used
    idx_tup_read,   -- tuples read via this index
    idx_tup_fetch   -- tuples fetched (after heap fetch)
FROM pg_stat_user_indexes
WHERE tablename IN ('messages', 'users', 'channels', 'servers')
ORDER BY idx_scan DESC;

-- Explanation: Find tables with high sequential scans (potential missing indexes)
-- Output: tables where seq_scan is much higher than idx_scan
SELECT
    tablename,
    seq_scan,
    idx_scan,
    n_live_tup AS live_rows
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY seq_scan DESC;
