# WebSocket Client
# =================
# Connects to the WebSocket server, sends a message every 2 seconds,
# and prints any messages received from the server.
#
# Install: pip install websockets==12.0

import asyncio
import websockets
import json
import time

SERVER_URL = "ws://localhost:8765"


async def receive_messages(websocket):
    """
    Background coroutine: continuously receive and print messages from the server.
    Runs concurrently with send_messages() via asyncio.gather().
    """
    async for raw_message in websocket:
        try:
            msg = json.loads(raw_message)
            msg_type = msg.get("type", "unknown")

            if msg_type == "echo":
                print(f"  [Echo from server] {msg.get('text', '')}")
            elif msg_type == "message":
                print(f"  [Broadcast from {msg.get('from', '?')}] {msg.get('text', '')}")
            elif msg_type == "system":
                print(f"  [System] {msg.get('text', '')}")
            else:
                print(f"  [Server] {raw_message}")

        except json.JSONDecodeError:
            # Server sent non-JSON — just print it raw
            print(f"  [Server] {raw_message}")


async def send_messages(websocket):
    """
    Main coroutine: send a message to the server every 2 seconds.
    Stops automatically when the connection closes.
    """
    count = 0
    while True:
        count += 1
        message = f"Hello from client — message #{count} at {time.strftime('%H:%M:%S')}"
        print(f"[Sending] {message}")

        try:
            await websocket.send(message)
        except websockets.exceptions.ConnectionClosed:
            print("[!] Connection closed — stopping sender.")
            break

        # Wait 2 seconds before sending the next message.
        # asyncio.sleep() yields control back to the event loop during the wait,
        # allowing receive_messages() to run and print incoming messages.
        await asyncio.sleep(2)


async def main():
    print(f"[*] Connecting to {SERVER_URL}...")
    print("[*] Press Ctrl+C to disconnect.\n")

    try:
        # websockets.connect() performs the WebSocket upgrade handshake.
        # It starts as an HTTP GET with special headers, and the server
        # responds with 101 Switching Protocols.
        async with websockets.connect(SERVER_URL) as websocket:
            print(f"[+] Connected!\n")

            # Run both coroutines concurrently:
            # - receive_messages: listen and print anything the server sends
            # - send_messages: send a message every 2 seconds
            #
            # asyncio.gather() runs them "simultaneously" on one thread.
            # Each coroutine yields at await points, allowing the other to run.
            await asyncio.gather(
                receive_messages(websocket),
                send_messages(websocket),
            )

    except ConnectionRefusedError:
        print(f"[!] Could not connect to {SERVER_URL}")
        print("[!] Make sure the server is running: python server.py")
    except websockets.exceptions.ConnectionClosedOK:
        print("[*] Connection closed cleanly.")
    except KeyboardInterrupt:
        print("\n[*] Disconnecting...")


if __name__ == '__main__':
    asyncio.run(main())


# Exercise:
# 1. Start server.py in one terminal and this client in another.
#    Start a SECOND client — you should see broadcasts from client 1 appear in client 2.
# 2. Modify this client to send a JSON object instead of a plain string:
#    {"type": "chat", "text": "Hello!", "timestamp": time.time()}
# 3. Change the send interval from 2 seconds to a user-configurable value via command line:
#    python client.py --interval 5
# 4. Add interactive mode: instead of auto-sending, let the user type messages.
#    You'll need receive_messages() running in a separate task while input() blocks.
# 5. Hard mode: add reconnect logic. If the connection drops, wait 3 seconds and try again.
#    Use a retry loop with exponential backoff.
