# Building a Chat Server

## What You'll Learn
- How to build a complete multi-room chat server from the primitives in the previous lessons
- How to track server state in memory (users, rooms, message history)
- Why in-memory state doesn't scale and how Redis solves that
- How every Discord feature maps to a specific server-side pattern

---

## Explanation

### Every Discord Feature Has a Primitive

This chat server implements the core mechanics that Discord uses. The mapping is direct:

| Discord Feature          | Chat Server Primitive                                      |
|--------------------------|------------------------------------------------------------|
| Server (guild)           | One instance of this server                                |
| Text channel             | A Socket.IO room                                           |
| Direct message           | `sio.emit(..., to=target_sid)` — targeted emit             |
| Online presence          | `users` dict (connected = online, disconnected = offline)  |
| Typing indicator         | `typing_start` / `typing_stop` events                      |
| Message history          | `message_history` dict with `deque(maxlen=50)`             |
| User roles/permissions   | Would be stored in the `users[sid]` dict                   |
| Pinned messages          | Would be a separate list per room                          |

Understanding these primitives means you can reason about how Discord's backend is structured — even though Discord's actual system is massively more complex, it is built from the same building blocks.

---

### How State Is Tracked

The server keeps three key data structures in memory:

```python
# Who is connected and what rooms they are in
users: dict[str, dict] = {
    "abc123": {"username": "alice", "rooms": {"general", "gaming"}},
    "def456": {"username": "bob",   "rooms": {"general"}}
}

# Reverse lookup: username → socket ID (for DMs)
username_to_sid: dict[str, str] = {
    "alice": "abc123",
    "bob":   "def456"
}

# Who is in each room (for user lists)
rooms: dict[str, set[str]] = {
    "general": {"abc123", "def456"},
    "gaming":  {"abc123"}
}

# Last 50 messages per room
message_history: dict[str, deque] = {
    "general": deque([msg1, msg2, ...], maxlen=50)
}
```

Every event handler reads and updates these structures. The `deque(maxlen=50)` is a smart choice for message history — when a 51st message is added, the oldest is automatically discarded. No cleanup code needed.

---

### Why In-Memory State Doesn't Scale

This server works perfectly for one process. But what happens when you need to handle 10,000 concurrent users?

You run multiple server instances:

```
Load Balancer
     |
     +--- Server Instance 1 (users: alice, bob)
     +--- Server Instance 2 (users: carol, dave)
     +--- Server Instance 3 (users: eve, frank)
```

Now alice (on Instance 1) sends a message to the "general" room. Instance 1 broadcasts to its connected users. But carol and dave (on Instance 2) never receive it — they're on a different instance with a different `users` dict.

**The solution: Redis as shared state.**

```
Server 1        Server 2        Server 3
    |               |               |
    +---------------+---------------+
                    |
                  Redis
         (shared state store)
         users, rooms, history
```

Every instance reads and writes state to Redis instead of local dicts. When alice sends a message, Instance 1 publishes it to a Redis channel. Instances 2 and 3 subscribe to that channel and forward the message to their connected clients.

Socket.IO has built-in support for this via `socketio.AsyncRedisManager`. You would see that in a production deployment.

---

### The Message Flow

When a user sends a room message, here is what happens:

```
Client (alice)                Server                     Room members
     |                           |                            |
     |-- room_message ---------->|                            |
     |   {room:"general",        |                            |
     |    text:"Hello!"}         |                            |
     |                           |-- validate user in room    |
     |                           |-- add to history deque     |
     |                           |-- emit 'message' to room ->|  (bob, carol, dave)
     |<-- message_sent -----------|  (confirmation to alice)  |
```

The sender does NOT receive their own broadcast (`skip_sid=sid`). Instead they get a `message_sent` confirmation event. This is the same pattern Discord uses — your own messages don't come back through the broadcast channel.

---

### DM Implementation

Private messages work by looking up the target's socket ID in `username_to_sid`:

```python
target_sid = username_to_sid.get(to_username)
await sio.emit('direct_message', dm_msg, to=target_sid)
```

This sends the message directly to one connection. No room involved. This is efficient because Socket.IO doesn't need to filter out other connections — it sends to exactly one socket.

---

## Key Concepts

```
Room = group of socket IDs that receive the same broadcasts
DM   = emit to a specific socket ID (to=sid)
History = deque(maxlen=50) — bounded, auto-discards oldest

Disconnect cleanup:
  - Remove from users dict
  - Remove from username_to_sid
  - Remove from all room sets
  - Notify all rooms the user was in

State tracking dicts:
  users[sid] = {username, rooms}
  username_to_sid[username] = sid
  rooms[room_name] = set of sids
  message_history[room] = deque of message dicts
```

---

## Try It

```bash
# Install dependencies
pip install "python-socketio[asyncio-client]" aiohttp uvicorn fastapi

# Terminal 1: start the server
uvicorn server:socket_app --reload --port 8000

# Terminal 2: start client A
python client.py
# Register: alice
# Join: /join general
# Send: Hello everyone!

# Terminal 3: start client B
python client.py
# Register: bob
# Join: /join general
# You should see alice's message in history
# DM: /dm alice Hey! Only alice sees this.

# Check server status via REST
curl http://localhost:8000/status
curl http://localhost:8000/rooms/general/history
```

---

## Summary

This chat server is the foundation of the Discord capstone project. Every feature — rooms, DMs, typing indicators, history — is implemented with a handful of event handlers and three dictionaries.

The key limitation is in-memory state: it only works in a single process. Scaling to multiple instances requires extracting state into Redis. This is the introduction to message queues and distributed systems — which is exactly what the next lesson covers.
