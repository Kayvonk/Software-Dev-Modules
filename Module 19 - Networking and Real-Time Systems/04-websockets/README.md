# WebSockets

## What You'll Learn
- What WebSockets are and how they differ from HTTP
- The HTTP → WebSocket upgrade handshake
- How to build a WebSocket server that broadcasts to multiple clients
- Why Discord uses WebSockets for real-time events
- The difference between `ws://` and `wss://`

---

## Explanation

### HTTP vs WebSockets

HTTP is a request/response protocol. Every interaction follows the same pattern:

```
Client                    Server
  |                          |
  |-- GET /messages -------->|
  |<- 200 OK + JSON body ----|
  |                          |  (connection closes or idles)
  |-- GET /messages -------->|  (client polls again 1 second later)
  |<- 200 OK + JSON body ----|
```

This works, but it is wasteful. If nothing has changed, you're making unnecessary requests. If you want truly real-time updates (sub-100ms), polling is too slow and too expensive.

**WebSockets solve this by keeping the connection open:**

```
Client                    Server
  |                          |
  |-- WS Handshake --------->|
  |<- 101 Switching Protocols|
  |                          |
  |  [connection stays open] |
  |                          |
  |<-- "New message!" -------|  server pushes whenever needed
  |<-- "User joined" --------|
  |-- "Hello" -------------->|  client sends whenever needed
  |<-- "Hello (echoed)" -----|
  |                          |
  |  [stays open forever]    |
```

Either side can send a message at any time. This is **full-duplex, persistent** communication.

---

### The Upgrade Handshake

A WebSocket connection starts as a regular HTTP request. The client sends special headers asking to "upgrade" to the WebSocket protocol:

```
Client → Server (HTTP request):
GET /ws HTTP/1.1
Host: localhost:8765
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13

Server → Client (HTTP response):
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

After this exchange, the TCP connection stays open but both sides switch from HTTP text format to the WebSocket binary frame format. The `websockets` library handles all of this automatically.

---

### Why Discord Uses WebSockets

Discord's Gateway API uses WebSockets to push events to every client in real time:

```
Discord Server                    Your Discord Client
      |                                    |
      |-- {"t": "MESSAGE_CREATE", ...} --->|  new message in a channel
      |-- {"t": "PRESENCE_UPDATE", ...} -->|  friend came online
      |-- {"t": "VOICE_STATE_UPDATE",...} ->|  someone joined voice
      |-- {"t": "TYPING_START", ...} ----->|  someone is typing
```

Without WebSockets, Discord clients would have to poll for updates — sending thousands of requests per second across millions of users. With WebSockets, the server pushes events only when something happens.

Discord uses one WebSocket connection per client for all text/presence events. Voice and video use UDP (lower latency, acceptable loss).

---

### ws:// vs wss://

| Scheme | Meaning                             |
|--------|-------------------------------------|
| `ws://`  | WebSocket over plain TCP — unencrypted |
| `wss://` | WebSocket over TLS — encrypted      |

`wss://` is the WebSocket equivalent of HTTPS. Always use `wss://` in production. Just like HTTP vs HTTPS, `ws://` exposes all messages to anyone on the network.

---

### Async I/O for Many Connections

The server uses `asyncio` instead of threads. With threads, one thread per client means hundreds of threads for hundreds of clients — expensive. With `asyncio`, one event loop handles thousands of connections on a single thread by switching between coroutines at `await` points.

```
Event Loop (single thread)
    |
    +-- await websocket.recv()   <- suspended, waiting for data from client A
    |
    +-- await websocket.recv()   <- suspended, waiting for data from client B
    |
    +-- await asyncio.sleep(30)  <- suspended during keepalive timer
    |
    [when any await completes, that coroutine runs until its next await]
```

This model is why modern Python web servers (FastAPI, Starlette) use `async def` — it allows massive concurrency with low overhead.

---

## Key Concepts

```python
# Server: handle one connection
async def handler(websocket):
    async for message in websocket:   # receive messages
        await websocket.send(message) # send back

# Server: broadcast to all clients
CLIENTS = set()
async def broadcast(msg):
    await asyncio.gather(*[c.send(msg) for c in CLIENTS])

# Client: connect and communicate
async with websockets.connect("ws://localhost:8765") as ws:
    await ws.send("hello")
    response = await ws.recv()

# Run concurrently: send AND receive at the same time
await asyncio.gather(receive_loop(ws), send_loop(ws))
```

---

## Try It

```bash
# Install the library
pip install websockets==12.0

# Terminal 1: start the server
python server.py

# Terminal 2: start a client
python client.py

# Terminal 3: start a second client
python client.py
# Messages from client 2 should appear in client 3's terminal and vice versa

# Test with a browser (open browser console, paste this):
# let ws = new WebSocket("ws://localhost:8765");
# ws.onmessage = (e) => console.log("Received:", e.data);
# ws.send("Hello from browser!");
```

---

## Summary

WebSockets transform a one-request-one-response protocol (HTTP) into a persistent bidirectional channel. The connection starts as HTTP and upgrades to WebSocket via the `101 Switching Protocols` handshake. After that, either side can send messages instantly without the overhead of new connections or headers.

This is the foundation of every real-time feature: chat messages, live notifications, typing indicators, presence updates, collaborative editing, and live dashboards. The Socket.IO lesson builds on this by adding rooms, namespaces, and automatic reconnection.
