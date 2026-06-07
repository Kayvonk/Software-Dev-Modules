# Creating Schemas in PostgreSQL

## What You'll Learn
- PostgreSQL data types and when to use each
- Constraints: NOT NULL, UNIQUE, CHECK, DEFAULT, REFERENCES
- Why you should index foreign key columns
- The difference between TEXT and VARCHAR
- How to write a production-quality schema

## Explanation

A schema is the structure of your database — the tables, columns, types, and constraints. Getting the schema right upfront prevents painful migrations later. PostgreSQL enforces your schema at the database level, not just in application code. This means even a buggy migration script or a direct `psql` edit cannot break your data invariants.

## Key Concepts

### PostgreSQL data types

| Type | Use when |
|---|---|
| `UUID` | Primary keys, IDs shared across services |
| `VARCHAR(n)` | Short strings with a known maximum length (usernames, codes) |
| `TEXT` | Strings of arbitrary length (messages, descriptions, URLs) |
| `INTEGER` / `BIGINT` | Whole numbers (counts, positions, ages) |
| `SERIAL` / `BIGSERIAL` | Auto-incrementing integer primary key (simpler alternative to UUID) |
| `BOOLEAN` | True/false flags |
| `TIMESTAMPTZ` | Date + time + time zone (always prefer over TIMESTAMP) |
| `TIMESTAMP` | Date + time without time zone (use only when time zone is truly irrelevant) |
| `JSONB` | Structured JSON — queryable, indexable, binary storage |
| `JSON` | JSON text — stored as-is, no indexing |
| `DECIMAL(p,s)` | Exact decimal numbers (money — never use FLOAT for currency) |
| `FLOAT` / `DOUBLE PRECISION` | Approximate decimals (scientific data, not money) |
| `BYTEA` | Binary data (file contents, encrypted blobs) |
| `ARRAY` | Arrays of any type (`INTEGER[]`, `TEXT[]`) |
| `ENUM` | Fixed set of string values (create with `CREATE TYPE`) |

### TEXT vs VARCHAR

```sql
-- VARCHAR(n) — enforces maximum length; padded to n in some databases (not Postgres)
username VARCHAR(32)   -- max 32 characters; error if exceeded

-- TEXT — no length limit; stored identically to VARCHAR internally in PostgreSQL
content TEXT           -- any length

-- PostgreSQL stores TEXT and VARCHAR identically.
-- VARCHAR(n) adds a length check; TEXT does not.
-- Recommendation: use TEXT unless you specifically want the length constraint.
```

### Constraints

Constraints are rules enforced by the database engine on every INSERT and UPDATE.

```sql
-- NOT NULL: column must always have a value
username VARCHAR(32) NOT NULL

-- UNIQUE: no two rows can share this value (creates an implicit index)
email VARCHAR(255) UNIQUE NOT NULL

-- DEFAULT: value used when INSERT doesn't specify this column
is_online BOOLEAN DEFAULT FALSE
created_at TIMESTAMPTZ DEFAULT NOW()

-- CHECK: arbitrary boolean expression that must be true
type VARCHAR(20) CHECK (type IN ('text', 'voice', 'announcement'))
content TEXT     CHECK (char_length(content) BETWEEN 1 AND 4000)
price DECIMAL    CHECK (price >= 0)

-- PRIMARY KEY: shorthand for NOT NULL + UNIQUE; identifies the row
id UUID PRIMARY KEY DEFAULT gen_random_uuid()

-- REFERENCES (Foreign Key): value must exist in another table
owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE
author_id UUID         REFERENCES users(id) ON DELETE SET NULL
```

### ON DELETE behaviour

| Action | Effect when parent row is deleted |
|---|---|
| `CASCADE` | Delete all child rows automatically |
| `SET NULL` | Set the foreign key column to NULL |
| `SET DEFAULT` | Set the column to its DEFAULT value |
| `RESTRICT` | Prevent deletion if child rows exist |
| `NO ACTION` | Like RESTRICT but checked at end of transaction |

Choosing:
- Messages belong to a channel → `CASCADE` (delete channel → delete its messages)
- Messages authored by a user → `SET NULL` (delete user → keep messages, show "Deleted User")
- Servers owned by a user → `CASCADE` (delete user → delete their servers)

### Composite primary key

A composite (compound) primary key uses multiple columns together as the unique identifier. Used for junction tables:

```sql
-- server_members: a user can only appear once per server
PRIMARY KEY (server_id, user_id)
-- Equivalent to: UNIQUE NOT NULL on (server_id, user_id) combined
```

### Indexes on foreign keys

PostgreSQL automatically creates indexes for `PRIMARY KEY` and `UNIQUE` constraints. It does NOT automatically index foreign key columns. You must create these manually:

```sql
-- Without these, JOINs on foreign keys scan the entire table (very slow)
CREATE INDEX idx_messages_channel_id ON messages(channel_id);
CREATE INDEX idx_messages_author_id  ON messages(author_id);
CREATE INDEX idx_channels_server_id  ON channels(server_id);
```

Rule: create an index on every foreign key column. The parent column (referenced side) is already indexed by its primary key.

### Schema design principles

**Use TIMESTAMPTZ, not TIMESTAMP**
```sql
-- Bad: no time zone stored; ambiguous across deployments in different regions
created_at TIMESTAMP DEFAULT NOW()

-- Good: stores the UTC offset; unambiguous regardless of server location
created_at TIMESTAMPTZ DEFAULT NOW()
```

**Use gen_random_uuid() or uuid_generate_v4() for UUIDs**
```sql
-- Requires pgcrypto extension
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
id UUID PRIMARY KEY DEFAULT gen_random_uuid()
```

**Add created_at to every table**
It costs almost nothing and is invaluable for debugging, auditing, and time-range queries.

**Use CHECK constraints for enums**
```sql
-- Simple approach: CHECK constraint
type VARCHAR(20) CHECK (type IN ('text', 'voice', 'announcement'))

-- Alternative: PostgreSQL ENUM type (more rigid; hard to add values later)
CREATE TYPE channel_type AS ENUM ('text', 'voice', 'announcement');
type channel_type DEFAULT 'text'
```

Prefer CHECK constraints — adding a new allowed value is `ALTER TABLE` vs `ALTER TYPE` with enum.

### Reading a table description in psql

```
chatapp=# \d messages
                          Table "public.messages"
   Column   │     Type         │ Nullable │          Default
────────────┼──────────────────┼──────────┼─────────────────────────────
 id         │ uuid             │ not null │ gen_random_uuid()
 channel_id │ uuid             │ not null │
 author_id  │ uuid             │          │
 content    │ text             │ not null │
 created_at │ timestamptz      │          │ now()
 edited_at  │ timestamptz      │          │
Indexes:
    "messages_pkey" PRIMARY KEY, btree (id)
    "idx_messages_author_id" btree (author_id)
    "idx_messages_channel_id" btree (channel_id)
    "idx_messages_created_at" btree (created_at DESC)
Foreign-key constraints:
    "messages_author_id_fkey" FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE SET NULL
    "messages_channel_id_fkey" FOREIGN KEY (channel_id) REFERENCES channels(id) ON DELETE CASCADE
Check constraints:
    "messages_content_check" CHECK (char_length(content) >= 1 AND char_length(content) <= 4000)
```

## Try It

1. Run `schema.sql` against your local PostgreSQL: `psql postgresql://chatuser:secret@localhost:5432/chatapp -f schema.sql`. Verify with `\dt`.
2. Use `\d users` and `\d messages` to examine the table structure. Find the indexes, foreign keys, and check constraints.
3. Try to violate a constraint: `INSERT INTO users (username, email, password_hash) VALUES ('al', 'alice@example.com', 'hash'); INSERT INTO users (username, email, password_hash) VALUES ('bob', 'alice@example.com', 'hash');` — what error do you get on the second insert?
4. Add a `bio` column to `users` as `TEXT` (nullable, no default). Use `ALTER TABLE users ADD COLUMN bio TEXT;`. Run `\d users` to confirm.

## Summary

PostgreSQL data types enforce what kind of data can go in each column. Constraints (NOT NULL, UNIQUE, CHECK, REFERENCES) enforce invariants at the database level — not just in application code. Always use TIMESTAMPTZ, not TIMESTAMP. Add indexes on every foreign key column. Use TEXT for variable-length strings unless you specifically need VARCHAR's length check. The composite primary key in a junction table (like server_members) is the idiomatic many-to-many pattern.
