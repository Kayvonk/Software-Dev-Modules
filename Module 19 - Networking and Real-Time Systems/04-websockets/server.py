# WebSocket Server
# =================
# WebSockets provide a persistent, bidirectional connection between client and server.
# Unlike HTTP (one request → one response → connection closed), a WebSocket stays open
# and either side can send messages at any time.
#
# Install: pip install websockets==12.0

import asyncio
import websockets
import json
from websockets.server import WebSocketServerProtocol

HOST = 'localhost'
PORT = 8765

# All currently connected clients — we broadcast to everyone in this set.
# This is an in-memory set; it lives only as long as the process runs.
CLIENTS: set[WebSocketServerProtocol] = set()

# Lock to protect CLIENTS from concurrent modification.
# asyncio is single-threaded so this is technically not needed here,
# but it's good practice when the set is modified in multiple coroutines.
clients_lock = asyncio.Lock()


async def broadcast(message: str, exclude: WebSocketServerProtocol | None = None):
    """
    Send a message to every connected client except the sender.
    If exclude is None, send to ALL clients including the sender.
    """
    async with clients_lock:
        # Take a snapshot of the set — it might change while we're iterating
        targets = set(CLIENTS)

    if not targets:
        return

    # Send to all targets concurrently (asyncio.gather runs them in parallel)
    tasks = [
        client.send(message)
        for client in targets
        if client is not exclude
    ]

    if tasks:
        # return_exceptions=True prevents one failed send from cancelling others.
        # A client might disconnect between us taking the snapshot and sending.
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Clean up clients that threw exceptions (they disconnected)
        for client, result in zip(
            [c for c in targets if c is not exclude], results
        ):
            if isinstance(result, Exception):
                async with clients_lock:
                    CLIENTS.discard(client)


async def handler(websocket: WebSocketServerProtocol):
    """
    Called once per connected client. Runs until that client disconnects.
    asyncio creates a new coroutine from this function for each connection.
    """
    client_id = id(websocket)  # unique integer identifier for this connection

    # Register the new client
    async with clients_lock:
        CLIENTS.add(websocket)

    client_count = len(CLIENTS)
    print(f"[+] Client {client_id} connected. Total clients: {client_count}")

    # Notify everyone (including the new client) that someone joined
    join_message = json.dumps({
        "type": "system",
        "text": f"Client {client_id} joined. {client_count} user(s) online."
    })
    await broadcast(join_message)

    try:
        # This loop runs as long as the client is connected.
        # websocket is an async iterator — each iteration awaits the next message.
        async for raw_message in websocket:
            print(f"[{client_id}] Received: {raw_message}")

            # Echo back to the sender
            echo = json.dumps({
                "type": "echo",
                "from": client_id,
                "text": raw_message
            })
            await websocket.send(echo)

            # Broadcast to all OTHER clients
            broadcast_msg = json.dumps({
                "type": "message",
                "from": client_id,
                "text": raw_message
            })
            await broadcast(broadcast_msg, exclude=websocket)

    except websockets.exceptions.ConnectionClosedOK:
        # Client disconnected cleanly (sent a close frame)
        pass
    except websockets.exceptions.ConnectionClosedError as e:
        # Client disconnected unexpectedly (network error, crash, etc.)
        print(f"[!] Client {client_id} connection error: {e}")
    finally:
        # Always clean up — remove client from the set regardless of how we got here
        async with clients_lock:
            CLIENTS.discard(websocket)

        print(f"[-] Client {client_id} disconnected. Total clients: {len(CLIENTS)}")

        # Notify remaining clients
        leave_message = json.dumps({
            "type": "system",
            "text": f"Client {client_id} left. {len(CLIENTS)} user(s) online."
        })
        await broadcast(leave_message)


async def main():
    print(f"[*] WebSocket server starting on ws://{HOST}:{PORT}")
    print("[*] Press Ctrl+C to stop\n")

    # websockets.serve() creates an async server that calls handler()
    # for every new WebSocket connection.
    async with websockets.serve(handler, HOST, PORT):
        # Keep the server running indefinitely
        await asyncio.Future()  # never resolves


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Server stopped.")


# Exercise:
# 1. Run this server and the client.py in two terminals.
#    Open a second client — observe that messages broadcast to both.
# 2. Add a message counter: server tracks how many messages have been exchanged
#    and includes the count in each broadcast.
# 3. Add a ping/pong keep-alive: every 30 seconds, send a JSON ping to all clients
#    and log which clients respond.
# 4. Add message types: clients send JSON like {"type": "chat", "text": "..."}
#    or {"type": "ping"} — handle each type differently.
# 5. Hard mode: add a username system. First message from each client sets their
#    username. Broadcast uses username instead of client_id.
