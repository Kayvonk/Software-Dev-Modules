# How Networking Works

## What You'll Learn
- The 7 layers of the OSI model and what each one does
- The difference between TCP and UDP and when to use each
- How IP addresses and DNS resolution work
- The anatomy of an HTTP request
- What TLS/HTTPS does and why it matters
- What a socket is at the programming level

---

## Explanation

### The OSI Model

The OSI (Open Systems Interconnection) model is a conceptual framework that describes how data moves across a network. It has 7 layers, each responsible for a specific job.

```
+---+---------------------+------------------------------------------+
| 7 | Application         | HTTP, WebSocket, DNS, FTP, SMTP          |
+---+---------------------+------------------------------------------+
| 6 | Presentation        | Encryption, compression, encoding (TLS)  |
+---+---------------------+------------------------------------------+
| 5 | Session             | Session management, keep-alive           |
+---+---------------------+------------------------------------------+
| 4 | Transport           | TCP, UDP — port numbers, reliability     |
+---+---------------------+------------------------------------------+
| 3 | Network             | IP — routing packets across networks     |
+---+---------------------+------------------------------------------+
| 2 | Data Link           | Ethernet, Wi-Fi — MAC addresses          |
+---+---------------------+------------------------------------------+
| 1 | Physical            | Cables, fiber, radio waves, voltage      |
+---+---------------------+------------------------------------------+
```

As a software developer, you primarily care about **Layer 4 (Transport)** and **Layer 7 (Application)**. The layers below those are handled by the operating system and network hardware.

#### Layer 4 — Transport: TCP vs UDP

**TCP (Transmission Control Protocol)**
- Connection-oriented: both sides must perform a handshake before data flows
- Reliable: guarantees every byte arrives, in order, exactly once
- Has flow control and congestion control
- Higher overhead — used when correctness matters more than speed
- Used by: HTTP/HTTPS, SSH, PostgreSQL, Redis, email

```
TCP Three-Way Handshake:
  Client                     Server
    |                           |
    |------- SYN -------------->|   "I want to connect"
    |<------ SYN-ACK -----------|   "OK, I'm ready"
    |------- ACK -------------->|   "Acknowledged"
    |                           |
    |======= Data flows ========|
```

**UDP (User Datagram Protocol)**
- Connectionless: just send packets and hope they arrive
- No reliability guarantee — packets can be lost, reordered, or duplicated
- Much lower latency because there is no handshake and no retransmit logic
- Used when speed matters more than perfect delivery
- Used by: Discord voice/video, online gaming, DNS, live video streaming, VoIP

```
UDP — Fire and Forget:
  Client                     Server
    |                           |
    |-------- Packet 1 -------->|   arrives
    |-------- Packet 2 -------->|   LOST (nobody retransmits it)
    |-------- Packet 3 -------->|   arrives first (out of order)
    |                           |
```

Why Discord uses UDP for voice: if a voice packet is 20ms late, replaying it would make the audio sound worse than just skipping it. A tiny gap in audio is better than audio playing out of sync.

#### Layer 7 — Application

This is the layer your code works with. The protocol defines the format of messages. Examples:
- **HTTP** — web requests and responses
- **WebSocket** — persistent bidirectional connections
- **DNS** — domain name resolution
- **SMTP** — sending email

---

### IP Addresses

Every device on a network has an IP address — a unique identifier.

**IPv4** — 32-bit, written as four decimal numbers separated by dots.

```
Format:  x.x.x.x   (each x is 0–255)
Example: 93.184.216.34
Total:   ~4.3 billion addresses
```

**IPv6** — 128-bit, written as eight groups of four hex digits. Created because IPv4 addresses ran out.

```
Format:  xxxx:xxxx:xxxx:xxxx:xxxx:xxxx:xxxx:xxxx
Example: 2001:0db8:85a3:0000:0000:8a2e:0370:7334
Short:   2001:db8:85a3::8a2e:370:7334  (:: compresses consecutive zeros)
```

**Special addresses:**

| Address         | Meaning                                                    |
|-----------------|------------------------------------------------------------|
| `127.0.0.1`     | Loopback — "this machine itself" (also `localhost`)        |
| `0.0.0.0`       | All interfaces on this machine (used when binding servers) |
| `192.168.x.x`   | Private range — your home/office LAN                       |
| `10.x.x.x`      | Private range — common in corporate networks               |
| `172.16–31.x.x` | Private range — Docker and VPNs often use this             |

Private addresses are not routable on the public internet. Your router uses NAT (Network Address Translation) to share one public IP among all your devices.

---

### DNS Resolution

DNS (Domain Name System) translates human-readable names like `google.com` into IP addresses like `142.250.80.46`. It is a distributed, hierarchical database.

```
Browser types: https://google.com

Step 1: Check local cache
  └── Already know it? Use cached IP.

Step 2: Ask Recursive Resolver (your ISP or 8.8.8.8)
  └── Resolver checks its own cache.

Step 3: Resolver asks Root Nameserver
  Root: "I don't know google.com, but .com is handled by these servers"
  └── Returns address of .com TLD nameserver

Step 4: Resolver asks .com TLD Nameserver
  TLD: "google.com is handled by ns1.google.com"
  └── Returns address of Google's authoritative nameserver

Step 5: Resolver asks Google's Authoritative Nameserver
  Auth: "google.com = 142.250.80.46"
  └── Returns the actual IP

Step 6: Resolver returns IP to browser and caches it (for TTL seconds)

Step 7: Browser opens TCP connection to 142.250.80.46:443
```

This whole process typically takes 1–50ms. After that, the result is cached at multiple levels so it does not repeat on every request.

---

### Common Ports

Ports are 16-bit numbers (0–65535) that identify which application on a machine should receive a connection. The operating system routes incoming packets to the right process based on port number.

| Port  | Protocol/Service         | Notes                              |
|-------|--------------------------|------------------------------------|
| 22    | SSH                      | Secure shell remote access         |
| 25    | SMTP                     | Email sending (often blocked)      |
| 53    | DNS                      | Domain name resolution (UDP)       |
| 80    | HTTP                     | Unencrypted web traffic            |
| 443   | HTTPS                    | Encrypted web traffic              |
| 3000  | Dev server (common)      | Node.js, React development         |
| 5432  | PostgreSQL               | Default database port              |
| 6379  | Redis                    | Default cache/queue port           |
| 8000  | Dev server (common)      | FastAPI, Django development        |
| 8080  | HTTP alternate           | Proxy, development HTTP            |

Ports below 1024 are "privileged" — on Linux/macOS, only root can bind to them. That is why development servers use 3000, 8000, or 8080.

---

### HTTP Request Anatomy

HTTP is a text-based protocol. Every request and response is plain text (until HTTP/2, which uses binary framing). Understanding this structure demystifies everything a web framework does.

**Request:**
```
GET /api/users/123 HTTP/1.1\r\n
Host: api.example.com\r\n
Authorization: Bearer eyJhbGc...\r\n
Content-Type: application/json\r\n
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)\r\n
Accept: application/json\r\n
\r\n
```

**Parts:**
- **Request line**: `METHOD /path HTTP/version`
- **Headers**: key-value pairs, one per line, separated by `\r\n`
- **Blank line**: `\r\n` alone signals end of headers
- **Body**: optional — used with POST, PUT, PATCH

**Common HTTP Methods:**

| Method | Purpose                        | Has Body? |
|--------|--------------------------------|-----------|
| GET    | Retrieve a resource            | No        |
| POST   | Create a resource              | Yes       |
| PUT    | Replace a resource entirely    | Yes       |
| PATCH  | Partially update a resource    | Yes       |
| DELETE | Delete a resource              | No        |

**Common Request Headers:**

| Header          | Purpose                                        |
|-----------------|------------------------------------------------|
| `Host`          | The domain being requested (required in HTTP/1.1) |
| `Content-Type`  | Format of the request body (e.g., `application/json`) |
| `Authorization` | Credentials (e.g., `Bearer <token>`)          |
| `User-Agent`    | Identifies the client software                |
| `Accept`        | What response formats the client understands  |

**Response:**
```
HTTP/1.1 200 OK\r\n
Content-Type: application/json\r\n
Content-Length: 42\r\n
Connection: keep-alive\r\n
\r\n
{"id": 123, "username": "alice", "email": "..."}
```

**Common Status Codes:**

| Code | Meaning                                |
|------|----------------------------------------|
| 200  | OK — success                           |
| 201  | Created — resource was created         |
| 301  | Moved Permanently — redirect           |
| 400  | Bad Request — client sent invalid data |
| 401  | Unauthorized — not authenticated       |
| 403  | Forbidden — authenticated but no permission |
| 404  | Not Found                              |
| 422  | Unprocessable Entity — validation error |
| 429  | Too Many Requests — rate limited       |
| 500  | Internal Server Error                  |

**HTTP/1.1 vs HTTP/2:**

| Feature           | HTTP/1.1                     | HTTP/2                              |
|-------------------|------------------------------|-------------------------------------|
| Format            | Plain text                   | Binary frames                       |
| Multiplexing      | One request at a time per connection | Multiple requests over one connection |
| Header compression| None                         | HPACK compression                   |
| Server push       | No                           | Yes                                 |
| Performance       | Head-of-line blocking        | Significantly faster for many assets |

---

### TLS and HTTPS

HTTP sends data as plain text. Anyone on the same network (coffee shop WiFi, ISP, anyone between you and the server) can read it. TLS (Transport Layer Security) encrypts the data so only the intended recipient can read it.

**What a captured HTTP request looks like (packet sniffer):**
```
GET /login HTTP/1.1
Host: mybank.com
Content-Type: application/x-www-form-urlencoded

username=alice&password=mysecretpassword123
```

**Same request over HTTPS — all an attacker sees:**
```
[TLS encrypted binary garbage — unreadable without the private key]
```

**TLS Handshake (simplified):**
```
Client                              Server
  |                                    |
  |--- Client Hello ------------------>|  "I support TLS 1.3, here are my cipher suites"
  |<-- Server Hello + Certificate -----|  "Use this cipher. Here's my certificate."
  |                                    |
  |   [Client verifies certificate     ]
  |   [against trusted CA list        ]
  |                                    |
  |--- Key Exchange ------------------>|  "Here's data to derive our shared key"
  |<-- Key Exchange -------------------|  "Here's my part"
  |                                    |
  |   [Both sides independently        ]
  |   [compute the same symmetric key ]
  |                                    |
  |===== All data now encrypted ======|
```

**Certificate Authority (CA) Chain:**

Browsers come with a built-in list of trusted root CAs (Certificate Authorities). When a server presents its certificate, the browser walks the chain:

```
Root CA (built into browser)
  └── Intermediate CA (issued by Root CA)
        └── Your certificate (issued by Intermediate CA)
```

If the chain leads back to a trusted root, the certificate is valid. If not, the browser shows a security warning.

**Let's Encrypt** provides free, automated TLS certificates. Tools like `certbot` automate the renewal process so you never have to manually manage certificates.

---

### Sockets

A **socket** is the programming abstraction that represents one end of a network connection. Every HTTP request, database query, and WebSocket connection uses sockets internally — frameworks just hide this detail.

```
Your Python code
      |
  socket object  <---- you work here
      |
  TCP/IP stack   <---- OS handles this
      |
  Network card   <---- hardware handles this
```

A socket is identified by:
- **IP address** — which machine
- **Port** — which application on that machine
- **Protocol** — TCP or UDP

When your browser connects to `https://google.com`:
1. OS creates a TCP socket
2. TLS layer wraps the socket
3. HTTP layer sends text through the TLS layer
4. TLS encrypts and sends through the TCP socket
5. Data travels over physical network

Understanding sockets means understanding the foundation that all networking is built on.

---

## Key Concepts

```
TCP: reliable, ordered, connection-oriented
UDP: fast, unreliable, connectionless

IPv4:  four decimal octets (x.x.x.x)
IPv6:  eight hex groups (xxxx:xxxx:...)
127.0.0.1 = loopback (this machine)
192.168.x.x = private LAN range

DNS: distributed lookup system
  domain → recursive resolver → root → TLD → authoritative → IP

HTTP/1.1: text protocol, one request per connection
HTTP/2:   binary, multiplexed, header-compressed

TLS: encrypts the TCP stream so only endpoints can read it
Certificate chain: your cert ← intermediate CA ← root CA

Socket: OS-level abstraction for one end of a connection
```

---

## Try It

```bash
# See the TCP handshake and HTTP request in action
curl -v http://example.com

# Use telnet to manually speak HTTP/1.1 (see raw text protocol)
telnet example.com 80
# Then type:
GET / HTTP/1.1
Host: example.com
[press Enter twice]

# Inspect a TLS certificate
openssl s_client -connect google.com:443 -showcerts

# Look up a DNS record
nslookup google.com

# Trace the network path to a host
tracert google.com         # Windows
traceroute google.com      # Linux/macOS

# See what ports are open on your machine
netstat -an | findstr LISTEN   # Windows
ss -tlnp                       # Linux
```

---

## Summary

Networking is built in layers. Physical cables carry electrical signals. Those signals form frames with MAC addresses. Frames carry IP packets. IP packets carry TCP segments or UDP datagrams. TCP/UDP carry your HTTP messages. HTTP messages carry your application data.

As a developer you work at the top — HTTP, WebSockets, and APIs — but understanding the layers below makes you dramatically better at debugging, performance optimization, and security. Every web framework, every database driver, and every cache client is just a socket wrapped in a protocol.
