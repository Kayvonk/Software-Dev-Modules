# HTTP From Scratch

## What You'll Learn
- That HTTP is just formatted text sent over a TCP connection
- How to parse an HTTP request: method, path, headers, body
- How to build a valid HTTP response with correct headers
- What web frameworks are actually doing under the hood

---

## Explanation

### HTTP Is Just Text Over TCP

When your browser visits `http://localhost:8080/hello`, this is the exact text that travels over the TCP connection:

```
GET /hello HTTP/1.1\r\n
Host: localhost:8080\r\n
User-Agent: Mozilla/5.0 ...\r\n
Accept: text/html,application/json\r\n
\r\n
```

And the server responds with this text:

```
HTTP/1.1 200 OK\r\n
Content-Type: application/json; charset=utf-8\r\n
Content-Length: 26\r\n
Connection: close\r\n
\r\n
{"message": "Hello!", "status": "ok"}
```

That is the entire HTTP/1.1 protocol. A web framework like Flask or FastAPI is a library that:
1. Creates a socket and accepts TCP connections
2. Parses the text above into Python objects
3. Calls your route handler function
4. Formats your return value back into this text
5. Sends it over the socket

By building this server from scratch, you can see exactly what that means.

---

### The \r\n Delimiter

HTTP headers are separated by `\r\n` (carriage return + newline, bytes `0x0D 0x0A`). This comes from the teletype days when `\r` moved the print head to the left margin and `\n` advanced the paper.

The HTTP spec (RFC 2616) mandates `\r\n`. Some servers also accept `\n` alone as a tolerance, but you should always send `\r\n`.

The end of the headers section is marked by a **blank line** — `\r\n\r\n` (two consecutive CRLFs). Everything after it is the body.

```
GET /hello HTTP/1.1\r\n      <- request line
Host: localhost:8080\r\n     <- header 1
Accept: */*\r\n              <- header 2
\r\n                         <- blank line = end of headers
                             <- body starts here (empty for GET)
```

---

### Anatomy of an HTTP Request

```
Method  Path        Version
  |      |             |
GET  /api/users/123  HTTP/1.1\r\n
Host: api.example.com\r\n
Authorization: Bearer eyJhbGc...\r\n
Content-Type: application/json\r\n
\r\n
{"filter": "active"}      <- body (only present for POST/PUT/PATCH)
```

**Parsing algorithm:**
1. Split on `\r\n\r\n` to separate headers from body
2. Split the header section on `\r\n` to get individual lines
3. First line = request line → split on space → method, path, version
4. Remaining lines = headers → split on `:` → key, value

---

### Anatomy of an HTTP Response

```
HTTP/1.1  200  OK\r\n         <- status line: version, code, reason phrase
Content-Type: text/html\r\n   <- headers
Content-Length: 48\r\n
Connection: close\r\n
\r\n                          <- blank line separates headers from body
<html>...</html>              <- body
```

`Content-Length` is critical — it tells the client how many bytes to read for the body. Without it, the client doesn't know when the response ends.

---

### What Frameworks Add

Our raw server handles one simple thing: text in, text out over sockets. Real frameworks add:
- **Routing**: map URL patterns to handler functions with parameter extraction (`/users/<id>`)
- **Middleware**: code that runs on every request (logging, auth, CORS headers)
- **Body parsing**: automatically decode JSON, form data, file uploads
- **Response helpers**: `jsonify()`, template rendering, file streaming
- **WSGI/ASGI**: standardized interface between the server and the application

Flask, FastAPI, Django — they are all just sophisticated versions of what `server.py` does here.

---

## Key Concepts

```
HTTP request format:
  METHOD /path HTTP/1.1\r\n
  Header: Value\r\n
  \r\n
  body (optional)

HTTP response format:
  HTTP/1.1 STATUS_CODE REASON\r\n
  Header: Value\r\n
  Content-Length: N\r\n
  \r\n
  body

\r\n = CRLF = end of each header line
\r\n\r\n = blank line = end of all headers

Content-Type tells the client what format the body is in.
Content-Length tells the client how many bytes to read.
Connection: close tells the client we won't reuse this TCP connection.
```

---

## Try It

```bash
# Start the server
python server.py

# Test with curl (-v shows the full HTTP exchange including headers)
curl -v http://127.0.0.1:8080/
curl -v http://127.0.0.1:8080/hello
curl -v http://127.0.0.1:8080/headers

# POST with a body
curl -v -X POST -d "hello world" http://127.0.0.1:8080/echo

# Test 404
curl -v http://127.0.0.1:8080/doesnotexist

# Speak HTTP manually over telnet — type the request yourself
telnet 127.0.0.1 8080
# Then type exactly (press Enter after each line, double Enter at the end):
GET /hello HTTP/1.1
Host: localhost:8080

```

---

## Summary

HTTP is plain text following a strict format. A request is a method, path, headers, and optional body. A response is a status code, headers, and a body. They are separated by `\r\n\r\n`. The entire protocol fits on one page.

Every web framework you use is parsing and generating exactly this text. Now that you've built it manually, you will understand what is happening inside `@app.route('/hello')` and `return jsonify({"message": "Hello!"})`.
