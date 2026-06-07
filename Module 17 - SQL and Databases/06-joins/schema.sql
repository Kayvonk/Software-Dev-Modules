-- schema.sql: Seed data for the joins lesson
-- Run schema.sql from lesson 03 first, then run this file
-- psql postgresql://chatuser:secret@localhost:5432/chatapp -f 06-joins/schema.sql

-- ── 3 Users ───────────────────────────────────────────────────────────────────
INSERT INTO users (id, username, email, password_hash, avatar_url, is_online) VALUES
    ('aaaaaaaa-0000-0000-0000-000000000001', 'alice', 'alice@example.com', '$2b$12$hash1',
     'https://cdn.example.com/alice.png', TRUE),
    ('aaaaaaaa-0000-0000-0000-000000000002', 'bob',   'bob@example.com',   '$2b$12$hash2',
     NULL, FALSE),
    ('aaaaaaaa-0000-0000-0000-000000000003', 'carol', 'carol@example.com', '$2b$12$hash3',
     'https://cdn.example.com/carol.png', TRUE)
ON CONFLICT (id) DO NOTHING;

-- ── 2 Servers ─────────────────────────────────────────────────────────────────
INSERT INTO servers (id, name, owner_id, description) VALUES
    ('bbbbbbbb-0000-0000-0000-000000000001', 'Rust Developers',
     'aaaaaaaa-0000-0000-0000-000000000001',
     'Community for Rust programming'),
    ('bbbbbbbb-0000-0000-0000-000000000002', 'Web Dev Hub',
     'aaaaaaaa-0000-0000-0000-000000000002',
     'Frontend and backend web development')
ON CONFLICT (id) DO NOTHING;

-- ── 4 Channels ────────────────────────────────────────────────────────────────
INSERT INTO channels (id, server_id, name, type, topic, position) VALUES
    ('cccccccc-0000-0000-0000-000000000001',
     'bbbbbbbb-0000-0000-0000-000000000001', 'general',      'text', 'General Rust discussion', 0),
    ('cccccccc-0000-0000-0000-000000000002',
     'bbbbbbbb-0000-0000-0000-000000000001', 'announcements','announcement', 'Official announcements', 1),
    ('cccccccc-0000-0000-0000-000000000003',
     'bbbbbbbb-0000-0000-0000-000000000002', 'general',      'text', 'General web dev chat', 0),
    ('cccccccc-0000-0000-0000-000000000004',
     'bbbbbbbb-0000-0000-0000-000000000002', 'js-framework',  'text', 'React, Vue, Svelte', 1)
ON CONFLICT (id) DO NOTHING;

-- ── 10 Messages ───────────────────────────────────────────────────────────────
INSERT INTO messages (id, channel_id, author_id, content, created_at) VALUES
    ('dddddddd-0000-0000-0000-000000000001',
     'cccccccc-0000-0000-0000-000000000001',
     'aaaaaaaa-0000-0000-0000-000000000001',
     'Welcome to the Rust Developers server!',
     NOW() - INTERVAL '10 days'),
    ('dddddddd-0000-0000-0000-000000000002',
     'cccccccc-0000-0000-0000-000000000001',
     'aaaaaaaa-0000-0000-0000-000000000002',
     'Thanks alice! Excited to learn Rust.',
     NOW() - INTERVAL '9 days'),
    ('dddddddd-0000-0000-0000-000000000003',
     'cccccccc-0000-0000-0000-000000000001',
     'aaaaaaaa-0000-0000-0000-000000000003',
     'Ownership and borrowing are mind-bending at first.',
     NOW() - INTERVAL '8 days'),
    ('dddddddd-0000-0000-0000-000000000004',
     'cccccccc-0000-0000-0000-000000000001',
     'aaaaaaaa-0000-0000-0000-000000000001',
     'It clicks after a week. Worth it for the safety guarantees!',
     NOW() - INTERVAL '7 days'),
    ('dddddddd-0000-0000-0000-000000000005',
     'cccccccc-0000-0000-0000-000000000002',
     'aaaaaaaa-0000-0000-0000-000000000001',
     'Rust 2.0 announced! Check the blog post.',
     NOW() - INTERVAL '5 days'),
    ('dddddddd-0000-0000-0000-000000000006',
     'cccccccc-0000-0000-0000-000000000003',
     'aaaaaaaa-0000-0000-0000-000000000002',
     'What is everyone using for state management in 2025?',
     NOW() - INTERVAL '4 days'),
    ('dddddddd-0000-0000-0000-000000000007',
     'cccccccc-0000-0000-0000-000000000003',
     'aaaaaaaa-0000-0000-0000-000000000003',
     'Zustand for global state, React Query for server state.',
     NOW() - INTERVAL '3 days'),
    ('dddddddd-0000-0000-0000-000000000008',
     'cccccccc-0000-0000-0000-000000000003',
     'aaaaaaaa-0000-0000-0000-000000000001',
     'Signal-based reactivity is the future. Try Solid.js!',
     NOW() - INTERVAL '2 days'),
    ('dddddddd-0000-0000-0000-000000000009',
     'cccccccc-0000-0000-0000-000000000004',
     'aaaaaaaa-0000-0000-0000-000000000002',
     'Vue 4 is looking really interesting.',
     NOW() - INTERVAL '1 day'),
    ('dddddddd-0000-0000-0000-000000000010',
     'cccccccc-0000-0000-0000-000000000004',
     'aaaaaaaa-0000-0000-0000-000000000003',
     'The composition API in Vue is much cleaner now.',
     NOW())
ON CONFLICT (id) DO NOTHING;

-- ── Server memberships ────────────────────────────────────────────────────────
INSERT INTO server_members (server_id, user_id, role) VALUES
    -- Rust Developers: alice (owner), bob (member), carol (admin)
    ('bbbbbbbb-0000-0000-0000-000000000001', 'aaaaaaaa-0000-0000-0000-000000000001', 'owner'),
    ('bbbbbbbb-0000-0000-0000-000000000001', 'aaaaaaaa-0000-0000-0000-000000000002', 'member'),
    ('bbbbbbbb-0000-0000-0000-000000000001', 'aaaaaaaa-0000-0000-0000-000000000003', 'admin'),
    -- Web Dev Hub: bob (owner), alice (member), carol (member)
    ('bbbbbbbb-0000-0000-0000-000000000002', 'aaaaaaaa-0000-0000-0000-000000000002', 'owner'),
    ('bbbbbbbb-0000-0000-0000-000000000002', 'aaaaaaaa-0000-0000-0000-000000000001', 'member'),
    ('bbbbbbbb-0000-0000-0000-000000000002', 'aaaaaaaa-0000-0000-0000-000000000003', 'member')
ON CONFLICT (server_id, user_id) DO NOTHING;
