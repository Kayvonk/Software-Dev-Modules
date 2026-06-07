# Networking Basics

## What You'll Learn

- How computers find and communicate with each other over a network
- What IP addresses, DNS, and ports are
- How the client-server model works
- The role of protocols like HTTP, TCP, and UDP
- How data travels from your browser to a web server and back

---

## Explanation

When you type `https://www.google.com` into your browser and press Enter, a remarkable sequence of events unfolds in milliseconds. Your computer must find Google's server somewhere on the internet, establish a connection, ask for the page, and receive the response. Networking is the discipline that makes this possible, and understanding it is essential for any developer who builds software that talks to other systems — which is almost all software today.

Every device on a network has an **IP address** — a unique numerical identifier. Think of IP addresses like postal addresses: just as a letter needs a house number and zip code to be delivered, a network packet needs a destination IP address to reach the right machine. But humans can't remember numerical addresses like `142.250.80.46`, so the **Domain Name System (DNS)** acts like a phone book: it translates human-friendly names like `google.com` into IP addresses. When you type a URL, your computer first asks a DNS server "what is the IP address for google.com?" and then connects to that address.

Devices communicate using **protocols** — agreed-upon rules for how data is formatted and exchanged. The internet is built on the **TCP/IP** protocol suite. **TCP** (Transmission Control Protocol) provides reliable, ordered delivery: it breaks data into packets, numbers them, sends them, and ensures they all arrive and are reassembled in the right order. **UDP** (User Datagram Protocol) is faster but unreliable — packets might arrive out of order or not at all, making it suitable for video streaming and gaming where speed matters more than perfection. **HTTP** (and its secure version **HTTPS**) is the protocol your browser uses to request web pages, built on top of TCP.

**Ports** are like apartment numbers within a building. The IP address gets you to the right building (the server), and the port gets you to the right service running on that server. By convention, web servers listen on port 80 (HTTP) or 443 (HTTPS). Your SSH client connects on port 22. Each running service on a server listens on a specific port, and the OS routes incoming packets to the right service based on the port number.

---

## Key Concepts

### IP Addresses

```
IPv4: 192.168.1.105
  - 4 numbers separated by dots
  - Each number is 0–255 (one byte)
  - ~4.3 billion possible addresses (running out)

IPv6: 2001:0db8:85a3:0000:0000:8a2e:0370:7334
  - 128 bits, written in hex groups
  - ~340 undecillion addresses (essentially unlimited)

Private (non-routable) IPv4 ranges:
  10.0.0.0    – 10.255.255.255
  172.16.0.0  – 172.31.255.255
  192.168.0.0 – 192.168.255.255

Loopback (your own machine):
  127.0.0.1  (IPv4) or ::1 (IPv6)
  also known as "localhost"
```

### DNS Resolution

```
You type: www.example.com

1. Browser checks its cache → not found
2. OS checks /etc/hosts (or Windows hosts file) → not found
3. OS asks configured DNS resolver (usually your router)
4. Router asks an upstream DNS server (e.g., 8.8.8.8)
5. DNS server returns: 93.184.216.34
6. Browser connects to 93.184.216.34:443
```

### Common Port Numbers

```
Port 22   → SSH (secure shell)
Port 25   → SMTP (email sending)
Port 53   → DNS
Port 80   → HTTP (web, unencrypted)
Port 443  → HTTPS (web, encrypted)
Port 3306 → MySQL database
Port 5432 → PostgreSQL database
Port 6379 → Redis
Port 8080 → Common alt HTTP (development servers)
Port 27017 → MongoDB
```

### The TCP/IP Layer Model

```
Application Layer   HTTP, HTTPS, FTP, SMTP, DNS
      ↕             (what apps speak)
Transport Layer     TCP, UDP
      ↕             (reliable/unreliable delivery, ports)
Internet Layer      IP
      ↕             (addressing and routing across networks)
Network Layer       Ethernet, Wi-Fi
                    (physical transmission of bits)
```

### HTTP Request/Response

```
Client → Server (Request):
  GET /index.html HTTP/1.1
  Host: www.example.com
  User-Agent: Mozilla/5.0 ...
  Accept: text/html

Server → Client (Response):
  HTTP/1.1 200 OK
  Content-Type: text/html; charset=UTF-8
  Content-Length: 1256

  <!DOCTYPE html>
  <html>...page content...</html>
```

### Common HTTP Status Codes

```
2xx  Success
  200 OK                   → Request succeeded
  201 Created              → Resource was created

3xx  Redirection
  301 Moved Permanently    → URL has changed forever
  302 Found                → Temporary redirect

4xx  Client Errors
  400 Bad Request          → Malformed request
  401 Unauthorized         → Not authenticated
  403 Forbidden            → Authenticated but not allowed
  404 Not Found            → Resource doesn't exist

5xx  Server Errors
  500 Internal Server Error → Something broke on the server
  503 Service Unavailable  → Server is overloaded or down
```

### TCP vs. UDP

| Feature | TCP | UDP |
|---|---|---|
| Reliability | Guaranteed delivery | Best-effort (may drop) |
| Ordering | In-order delivery | No ordering guarantee |
| Speed | Slower (handshake + acks) | Faster (fire and forget) |
| Use cases | Web, email, file transfer | Video calls, gaming, DNS |

---

## Try It

### Exercise 1 — DNS and IP Lookup

Use the terminal to perform DNS lookups and trace routes:

```bash
# Resolve a domain name to its IP address
nslookup google.com
# or
dig google.com

# On Windows (PowerShell):
Resolve-DnsName google.com

# Trace the path your packets take to reach a server
traceroute google.com       # Linux/macOS
tracert google.com          # Windows

# Ping a server to check if it's reachable and measure latency
ping google.com
ping 8.8.8.8               # Google's public DNS server
```

Observe:
- How many hops does it take to reach google.com?
- What is the round-trip latency (in ms)?
- Does the same domain always resolve to the same IP address?

---

### Exercise 2 — Inspect HTTP Traffic with curl

`curl` is a command-line tool for making HTTP requests:

```bash
# Make a simple GET request and see the response headers
curl -I https://example.com

# See the full response including body
curl -v https://example.com 2>&1 | head -60

# Make a GET request to a JSON API
curl https://api.github.com/users/torvalds

# See the status code only
curl -o /dev/null -s -w "%{http_code}\n" https://example.com

# Test a non-existent page (expect 404)
curl -o /dev/null -s -w "%{http_code}\n" https://example.com/this-does-not-exist
```

---

### Exercise 3 — Scan Open Ports on Your Own Machine

See what services are currently listening on your machine:

**Linux/macOS:**
```bash
# Show all listening ports and the programs using them
sudo ss -tlnp
# or
sudo netstat -tlnp

# Check if a specific port is open
nc -zv localhost 22     # SSH
nc -zv localhost 80     # HTTP (probably not open unless you have a server)
```

**Windows (PowerShell):**
```powershell
# Show listening ports
netstat -an | findstr LISTENING

# Or use Get-NetTCPConnection
Get-NetTCPConnection -State Listen | Sort-Object LocalPort | Format-Table LocalPort, OwningProcess
```

Start a simple local web server on port 8080 (requires Python):
```bash
python3 -m http.server 8080
```

Then open `http://localhost:8080` in your browser and watch the terminal log your request. This demonstrates the client-server model on your own machine.

---

## Summary

Networking is what allows programs to communicate across the globe. IP addresses identify machines, DNS translates human-readable names to those addresses, ports identify specific services on a machine, and protocols like TCP and HTTP define how data is packaged and exchanged. Every web application, API, and cloud service relies on these fundamentals — mastering them will make you far more effective when building, debugging, and deploying software.
