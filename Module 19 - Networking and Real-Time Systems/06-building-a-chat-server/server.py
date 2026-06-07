# Complete Multi-Room Chat Server
# =================================
# Features:
# - Users register with a username on connect
# - Users can join/leave named rooms
# - Messages broadcast to room members only
# - Private messages (DMs) between users
# - Online user list per room
# - Typing indicators (typing_start / typing_stop)
# - Message history (last 50 messages in memory per room)
#
# Install: pip install python-socketio uvicorn[standard] fastapi
# Run:     uvicorn server:socket_app --reload --port 8000

import socketio
import uvicorn
from fastapi import FastAPI
from datetime import datetime, timezone
from collections import deque

# =========================================================================
# Server Setup
# =========================================================================

sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = FastAPI()
socket_app = socketio.ASGIApp(sio, app)

# =========================================================================
# In-Memory State
# =========================================================================
# NOTE: This state is local to one server process.
# If you run multiple server instances (for scaling), each has its own copy
# and state goes out of sync. The solution is Redis — it acts as a shared
# state store that all instances can read and write.
# You'll see this in the message queues and Redis lessons.

# sid → user info
# {sid: {"username": "alice", "rooms": {"general", "gaming"}}}
users: dict[str, dict] = {}

# username → sid (reverse lookup for DMs)
username_to_sid: dict[str, str] = {}

# room_name → set of sids in that room
rooms: dict[str, set[str]] = {}

# room_name → deque of last 50 messages (deque auto-drops old messages)
# deque(maxlen=50) is more efficient than a list for a bounded queue
message_history: dict[str, deque] = {}

MAX_HISTORY = 50


def get_user(sid: str) -> dict | None:
    return users.get(sid)


def get_username(sid: str) -> str:
    user = users.get(sid)
    return user['username'] if user else f"Unknown({sid[:6]})"


def add_to_history(room: str, message: dict):
    """Store a message in room history. deque auto-discards messages beyond maxlen."""
    if room not in message_history:
        message_history[room] = deque(maxlen=MAX_HISTORY)
    message_history[room].append(message)


def make_message(type_: str, from_: str, text: str, room: str = '') -> dict:
    """Build a standardized message object."""
    return {
        "type": type_,
        "from": from_,
        "text": text,
        "room": room,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# =========================================================================
# Connection Lifecycle
# =========================================================================

@sio.event
async def connect(sid: str, environ: dict):
    """Client connected — store placeholder until they register a username."""
    users[sid] = {"username": None, "rooms": set()}
    print(f"[+] Socket connected: {sid}")
    await sio.emit('connected', {
        "sid": sid,
        "message": "Connected! Please register a username with 'register'."
    }, to=sid)


@sio.event
async def disconnect(sid: str):
    """
    Client disconnected — clean up all their state.
    Socket.IO automatically removes them from all rooms,
    but we need to update our own tracking structures.
    """
    user = users.pop(sid, None)
    if not user:
        return

    username = user.get('username')
    if username:
        username_to_sid.pop(username, None)
        print(f"[-] {username} disconnected ({sid})")

        # Notify every room this user was in
        for room in user.get('rooms', set()):
            if room in rooms:
                rooms[room].discard(sid)

            leave_msg = make_message('system', 'server', f"{username} left the chat.", room)
            if room in message_history:
                add_to_history(room, leave_msg)

            await sio.emit('message', leave_msg, room=room)
            await sio.emit('room_users', {
                "room": room,
                "users": _get_room_user_list(room)
            }, room=room)
    else:
        print(f"[-] Unregistered socket disconnected: {sid}")


# =========================================================================
# User Registration
# =========================================================================

@sio.event
async def register(sid: str, data: dict):
    """
    Client chooses a username.
    data = {"username": "alice"}
    Must be called before any other chat actions.
    """
    username = str(data.get('username', '')).strip()[:32]

    if not username:
        await sio.emit('error', {"message": "Username cannot be empty."}, to=sid)
        return

    if not username.replace('_', '').replace('-', '').isalnum():
        await sio.emit('error', {
            "message": "Username can only contain letters, numbers, hyphens, and underscores."
        }, to=sid)
        return

    if username.lower() in ('server', 'system', 'admin'):
        await sio.emit('error', {"message": "That username is reserved."}, to=sid)
        return

    # Check if username is already taken by another connected user
    if username in username_to_sid and username_to_sid[username] != sid:
        await sio.emit('error', {"message": f"Username '{username}' is already taken."}, to=sid)
        return

    # If this socket already had a username, remove the old reverse mapping
    old_username = users[sid].get('username')
    if old_username:
        username_to_sid.pop(old_username, None)

    users[sid]['username'] = username
    username_to_sid[username] = sid

    print(f"[~] {sid} registered as '{username}'")

    await sio.emit('registered', {"username": username}, to=sid)
    await sio.emit('system', {"text": f"Welcome, {username}!"}, to=sid)


# =========================================================================
# Room Management
# =========================================================================

def _get_room_user_list(room: str) -> list[str]:
    """Return list of usernames currently in a room."""
    sids_in_room = rooms.get(room, set())
    return [
        get_username(s)
        for s in sids_in_room
        if get_username(s) != f"Unknown({s[:6]})"
    ]


@sio.event
async def join_room(sid: str, data: dict):
    """
    Join a named room. Creates the room if it doesn't exist.
    data = {"room": "general"}
    """
    user = get_user(sid)
    if not user or not user.get('username'):
        await sio.emit('error', {"message": "Register a username first."}, to=sid)
        return

    room = str(data.get('room', '')).strip().lower()[:32]
    if not room:
        await sio.emit('error', {"message": "Room name cannot be empty."}, to=sid)
        return

    username = user['username']

    # Join the Socket.IO room (handles broadcasting)
    await sio.enter_room(sid, room)

    # Update our tracking structures
    user['rooms'].add(room)
    if room not in rooms:
        rooms[room] = set()
    rooms[room].add(sid)

    print(f"[Room:{room}] {username} joined")

    # Send message history to the joining user
    history = list(message_history.get(room, []))
    await sio.emit('history', {"room": room, "messages": history}, to=sid)

    # Notify the room
    join_msg = make_message('system', 'server', f"{username} joined #{room}.", room)
    add_to_history(room, join_msg)
    await sio.emit('message', join_msg, room=room)

    # Send updated user list to everyone in the room
    await sio.emit('room_users', {
        "room": room,
        "users": _get_room_user_list(room)
    }, room=room)

    await sio.emit('joined_room', {"room": room}, to=sid)


@sio.event
async def leave_room(sid: str, data: dict):
    """
    Leave a named room.
    data = {"room": "general"}
    """
    user = get_user(sid)
    if not user:
        return

    room = str(data.get('room', '')).strip().lower()
    username = user.get('username', sid)

    await sio.leave_room(sid, room)
    user['rooms'].discard(room)
    if room in rooms:
        rooms[room].discard(sid)

    print(f"[Room:{room}] {username} left")

    leave_msg = make_message('system', 'server', f"{username} left #{room}.", room)
    add_to_history(room, leave_msg)
    await sio.emit('message', leave_msg, room=room)

    await sio.emit('room_users', {
        "room": room,
        "users": _get_room_user_list(room)
    }, room=room)

    await sio.emit('left_room', {"room": room}, to=sid)


# =========================================================================
# Room Messaging
# =========================================================================

@sio.event
async def room_message(sid: str, data: dict):
    """
    Send a message to everyone in a room.
    data = {"room": "general", "text": "Hello!"}
    """
    user = get_user(sid)
    if not user or not user.get('username'):
        await sio.emit('error', {"message": "Register a username first."}, to=sid)
        return

    room = str(data.get('room', '')).strip().lower()
    text = str(data.get('text', '')).strip()

    if not room or not text:
        await sio.emit('error', {"message": "Room and text are required."}, to=sid)
        return

    if len(text) > 2000:
        await sio.emit('error', {"message": "Message too long (max 2000 characters)."}, to=sid)
        return

    if room not in user['rooms']:
        await sio.emit('error', {"message": f"You are not in #{room}."}, to=sid)
        return

    username = user['username']
    msg = make_message('chat', username, text, room)
    add_to_history(room, msg)

    print(f"[Room:{room}] {username}: {text[:50]}")

    # Broadcast to room (skip_sid=sid so sender doesn't get a duplicate)
    await sio.emit('message', msg, room=room, skip_sid=sid)

    # Send delivery confirmation to the sender
    await sio.emit('message_sent', msg, to=sid)


# =========================================================================
# Private Messages (DMs)
# =========================================================================

@sio.event
async def direct_message(sid: str, data: dict):
    """
    Send a private message directly to another user.
    data = {"to": "alice", "text": "Hey, are you there?"}
    """
    user = get_user(sid)
    if not user or not user.get('username'):
        await sio.emit('error', {"message": "Register a username first."}, to=sid)
        return

    to_username = str(data.get('to', '')).strip()
    text = str(data.get('text', '')).strip()

    if not to_username or not text:
        await sio.emit('error', {"message": "Recipient and text are required."}, to=sid)
        return

    from_username = user['username']

    if to_username == from_username:
        await sio.emit('error', {"message": "You cannot DM yourself."}, to=sid)
        return

    # Look up the recipient's socket ID
    target_sid = username_to_sid.get(to_username)
    if not target_sid:
        await sio.emit('error', {"message": f"User '{to_username}' is not online."}, to=sid)
        return

    dm_msg = make_message('dm', from_username, text)
    dm_msg['to'] = to_username

    print(f"[DM] {from_username} → {to_username}: {text[:50]}")

    # Send to recipient
    await sio.emit('direct_message', dm_msg, to=target_sid)

    # Send confirmation to sender
    await sio.emit('dm_sent', dm_msg, to=sid)


# =========================================================================
# Typing Indicators
# =========================================================================

@sio.event
async def typing_start(sid: str, data: dict):
    """
    Notify room members that this user has started typing.
    data = {"room": "general"}
    """
    username = get_username(sid)
    room = str(data.get('room', '')).strip().lower()
    if room:
        await sio.emit('typing', {
            "user": username,
            "room": room,
            "typing": True
        }, room=room, skip_sid=sid)


@sio.event
async def typing_stop(sid: str, data: dict):
    """
    Notify room members that this user has stopped typing.
    data = {"room": "general"}
    """
    username = get_username(sid)
    room = str(data.get('room', '')).strip().lower()
    if room:
        await sio.emit('typing', {
            "user": username,
            "room": room,
            "typing": False
        }, room=room, skip_sid=sid)


# =========================================================================
# Online Users
# =========================================================================

@sio.event
async def get_online_users(sid: str, data: dict):
    """
    Return list of online users in a specific room (or all users if no room given).
    data = {"room": "general"} or {}
    """
    room = data.get('room', '').strip().lower() if data else ''

    if room:
        user_list = _get_room_user_list(room)
        await sio.emit('online_users', {"room": room, "users": user_list}, to=sid)
    else:
        all_users = [
            u['username']
            for u in users.values()
            if u.get('username')
        ]
        await sio.emit('online_users', {"room": "global", "users": all_users}, to=sid)


# =========================================================================
# REST endpoints
# =========================================================================

@app.get("/status")
async def status():
    return {
        "connected_users": len([u for u in users.values() if u.get('username')]),
        "active_rooms": list(rooms.keys()),
        "users": list(username_to_sid.keys())
    }


@app.get("/rooms/{room_name}/history")
async def get_history(room_name: str):
    history = list(message_history.get(room_name.lower(), []))
    return {"room": room_name, "messages": history, "count": len(history)}


# =========================================================================
# Run
# =========================================================================

if __name__ == '__main__':
    uvicorn.run("server:socket_app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Start the server and the CLI client. Register a username, join #general, send messages.
# 2. Open a second terminal with another client — send DMs between them.
# 3. Add a 'list_rooms' event that returns all active room names and their member counts.
# 4. Add message reactions: store a dict of {emoji: [usernames]} per message (use message ID).
# 5. Hard mode: add a "server announcement" REST endpoint:
#    POST /announce {"text": "Server restarting in 5 minutes"}
#    Broadcasts the message to ALL connected clients.
