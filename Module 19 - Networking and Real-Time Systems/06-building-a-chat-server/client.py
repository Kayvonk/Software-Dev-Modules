#!/usr/bin/env python3
# CLI Chat Client
# ================
# A terminal-based chat client for the multi-room chat server.
# Uses python-socketio's async client.
#
# Install: pip install "python-socketio[asyncio-client]" aiohttp
# Run:     python client.py

import asyncio
import socketio
import sys

SERVER_URL = "http://localhost:8000"

# Async Socket.IO client — compatible with asyncio
sio = socketio.AsyncClient()

# Track the current room so messages go to the right place
current_room: str | None = None


# =========================================================================
# Server event handlers
# =========================================================================

@sio.event
async def connect():
    print("[+] Connected to server.")
    print("[*] Type your username to register, then use commands below.\n")


@sio.event
async def disconnect():
    print("\n[-] Disconnected from server.")


@sio.event
async def connected(data):
    print(f"[Server] {data.get('message', '')}")


@sio.event
async def registered(data):
    print(f"[+] Registered as '{data['username']}'")
    print_help()


@sio.event
async def joined_room(data):
    global current_room
    current_room = data['room']
    print(f"[+] Joined #{current_room}  (now your active room)")


@sio.event
async def left_room(data):
    global current_room
    room = data['room']
    print(f"[-] Left #{room}")
    if current_room == room:
        current_room = None
        print("[*] You are not in any room. Use /join <room> to join one.")


@sio.event
async def message(data):
    """Receives room messages (chat, system)."""
    msg_type = data.get('type', 'chat')
    room = data.get('room', '')
    room_prefix = f"[#{room}] " if room else ""

    if msg_type == 'system':
        print(f"  {room_prefix}*** {data.get('text', '')}")
    else:
        print(f"  {room_prefix}<{data.get('from', '?')}> {data.get('text', '')}")


@sio.event
async def message_sent(data):
    """Confirmation that our room message was delivered."""
    room = data.get('room', '')
    print(f"  [#{room}] <You> {data.get('text', '')}")


@sio.event
async def direct_message(data):
    """Incoming DM from another user."""
    print(f"\n  [DM from {data.get('from', '?')}] {data.get('text', '')}")


@sio.event
async def dm_sent(data):
    """Confirmation that our DM was delivered."""
    print(f"  [DM to {data.get('to', '?')}] {data.get('text', '')}")


@sio.event
async def history(data):
    """Room message history sent when joining."""
    room = data.get('room', '')
    messages = data.get('messages', [])
    if messages:
        print(f"  [#{room} history — last {len(messages)} messages]")
        for msg in messages:
            msg_type = msg.get('type', 'chat')
            if msg_type == 'system':
                print(f"  *** {msg.get('text', '')}")
            else:
                print(f"  <{msg.get('from', '?')}> {msg.get('text', '')}")
        print(f"  [End of history]")
    else:
        print(f"  [#{room}] No previous messages.")


@sio.event
async def room_users(data):
    """Updated list of users in a room."""
    room = data.get('room', '')
    users = data.get('users', [])
    print(f"  [#{room} members] {', '.join(users) or '(empty)'}")


@sio.event
async def online_users(data):
    users = data.get('users', [])
    room = data.get('room', 'global')
    print(f"  [Online in {room}] {', '.join(users) or '(none)'}")


@sio.event
async def typing(data):
    """Another user's typing indicator."""
    if data.get('typing'):
        print(f"  ... {data.get('user', '?')} is typing in #{data.get('room', '?')}")


@sio.event
async def system(data):
    if isinstance(data, dict):
        print(f"  [System] {data.get('text', data)}")
    else:
        print(f"  [System] {data}")


@sio.event
async def error(data):
    if isinstance(data, dict):
        print(f"  [!] Error: {data.get('message', data)}")
    else:
        print(f"  [!] Error: {data}")


# =========================================================================
# Command parser
# =========================================================================

def print_help():
    print("""
Commands:
  /join <room>           — join a chat room
  /leave                 — leave the current room
  /leave <room>          — leave a specific room
  /dm <username> <msg>   — send a private message
  /users                 — list online users in current room
  /who                   — list all online users
  /help                  — show this help
  /quit                  — disconnect and exit

Just type and press Enter to send a message to your current room.
""")


async def handle_input(line: str):
    """Process one line of user input."""
    global current_room
    line = line.strip()

    if not line:
        return

    if line.startswith('/'):
        parts = line.split(' ', 2)
        cmd = parts[0].lower()

        if cmd == '/help':
            print_help()

        elif cmd == '/join':
            if len(parts) < 2:
                print("  Usage: /join <room>")
                return
            room = parts[1].lower()
            await sio.emit('join_room', {'room': room})

        elif cmd == '/leave':
            room = parts[1].lower() if len(parts) > 1 else current_room
            if not room:
                print("  You are not in any room.")
                return
            await sio.emit('leave_room', {'room': room})

        elif cmd == '/dm':
            if len(parts) < 3:
                print("  Usage: /dm <username> <message>")
                return
            to_user = parts[1]
            text = parts[2]
            await sio.emit('direct_message', {'to': to_user, 'text': text})

        elif cmd == '/users':
            if current_room:
                await sio.emit('get_online_users', {'room': current_room})
            else:
                print("  You are not in any room. Use /who for all online users.")

        elif cmd == '/who':
            await sio.emit('get_online_users', {})

        elif cmd in ('/quit', '/exit', '/q'):
            print("[*] Disconnecting...")
            await sio.disconnect()
            sys.exit(0)

        else:
            print(f"  Unknown command: {cmd}. Type /help for commands.")

    else:
        # Regular message — send to current room
        if not current_room:
            print("  [!] You are not in a room. Use /join <room> first.")
            return
        await sio.emit('typing_stop', {'room': current_room})
        await sio.emit('room_message', {'room': current_room, 'text': line})


# =========================================================================
# Main
# =========================================================================

async def main():
    print(f"[*] Connecting to {SERVER_URL}...")

    try:
        await sio.connect(SERVER_URL)
    except Exception as e:
        print(f"[!] Could not connect: {e}")
        print("[!] Make sure the server is running: uvicorn server:socket_app --port 8000")
        sys.exit(1)

    # Prompt for username immediately
    print("Enter your username: ", end='', flush=True)
    try:
        username = await asyncio.get_event_loop().run_in_executor(None, input)
        await sio.emit('register', {'username': username.strip()})
    except (EOFError, KeyboardInterrupt):
        await sio.disconnect()
        return

    # Main input loop
    loop = asyncio.get_event_loop()
    print(">>> ", end='', flush=True)

    while sio.connected:
        try:
            # run_in_executor runs blocking input() without blocking the event loop
            line = await loop.run_in_executor(None, input)
            if sio.connected:
                await handle_input(line)
                if sio.connected:
                    print(">>> ", end='', flush=True)
        except (EOFError, KeyboardInterrupt):
            print("\n[*] Disconnecting...")
            if sio.connected:
                await sio.disconnect()
            break
        except Exception as e:
            print(f"[!] Unexpected error: {e}")
            break


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Exiting.")


# Exercise:
# 1. Start the server, start two instances of this client.
#    Register different usernames, join the same room, and chat.
# 2. Test DMs: /dm <other_username> Hello there!
# 3. Test history: disconnect and reconnect — you should see the last 50 messages
#    when you rejoin a room.
# 4. Add a /rooms command that calls a new server event listing all active rooms.
# 5. Hard mode: add message editing. Client sends "/edit <message_id> <new_text>".
#    Server updates the stored message and broadcasts the edit to the room.
