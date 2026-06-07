# Capstone Lesson 02 — Database Schema

## What You'll Build
The PostgreSQL schema for the chat application — tables for users, channels, messages, and memberships.

---

## Schema Design

### Entity Relationship Diagram

```
users
 ├── id (PK)
 ├── username (UNIQUE)
 ├── email (UNIQUE)
 ├── password_hash
 └── created_at

channels
 ├── id (PK)
 ├── name (UNIQUE)
 ├── description
 ├── created_by → users.id
 └── created_at

channel_members            ← junction table (many-to-many)
 ├── user_id → users.id
 ├── channel_id → channels.id
 ├── joined_at
 └── PRIMARY KEY (user_id, channel_id)

messages
 ├── id (PK)
 ├── channel_id → channels.id
 ├── user_id → users.id
 ├── content
 └── created_at
```

---

## Design Decisions

**Why a junction table for channel_members?**
A user can be in many channels; a channel has many users. Many-to-many relationships require a junction table.

**Why store `password_hash` not `password`?**
Passwords are never stored in plain text. The hash is produced by bcrypt at registration and verified at login. The original password is never stored.

**Why `created_at` timestamps everywhere?**
Message ordering, auditing, and "last active" features all need timestamps.

**Why use SERIAL instead of UUID for message IDs?**
For messages, sequential integer IDs are fine and allow efficient range queries (`WHERE id > last_seen_id`). UUIDs are better for distributed systems where multiple servers generate IDs simultaneously.

---

## Running the Schema

```bash
# Connect to PostgreSQL
psql -U postgres

# Create the database
CREATE DATABASE chatapp;
\c chatapp

# Run the schema
\i schema.sql

# Verify
\dt
```

---

## Expected Output

```
                 List of relations
 Schema │      Name       │ Type  │ Owner
────────┼─────────────────┼───────┼──────────
 public │ channel_members │ table │ postgres
 public │ channels        │ table │ postgres
 public │ messages        │ table │ postgres
 public │ users           │ table │ postgres
```

---

## Indexes

The schema includes indexes on frequently queried columns:
- `messages.channel_id` — loading a channel's messages
- `messages.created_at` — sorting by time
- `channel_members.channel_id` — checking who's in a channel

Without these, fetching a busy channel's history would scan the entire messages table.
