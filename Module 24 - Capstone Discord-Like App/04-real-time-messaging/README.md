# Capstone Lesson 04 — Real-Time Messaging

## What You'll Build
The WebSocket layer that broadcasts messages to all connected clients in a channel instantly.

---

## How It Works

```
Client connects: WS /ws?token=eyJ...
        ↓
Server validates JWT
        ↓
Client is added to ConnectionManager
        ↓
Client sends: {"type": "join", "channel_id": 1}
        ↓
Client sends: {"type": "message", "channel_id": 1, "content": "Hello!"}
        ↓
Server saves message to DB
        ↓
Server broadcasts to ALL clients in channel 1:
  {"type": "new_message", "id": 42, "username": "alice", "content": "Hello!", ...}
```

---

## WebSocket Protocol

### Client → Server Messages

```json
// Join a channel
{"type": "join", "channel_id": 1}

// Leave a channel
{"type": "leave", "channel_id": 1}

// Send a message
{"type": "message", "channel_id": 1, "content": "Hello everyone!"}
```

### Server → Client Messages

```json
// A new message was posted
{"type": "new_message", "id": 42, "channel_id": 1,
 "username": "alice", "content": "Hello everyone!", "created_at": "2024-01-15T10:23:45Z"}

// A user joined the channel
{"type": "user_joined", "channel_id": 1, "username": "bob"}

// Error
{"type": "error", "message": "Channel not found"}
```

---

## Running

```bash
cd server/
pip install -r requirements.txt
uvicorn main:app --reload
```

Connect with wscat:
```bash
npm install -g wscat

TOKEN="your-jwt-token"
wscat -c "ws://localhost:8000/ws?token=$TOKEN"

# Then type JSON messages:
{"type": "join", "channel_id": 1}
{"type": "message", "channel_id": 1, "content": "Hello!"}
```

---

## Expected Output

```
Connected to ws://localhost:8000/ws?token=...
< {"type": "connected", "username": "alice"}
> {"type": "join", "channel_id": 1}
< {"type": "user_joined", "channel_id": 1, "username": "alice"}
> {"type": "message", "channel_id": 1, "content": "Hello!"}
< {"type": "new_message", "id": 1, "channel_id": 1, "username": "alice", "content": "Hello!"}
```
