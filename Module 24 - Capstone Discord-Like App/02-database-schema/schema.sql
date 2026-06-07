-- Capstone: Discord-Like Chat App
-- Run with: psql -U postgres -d chatapp -f schema.sql

-- ── Users ─────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    username      TEXT        NOT NULL UNIQUE,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    avatar_url    TEXT,
    is_online     BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Channels ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS channels (
    id          SERIAL PRIMARY KEY,
    name        TEXT        NOT NULL UNIQUE,
    description TEXT,
    created_by  INT         REFERENCES users(id) ON DELETE SET NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Channel Memberships ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS channel_members (
    user_id    INT         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    channel_id INT         NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
    joined_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, channel_id)
);

-- ── Messages ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS messages (
    id         SERIAL PRIMARY KEY,
    channel_id INT         NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
    user_id    INT         NOT NULL REFERENCES users(id) ON DELETE SET NULL,
    content    TEXT        NOT NULL,
    edited_at  TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_messages_channel_id ON messages(channel_id);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_channel_members_channel_id ON channel_members(channel_id);

-- ── Seed Data ─────────────────────────────────────────────────────────────────
INSERT INTO channels (name, description) VALUES
    ('general',   'General discussion for everyone'),
    ('tech',      'Programming, tools, and tech talk'),
    ('off-topic', 'Anything goes')
ON CONFLICT (name) DO NOTHING;
