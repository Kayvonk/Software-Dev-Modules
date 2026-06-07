# TCP Sockets in Python

## What You'll Learn
- What a socket is and how it maps to a TCP connection
- How to build a server that handles multiple clients simultaneously using threads
- How to build a client that sends and receives data concurrently
- Why every networking abstraction (HTTP, databases, WebSockets) is built on sockets

---

## Explanation

### Sockets Are the Foundation of All Networking

A **socket** is the operating system's abstraction for one end of a network connection. It is a file-like object you read from and write to — the OS handles everything below that (routing, retransmission, congestion control).

```
Your Code (Python)
    |
    |  sock.send(data)  /  sock.recv(1024)
    v
Socket API (OS layer)
    |
    |  TCP: ensures reliable, ordered delivery
    v
IP Layer
    |
    |  Routes packets across networks
    v
Physical Network (Ethernet / Wi-Fi / Fiber)
```

When you use:
- `requests.get("https://api.example.com")` — a socket is created internally
- `psycopg2.connect(...)` — a socket connects to PostgreSQL on port 5432
- `redis.Redis(host='localhost')` — a socket connects to Redis on port 6379
- `websockets.connect(...)` — a socket upgraded to the WebSocket protocol

**All of it is sockets.** Frameworks just hide the details.

---

### How the Echo Server Works

```
Server starts
    |
    v
server.bind(HOST, PORT)   -- claims the port
    |
    v
server.listen()           -- enters passive mode, waiting for connections
    |
    v
+-- server.accept() <-- blocks here until a client connects
|       |
|       v
|   conn, addr = ...    -- new socket for THIS client
|       |
|       v
|   Thread(handle_client) -- each client gets its own thread
|       |
+-------+               -- loop back and accept the NEXT client
```

The key insight: `server.accept()` returns a **new socket** for each client connection. The original server socket keeps listening. This is why one server can handle many clients — each client gets its own dedicated socket and thread.

---

### The Threading Model

```
Main Thread                  Thread 1 (Client A)    Thread 2 (Client B)
     |                              |                       |
  accept() -------creates------> handle_client()          |
     |                              |                       |
  accept() -------creates------------------------------> handle_client()
     |                              |                       |
  accept()                       recv()                  recv()
  (waiting)                      sendall()               sendall()
                                   ...                     ...
```

Each thread blocks on `recv()` independently. The OS schedules them to run when data arrives. This is simple but has a limit — thousands of threads become expensive. Real production servers use async I/O (`asyncio`) instead, which handles thousands of connections in a single thread. You will see that pattern in the WebSocket lesson.

---

## Key Concepts

```python
# Server-side socket lifecycle:
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('127.0.0.1', 9000))   # claim the port
server.listen()                     # start accepting
conn, addr = server.accept()        # wait for a client
data = conn.recv(1024)              # read data (blocks)
conn.sendall(data)                  # send data

# Client-side socket lifecycle:
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(('127.0.0.1', 9000))   # TCP handshake
sock.sendall(b"Hello!")              # send bytes
response = sock.recv(1024)           # read response
sock.close()                         # close connection
```

```
AF_INET     = IPv4 (use AF_INET6 for IPv6)
SOCK_STREAM = TCP (reliable stream)
SOCK_DGRAM  = UDP (unreliable datagrams)

recv(n)    = read UP TO n bytes (may return fewer)
sendall(b) = send ALL bytes (loops internally)
```

---

## Try It

```bash
# Terminal 1 — start the server
python server.py

# Terminal 2 — start a client
python client.py

# Terminal 3 — start a second client simultaneously
python client.py

# Alternative: connect with telnet (proves it's plain TCP, no Python magic)
telnet 127.0.0.1 9000
```

You should see:
- Each client's messages echoed back
- Both clients connected at the same time
- The server printing connection and disconnection events

---

## Summary

Sockets are the lowest-level networking primitive available to application code. Every HTTP framework, every database driver, and every message queue client is a socket with a protocol layered on top.

Understanding sockets means you can:
- Debug network issues at the transport layer
- Write custom protocols for special requirements
- Understand what frameworks are doing under the hood
- Build performance-critical networking code

The threading model here works well for dozens of clients. For thousands of concurrent connections, you would use async I/O — which is exactly what the WebSocket and Socket.IO lessons demonstrate.
