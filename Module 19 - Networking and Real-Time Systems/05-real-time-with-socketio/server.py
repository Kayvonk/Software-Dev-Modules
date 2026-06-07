# Real-Time Server with Socket.IO + FastAPI
# ==========================================
# Socket.IO adds rooms, namespaces, auto-reconnection, and fallback transports
# on top of WebSockets. It is the standard choice for real-time web apps.
#
# Install: pip install -r requirements.txt
# Run:     uvicorn server:socket_app --reload --port 8000

import socketio
import uvicorn
from fastapi import FastAPI

# AsyncServer: handles connections asynchronously (compatible with asyncio/ASGI)
# cors_allowed_origins='*': allows connections from any origin (tighten in production)
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')

# FastAPI handles regular HTTP routes (REST endpoints)
app = FastAPI()

# Wrap both into a single ASGI app:
# - Socket.IO connections go to sio
# - Regular HTTP requests go to app
socket_app = socketio.ASGIApp(sio, app)

# Track connected users: sid → username
# sid = "session ID" — a unique string Socket.IO assigns to each connection
connected_users: dict[str, str] = {}


# ===========================================================================
# Connection Lifecycle Events
# ===========================================================================

@sio.event
async def connect(sid: str, environ: dict):
    """
    Called automatically when a client establishes a Socket.IO connection.
    environ contains HTTP headers from the upgrade request.
    """
    print(f"[+] Client connected: {sid}")
    # Assign a default display name until the client registers a username
    connected_users[sid] = f"User-{sid[:6]}"
    await sio.emit('system', f"Welcome! You are {connected_users[sid]}.", to=sid)


@sio.event
async def disconnect(sid: str):
    """
    Called automatically when a client disconnects (graceful or unexpected).
    Socket.IO automatically removes the client from all rooms it was in.
    """
    username = connected_users.pop(sid, sid)
    print(f"[-] Client disconnected: {sid} ({username})")


# ===========================================================================
# User Registration
# ===========================================================================

@sio.event
async def set_username(sid: str, username: str):
    """
    Client sends their chosen display name.
    """
    # Basic validation — don't allow empty or very long names
    username = username.strip()[:32]
    if not username:
        await sio.emit('error', 'Username cannot be empty.', to=sid)
        return

    old_name = connected_users.get(sid, sid)
    connected_users[sid] = username
    print(f"[~] {sid} is now known as '{username}'")
    await sio.emit('system', f"Username set to '{username}'.", to=sid)
    # Broadcast to everyone else
    await sio.emit('system', f"'{old_name}' is now '{username}'.", skip_sid=sid)


# ===========================================================================
# Global Messaging
# ===========================================================================

@sio.event
async def message(sid: str, data: str):
    """
    Client sends a message to ALL connected clients.
    skip_sid=sid means the sender does not receive their own broadcast.
    """
    username = connected_users.get(sid, sid)
    print(f"[Global] {username}: {data}")

    # Emit to everyone EXCEPT the sender
    await sio.emit('message', {
        'from': username,
        'text': data,
        'type': 'global'
    }, skip_sid=sid)

    # Acknowledge to the sender that their message was received
    await sio.emit('message_sent', {'text': data}, to=sid)


# ===========================================================================
# Rooms — groups of clients that receive targeted messages
# ===========================================================================

@sio.event
async def join_room(sid: str, room: str):
    """
    Add this client to a named room.
    Rooms are automatically created when the first client joins
    and destroyed when the last client leaves.
    """
    username = connected_users.get(sid, sid)
    await sio.enter_room(sid, room)
    print(f"[Room:{room}] {username} joined")

    # Notify everyone in the room (including the new member)
    await sio.emit('system', f"{username} joined #{room}", room=room)


@sio.event
async def leave_room(sid: str, room: str):
    """
    Remove this client from a named room.
    """
    username = connected_users.get(sid, sid)
    await sio.leave_room(sid, room)
    print(f"[Room:{room}] {username} left")

    # Notify the room (the leaving member is no longer in it, so they won't get this)
    await sio.emit('system', f"{username} left #{room}", room=room)
    # Notify the leaving member themselves
    await sio.emit('system', f"You left #{room}", to=sid)


@sio.event
async def room_message(sid: str, data: dict):
    """
    Send a message to a specific room only.
    data = {"room": "general", "text": "Hello room!"}
    """
    room = data.get('room', '')
    text = data.get('text', '')
    username = connected_users.get(sid, sid)

    if not room or not text:
        await sio.emit('error', 'room and text are required.', to=sid)
        return

    print(f"[Room:{room}] {username}: {text}")

    # Emit to everyone in the room EXCEPT the sender
    await sio.emit('message', {
        'from': username,
        'text': text,
        'room': room,
        'type': 'room'
    }, room=room, skip_sid=sid)

    # Confirm to the sender
    await sio.emit('message_sent', {'text': text, 'room': room}, to=sid)


# ===========================================================================
# Typing Indicators
# ===========================================================================

@sio.event
async def typing_start(sid: str, data: dict):
    """
    Client started typing in a room. Broadcast to room members.
    data = {"room": "general"}
    """
    username = connected_users.get(sid, sid)
    room = data.get('room', '')
    if room:
        await sio.emit('typing', {'user': username, 'typing': True}, room=room, skip_sid=sid)


@sio.event
async def typing_stop(sid: str, data: dict):
    """
    Client stopped typing in a room.
    data = {"room": "general"}
    """
    username = connected_users.get(sid, sid)
    room = data.get('room', '')
    if room:
        await sio.emit('typing', {'user': username, 'typing': False}, room=room, skip_sid=sid)


# ===========================================================================
# REST endpoint on the FastAPI app (regular HTTP, not Socket.IO)
# ===========================================================================

@app.get("/status")
async def status():
    """HTTP endpoint showing server status — useful for health checks."""
    return {
        "connected_users": len(connected_users),
        "users": list(connected_users.values())
    }


# ===========================================================================
# Run directly (alternative to uvicorn CLI)
# ===========================================================================

if __name__ == '__main__':
    uvicorn.run("server:socket_app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Start the server and open index.html in two browser tabs.
#    Set different usernames in each tab and join the same room.
#    Send messages and observe real-time delivery.
# 2. Add a /rooms HTTP endpoint that lists all active rooms and their member counts.
#    Hint: sio.manager.rooms contains this info.
# 3. Add a private message event:
#    @sio.event async def private_message(sid, data):
#    data = {"to_username": "alice", "text": "Hey!"}
#    Look up the target's sid from connected_users and emit to=target_sid.
# 4. Add rate limiting: track the last message time per user and reject messages
#    sent less than 500ms apart.
# 5. Hard mode: add persistent message history. Store the last 50 messages per room
#    in a dict. When a user joins a room, emit the history to them.
