# What Is a Database?

## What You'll Learn
- Why files are not enough for real applications
- The difference between relational and NoSQL databases
- When to choose PostgreSQL vs MongoDB vs Redis
- SQL as a language vs PostgreSQL as an engine
- Primary keys, foreign keys, and indexes
- How to read an ERD (Entity Relationship Diagram)

## Explanation

When you start building software, you store data in files — JSON, CSV, text. This works for one user, no concurrency, and simple queries. The moment you add a second user, or need to ask "give me all messages from alice in the last 24 hours", files fall apart.

Databases solve the problems files cannot:
- **Concurrency**: thousands of users reading and writing simultaneously without corruption
- **Queries**: find, filter, sort, and aggregate data without loading everything into memory
- **Relationships**: link data across multiple tables (users → messages → channels)
- **ACID guarantees**: your data is never in a half-written state, even if the server crashes

## Key Concepts

### Why files aren't enough

| Problem | Files | Database |
|---|---|---|
| Two users write at the same time | Corruption | Handled with transactions + locking |
| "Find all messages from alice" | Load everything, loop in code | `SELECT * WHERE author = 'alice'` |
| "Delete a user and all their messages" | Multiple file operations, risk of partial delete | CASCADE DELETE in one transaction |
| Server crashes mid-write | Corrupted file | WAL (Write-Ahead Log) ensures durability |
| 10 million records | Memory exhaustion | Indexes make lookups O(log n) |

### Relational vs NoSQL

**Relational (PostgreSQL, MySQL, SQLite)**
- Data lives in tables with rows and columns
- Relationships defined by foreign keys
- Schema enforced — you define columns and types upfront
- Queries written in SQL
- Strong ACID guarantees
- Best for: structured data with relationships, transactional workloads, anything where data integrity matters

**Document (MongoDB)**
- Data stored as JSON-like documents
- Flexible schema — each document can have different fields
- Great for hierarchical or nested data
- Queries in MongoDB Query Language (MQL)
- Best for: content management, catalogues, data with variable shape

**Key-Value (Redis)**
- Data stored as key → value pairs
- Extremely fast (in-memory)
- No relationships, no complex queries
- Best for: caching, session storage, pub/sub messaging, rate limiting, leaderboards

### When each wins

| Use case | Choose |
|---|---|
| Chat app messages, user accounts, server memberships | PostgreSQL |
| Product catalogue where each product has different attributes | MongoDB |
| Caching database query results for 60 seconds | Redis |
| Session tokens for logged-in users | Redis |
| Analytics over 1 billion rows | PostgreSQL with partitioning, or ClickHouse |
| Full-text search | PostgreSQL (tsvector) or Elasticsearch |
| Hierarchical data (org charts, file trees) | PostgreSQL (recursive CTEs / ltree) |

### SQL as a language, PostgreSQL as the engine

**SQL** (Structured Query Language) is the standard language for relational databases. It was standardised by ISO in 1987 and is understood by PostgreSQL, MySQL, SQLite, SQL Server, and Oracle.

**PostgreSQL** is a specific database engine — the software that stores your data on disk, processes queries, enforces constraints, and manages connections. PostgreSQL implements SQL plus many extensions (UUID, JSON operators, window functions, full-text search, extensions like PostGIS).

The distinction: SQL is what you write; PostgreSQL is what runs it.

### Primary keys, foreign keys, and indexes

**Primary key** — uniquely identifies each row in a table. No two rows can share a primary key value. Cannot be NULL.

```sql
-- UUID primary key (recommended for distributed systems)
id UUID PRIMARY KEY DEFAULT gen_random_uuid()

-- Integer primary key (simpler, sequential)
id SERIAL PRIMARY KEY
```

**Foreign key** — a column that references the primary key of another table. Enforces referential integrity — you cannot reference a row that doesn't exist.

```sql
-- messages.author_id must exist in users.id
author_id UUID REFERENCES users(id) ON DELETE SET NULL
```

`ON DELETE` options:
- `CASCADE` — delete child rows when parent is deleted
- `SET NULL` — set the foreign key to NULL
- `RESTRICT` — prevent deletion if child rows exist (default)
- `NO ACTION` — like RESTRICT but deferred

**Index** — a separate data structure (usually a B-tree) that allows fast lookups on a column. Without an index, finding rows requires scanning the entire table. With an index, lookup is O(log n).

```sql
-- Automatically created on PRIMARY KEY and UNIQUE columns
-- Manually created for columns you filter or join on:
CREATE INDEX idx_messages_channel_id ON messages(channel_id);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
```

### ERD — Entity Relationship Diagram

An ERD shows tables (entities), their columns (attributes), and the relationships between them. Lines between tables show cardinality:

```
users                    server_members              servers
─────────────────        ─────────────────           ─────────────────
id (PK) UUID    ◄──1──── user_id (FK)                id (PK) UUID
username VARCHAR         server_id (FK) ────M►──────  name VARCHAR
email VARCHAR            role VARCHAR                 owner_id (FK) ──────►── users.id
password_hash VARCHAR    joined_at TIMESTAMP          description TEXT
avatar_url TEXT                                       created_at TIMESTAMP
is_online BOOLEAN
created_at TIMESTAMP
      │
      │ 1
      │
      ▼ M
messages                         channels
─────────────────                ─────────────────
id (PK) UUID                     id (PK) UUID
channel_id (FK) ────────────────► channels.id
author_id (FK)                   server_id (FK) ──────────────────► servers.id
content TEXT                     name VARCHAR
created_at TIMESTAMP             type VARCHAR (text|voice|announcement)
edited_at TIMESTAMP              topic TEXT
                                 position INTEGER
                                 created_at TIMESTAMP
```

Reading the diagram:
- One `user` can be a member of many `servers` (via `server_members`)
- One `server` has many `channels`
- One `channel` has many `messages`
- One `user` can author many `messages`
- `server_members` is a **junction table** (also called associative table) — it represents the many-to-many relationship between users and servers

### ACID properties

| Letter | Property | Meaning |
|---|---|---|
| A | Atomicity | All operations in a transaction succeed, or none do |
| C | Consistency | Data always moves from one valid state to another |
| I | Isolation | Concurrent transactions don't see each other's partial state |
| D | Durability | Once committed, data survives crashes |

## Try It

1. Draw an ERD on paper for a simple todo app: users have many todo lists, each list has many tasks.
2. Identify the primary keys and foreign keys in the chat app schema above.
3. Which table would you add an index to first, and on which column? Why?
4. You need to store user preferences (notification settings, theme, language) — each user may have different keys. Would you use PostgreSQL with a JSONB column, or MongoDB? Argue both sides.

## Summary

Files break under concurrency, large datasets, and complex queries. Relational databases (PostgreSQL) solve this with tables, SQL, transactions, and ACID guarantees. NoSQL databases (MongoDB, Redis) trade those guarantees for flexibility and speed in specific use cases. SQL is the language; PostgreSQL is the engine. Primary keys uniquely identify rows; foreign keys link tables; indexes make queries fast. An ERD visualises the relationships between tables — read it before writing any queries.
