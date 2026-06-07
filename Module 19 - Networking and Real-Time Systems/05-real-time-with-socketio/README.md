# Real-Time with Socket.IO

## What You'll Learn
- What Socket.IO adds on top of raw WebSockets
- How rooms and namespaces work
- How to build a real-time web interface with no build tools
- How to run a combined FastAPI + Socket.IO server with uvicorn

---

## Explanation

### Why Socket.IO Instead of Raw WebSockets?

Raw WebSockets (lesson 04) give you a persistent bidirectional connection, but they are low-level. You get bytes in and bytes out. Everything else — rooms, reconnection, event names, fallback transport — you have to build yourself.

Socket.IO is a library that wraps WebSockets and adds:

| Feature              | Raw WebSocket | Socket.IO |
|----------------------|---------------|-----------|
| Named events         | No            | Yes — `socket.emit('join_room', data)` |
| Rooms                | No            | Yes — `sio.enter_room(sid, 'general')` |
| Namespaces           | No            | Yes — partition a server into `/chat`, `/admin` |
| Auto-reconnection    | No            | Yes — built in, with exponential backoff |
| Fallback transport   | No            | Yes — falls back to HTTP long-polling if WebSocket fails |
| Acknowledgements     | No            | Yes — callback when server receives an event |
| Broadcasting         | Manual        | `sio.emit(..., skip_sid=sid)` |

For most real-time applications, Socket.IO is the right tool.

---

### How Rooms Work

A **room** is a named group of connections. When you emit to a room, only the clients in that room receive the message.

```
Room: "general"          Room: "gaming"
  +----------+             +----------+
  | Alice    |             | Carol    |
  | Bob      |             | Dave     |
  +----------+             +----------+

socket.emit('message', data, room='general')
→ Alice and Bob receive it. Carol and Dave do not.

socket.emit('message', data, room='gaming')
→ Carol and Dave receive it. Alice and Bob do not.
```

Rooms are created automatically when the first user joins and destroyed automatically when the last user leaves. No management needed.

```python
# Join a room
await sio.enter_room(sid, 'general')

# Leave a room
await sio.leave_room(sid, 'general')

# Emit to everyone in a room
await sio.emit('event', data, room='general')

# Emit to everyone in a room EXCEPT the sender
await sio.emit('event', data, room='general', skip_sid=sid)

# Emit to a specific client only
await sio.emit('event', data, to=sid)
```

---

### Event-Driven Architecture

Socket.IO uses named events instead of raw messages. Both the server and client define handlers for specific event names.

```
Client emits:           Server handler called:
'message'          →    @sio.event async def message(sid, data)
'join_room'        →    @sio.event async def join_room(sid, room)
'typing_start'     →    @sio.event async def typing_start(sid, data)
'disconnect'       →    @sio.event async def disconnect(sid)

Server emits:           Client handler called:
'message'          →    socket.on('message', (data) => ...)
'system'           →    socket.on('system', (text) => ...)
'typing'           →    socket.on('typing', (data) => ...)
```

This makes the code readable — each feature is one event pair.

---

### Running with uvicorn

FastAPI and Socket.IO both implement the ASGI interface. `socketio.ASGIApp` wraps them together into one ASGI application. `uvicorn` is the ASGI server that runs it.

```bash
# --reload: restart the server when source files change (development only)
uvicorn server:socket_app --reload --port 8000
```

The server handles:
- `ws://localhost:8000/socket.io/` — WebSocket connections from Socket.IO clients
- `http://localhost:8000/status` — Regular HTTP REST endpoint from FastAPI
- Everything else — routed by FastAPI

---

## Key Concepts

```python
# Server setup
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = FastAPI()
socket_app = socketio.ASGIApp(sio, app)

# Event handlers (server-side)
@sio.event
async def connect(sid, environ): ...      # client connected

@sio.event
async def disconnect(sid): ...            # client disconnected

@sio.event
async def my_event(sid, data): ...        # client emitted 'my_event'

# Emitting from server
await sio.emit('event_name', data)                    # to everyone
await sio.emit('event_name', data, to=sid)            # to one client
await sio.emit('event_name', data, room='general')    # to a room
await sio.emit('event_name', data, skip_sid=sid)      # to everyone except sender

# Rooms
await sio.enter_room(sid, 'room_name')
await sio.leave_room(sid, 'room_name')
```

```javascript
// Client setup (browser)
const socket = io('http://localhost:8000');

// Listening for events
socket.on('connect', () => console.log('Connected'));
socket.on('message', (data) => console.log(data));

// Sending events
socket.emit('join_room', 'general');
socket.emit('message', 'Hello!');
socket.emit('room_message', { room: 'general', text: 'Hello room!' });
```

---

## Try It

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn server:socket_app --reload --port 8000

# Open index.html in two browser tabs (not via file://, open from disk directly or use a local server)
# - Set different usernames in each tab
# - Join the same room in both tabs
# - Send messages — they should appear in real time in the other tab
# - Watch typing indicators appear

# Check server status (REST endpoint)
curl http://localhost:8000/status
```

---

## Summary

Socket.IO is the practical choice for real-time web applications. It gives you named events, rooms, auto-reconnection, and a browser client library — all the primitives you need to build chat, notifications, collaborative editing, and live dashboards.

The server.py in this lesson is the direct ancestor of the Discord capstone server. Every Discord feature maps to Socket.IO primitives: channels = rooms, DMs = targeted emits, typing indicators = events, online presence = connection tracking.
