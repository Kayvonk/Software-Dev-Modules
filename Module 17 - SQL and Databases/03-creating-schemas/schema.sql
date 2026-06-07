-- schema.sql: Full chat app schema
-- Run with: psql postgresql://chatuser:secret@localhost:5432/chatapp -f schema.sql
-- Or in psql: \i schema.sql

-- ── Extensions ────────────────────────────────────────────────────────────────
-- pgcrypto provides gen_random_uuid() for UUID primary keys
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ── Drop existing tables (for re-running this script in development) ──────────
-- ORDER matters: drop tables with foreign keys first
DROP TABLE IF EXISTS messages       CASCADE;
DROP TABLE IF EXISTS server_members CASCADE;
DROP TABLE IF EXISTS channels       CASCADE;
DROP TABLE IF EXISTS servers        CASCADE;
DROP TABLE IF EXISTS users          CASCADE;

-- ── users ─────────────────────────────────────────────────────────────────────
-- Central entity — everything references users.id
CREATE TABLE users (
    id            UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    username      VARCHAR(32)  UNIQUE NOT NULL,
    email         VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    avatar_url    TEXT,                          -- nullable: users may not have an avatar
    is_online     BOOLEAN      DEFAULT FALSE,    -- tracked in real-time, defaults to offline
    created_at    TIMESTAMPTZ  DEFAULT NOW()     -- TIMESTAMPTZ = timestamp with time zone
);

-- Why UUID instead of SERIAL integer?
-- - Safe to generate on the client (no round-trip to DB)
-- - No information leakage (attacker can't guess ID of adjacent user)
-- - Safe for sharding / distributed databases
-- - Slightly larger (16 bytes vs 4/8 bytes) and slightly slower for sorting

-- ── servers ───────────────────────────────────────────────────────────────────
-- A server is a community (like a Discord server / guild)
CREATE TABLE servers (
    id          UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(100) NOT NULL,
    owner_id    UUID         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    -- ON DELETE CASCADE: if the owner's user account is deleted, delete their servers too
    icon_url    TEXT,
    description TEXT,
    created_at  TIMESTAMPTZ  DEFAULT NOW()
);

-- ── channels ──────────────────────────────────────────────────────────────────
-- Channels belong to a server (like Discord channels)
CREATE TABLE channels (
    id         UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    server_id  UUID         NOT NULL REFERENCES servers(id) ON DELETE CASCADE,
    name       VARCHAR(100) NOT NULL,
    type       VARCHAR(20)  DEFAULT 'text' CHECK (type IN ('text', 'voice', 'announcement')),
    -- CHECK constraint: only allowed values; CHECK is evaluated on every INSERT/UPDATE
    topic      TEXT,
    position   INTEGER      DEFAULT 0,   -- display order within server
    created_at TIMESTAMPTZ  DEFAULT NOW()
);

-- ── messages ──────────────────────────────────────────────────────────────────
CREATE TABLE messages (
    id         UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    channel_id UUID         NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
    author_id  UUID         REFERENCES users(id) ON DELETE SET NULL,
    -- ON DELETE SET NULL: when user is deleted, keep the message but orphan it
    -- (the UI shows "Deleted User" for orphaned messages)
    content    TEXT         NOT NULL CHECK (char_length(content) BETWEEN 1 AND 4000),
    created_at TIMESTAMPTZ  DEFAULT NOW(),
    edited_at  TIMESTAMPTZ              -- NULL means never edited
);

-- ── server_members ────────────────────────────────────────────────────────────
-- Junction table: many-to-many relationship between users and servers
-- A user can be a member of many servers; a server can have many members
CREATE TABLE server_members (
    server_id UUID         NOT NULL REFERENCES servers(id)  ON DELETE CASCADE,
    user_id   UUID         NOT NULL REFERENCES users(id)    ON DELETE CASCADE,
    role      VARCHAR(20)  DEFAULT 'member' CHECK (role IN ('owner', 'admin', 'member')),
    joined_at TIMESTAMPTZ  DEFAULT NOW(),
    -- Composite primary key: a user can only be a member of a server ONCE
    PRIMARY KEY (server_id, user_id)
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
-- Rule of thumb: add indexes on columns used in WHERE, JOIN ON, and ORDER BY
-- PostgreSQL automatically indexes PRIMARY KEY and UNIQUE columns

-- messages.channel_id — used in "get all messages in channel X"
CREATE INDEX idx_messages_channel_id ON messages(channel_id);

-- messages.author_id — used in "get all messages by user X"
CREATE INDEX idx_messages_author_id ON messages(author_id);

-- messages.created_at — used in "get latest messages" ORDER BY created_at DESC
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);

-- channels.server_id — used in "get all channels in server X"
CREATE INDEX idx_channels_server_id ON channels(server_id);

-- server_members.user_id — used in "which servers is user X a member of?"
-- (server_id is already covered by the composite PK index as the leading column)
CREATE INDEX idx_server_members_user_id ON server_members(user_id);

-- ── Comments (optional but useful for documentation) ──────────────────────────
COMMENT ON TABLE  users                  IS 'Application users / accounts';
COMMENT ON COLUMN users.password_hash    IS 'bcrypt or argon2 hash — never store plaintext';
COMMENT ON TABLE  server_members         IS 'Many-to-many junction: users ↔ servers';
COMMENT ON COLUMN messages.edited_at     IS 'NULL if message has never been edited';
