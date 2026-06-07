# Indexes and Performance

## What You'll Learn
- What an index is and how B-tree indexes work
- EXPLAIN ANALYZE: reading a query plan
- When to add indexes (and when not to)
- CREATE INDEX: standard, unique, partial, composite, expression
- VACUUM and ANALYZE for database maintenance
- Index bloat and how to detect unused indexes

## Explanation

An index is a separate data structure maintained by the database that allows fast lookups on a column's values without scanning every row. Without an index, finding rows requires reading the entire table — fine for 1,000 rows, devastating for 10 million.

The tradeoff: indexes speed up reads but slow down writes (INSERT/UPDATE/DELETE must update the index too). They also consume disk space. The art is knowing when the read benefit outweighs the write cost.

## Key Concepts

### How a B-tree index works

A B-tree index stores column values in a sorted tree structure. Each internal node narrows the search. Leaf nodes point to the actual table row (heap).

```
       [bob, carol]             ← root: split at these values
      /       |      \
  [alice]  [bob]  [carol, dave]  ← leaf nodes with row pointers
```

Lookup of `username = 'carol'` traverses 2–3 levels instead of scanning all rows. For a 1-million-row table, a B-tree find takes ~20 node reads vs 1,000,000 row reads.

B-tree indexes support: `=`, `<`, `>`, `<=`, `>=`, `BETWEEN`, `IN`, `ORDER BY`, `LIKE 'prefix%'`

They do NOT efficiently support: `LIKE '%suffix'`, `ILIKE`, `OR` across multiple columns, functions applied to the column.

### EXPLAIN ANALYZE — reading query plans

```sql
EXPLAIN ANALYZE SELECT * FROM messages WHERE author_id = $1;
```

Output to understand:

```
Index Scan using idx_messages_author_id on messages
  (cost=0.29..8.31 rows=4 width=152)
  (actual time=0.021..0.025 rows=4 loops=1)
  Index Cond: (author_id = 'uuid...')
Planning Time: 0.1 ms
Execution Time: 0.05 ms
```

| Term | Meaning |
|---|---|
| `Seq Scan` | Full table scan — every row read |
| `Index Scan` | Used an index to find rows |
| `Index Only Scan` | All needed data in index (very fast) |
| `Bitmap Heap Scan` | Index to find pages, then heap fetch |
| `Hash Join` | Two tables joined using a hash table |
| `Nested Loop` | Outer table rows looped; inner table looked up per row |
| `cost=X..Y` | Estimated cost: X=startup, Y=total (in abstract planner units) |
| `rows=N` | Planner's estimate of rows returned |
| `actual time=X..Y` | Real milliseconds; Y=per-loop total |
| `loops=N` | How many times this node was executed |

**Red flags in EXPLAIN output:**
- `Seq Scan` on a large table with `rows=N` where N is small → missing index
- `rows=100` estimate but `actual rows=50000` → stale statistics, run `ANALYZE`
- High `loops` on a nested loop inner side → consider restructuring the join

### When to add indexes

**Add an index on:**
- Every foreign key column (prevents full table scans on JOINs)
- Columns frequently used in WHERE clauses
- Columns used in ORDER BY (especially with DESC for recent-first queries)
- Columns used in JOIN ON conditions (if not already a PK/unique)

```sql
-- The rule: if this query scans the full table to answer a common question, add an index
-- "Get all messages in a channel" — channel_id is almost always in WHERE
CREATE INDEX idx_messages_channel_id ON messages(channel_id);

-- "Get latest messages" — frequently ORDER BY created_at DESC
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
```

**Do NOT add an index on:**
- Columns with very low cardinality (e.g., `is_online BOOLEAN` — only two values)
- Tables that are almost exclusively written to (insert-heavy logs, time-series without reads)
- Columns rarely used in WHERE/JOIN/ORDER BY
- Very small tables (< ~1000 rows) — sequential scan is faster than index overhead

### Index types

```sql
-- Standard B-tree (default) — use for most cases
CREATE INDEX idx_messages_channel_id ON messages(channel_id);

-- Unique index — also enforces uniqueness
CREATE UNIQUE INDEX idx_users_email ON users(email);

-- Partial index — only indexes rows matching the WHERE
-- Much smaller; queries must include the same WHERE condition
CREATE INDEX idx_messages_unread ON messages(channel_id)
WHERE read = FALSE;  -- hypothetical column

-- Composite (multi-column) index
-- Helps queries filtering on leading columns: (channel_id) or (channel_id, created_at)
-- Does NOT help queries filtering on created_at alone
CREATE INDEX idx_messages_channel_created ON messages(channel_id, created_at DESC);

-- Expression index — index on a function result
CREATE INDEX idx_users_username_lower ON users(LOWER(username));
-- Query must use: WHERE LOWER(username) = LOWER($1)

-- GIN index — for JSONB, arrays, and full-text search
-- CREATE INDEX idx_users_metadata ON users USING GIN(metadata);  -- if metadata is JSONB
```

### VACUUM and ANALYZE

PostgreSQL uses MVCC (Multi-Version Concurrency Control): deleted/updated rows aren't immediately erased — they become "dead tuples". VACUUM reclaims this space.

```sql
-- Reclaim dead tuple space (autovacuum does this automatically, but you can trigger it)
VACUUM messages;

-- Reclaim space + update statistics for the query planner
VACUUM ANALYZE messages;

-- Update statistics only (fast; run after bulk imports)
ANALYZE messages;

-- VACUUM FULL: rewrites table, max space reclaim — LOCKS TABLE
-- Only during maintenance windows
VACUUM FULL messages;

-- View dead tuple accumulation
SELECT tablename, n_dead_tup, n_live_tup
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY n_dead_tup DESC;
```

### Detecting unused or bloated indexes

```sql
-- Indexes with zero or very few uses — candidates for removal
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan AS times_used,
    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
FROM pg_stat_user_indexes
JOIN pg_index USING (indexrelid)
WHERE idx_scan < 10
  AND NOT indisprimary
  AND NOT indisunique
ORDER BY pg_relation_size(indexrelid) DESC;

-- Table sizes including indexes
SELECT
    tablename,
    pg_size_pretty(pg_total_relation_size(tablename::regclass)) AS total,
    pg_size_pretty(pg_relation_size(tablename::regclass))       AS table,
    pg_size_pretty(pg_indexes_size(tablename::regclass))        AS indexes
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(tablename::regclass) DESC;
```

### Index bloat

Indexes accumulate dead entries just like tables. PostgreSQL's autovacuum reclaims some, but heavy INSERT/UPDATE/DELETE workloads can cause bloat:

```sql
-- Check index bloat (requires pgstattuple extension)
CREATE EXTENSION IF NOT EXISTS pgstattuple;
SELECT * FROM pgstatindex('idx_messages_channel_id');
-- Look at: avg_leaf_density — below 50% suggests bloat
-- Fix: REINDEX INDEX CONCURRENTLY idx_messages_channel_id (safe on live DB)
```

## Common Mistakes

**1. Adding an index on a low-cardinality column**
```sql
-- is_online only has 2 values — the index is almost useless
-- The planner prefers a seq scan when >~10% of rows match
CREATE INDEX idx_users_online ON users(is_online);  -- rarely helpful
```

**2. Using LIKE with a leading wildcard — index can't help**
```sql
WHERE username LIKE '%alice'  -- seq scan
WHERE username LIKE 'alice%'  -- can use index
-- For contains-anywhere search, use pg_trgm extension with GIN index
```

**3. Running VACUUM FULL on a production table**
It takes a full exclusive lock. Use `REINDEX CONCURRENTLY` and wait for autovacuum on production.

**4. Too many indexes on a write-heavy table**
Each index must be updated on every INSERT/UPDATE/DELETE. A table with 10 indexes has 10x the write overhead. Profile before adding.

**5. Forgetting CONCURRENTLY on production**
```sql
CREATE INDEX idx_new ON large_table(column);            -- locks table!
CREATE INDEX CONCURRENTLY idx_new ON large_table(column); -- safe on production
```

## Try It

1. Run `EXPLAIN ANALYZE SELECT * FROM messages WHERE author_id = '...'` before and after dropping `idx_messages_author_id`. Compare the plan type (Index Scan vs Seq Scan) and timing.
2. Create a partial index on `messages(channel_id)` where `edited_at IS NOT NULL`. Run `EXPLAIN ANALYZE` on a query filtering both conditions and verify the index is used.
3. Run `VACUUM ANALYZE` on all tables. Then query `pg_stat_user_tables` to see `n_dead_tup` counts.
4. Query `pg_stat_user_indexes` to find any indexes with `idx_scan = 0` (unused indexes).

## Summary

Indexes accelerate reads at the cost of write overhead and disk space. B-tree indexes (the default) support equality, range, and order-by operations. `EXPLAIN ANALYZE` shows which indexes are used and where the query time is spent. Add indexes on foreign keys, frequently-filtered columns, and ORDER BY columns. Avoid indexes on low-cardinality columns and write-heavy tables with few reads. Partial indexes are powerful for large tables where only a fraction of rows are queried. `VACUUM ANALYZE` keeps space reclaimed and query planner statistics current.
