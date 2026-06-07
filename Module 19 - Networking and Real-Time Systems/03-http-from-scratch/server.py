# Minimal HTTP/1.1 Server Built on Raw Sockets
# ==============================================
# No frameworks. No libraries. Just a TCP socket and string parsing.
# This reveals exactly what frameworks like Flask and FastAPI do internally.
#
# HTTP is just TEXT sent over a TCP connection.
# The entire protocol is: send a text request, get a text response.

import socket
import threading
import json

HOST = '127.0.0.1'
PORT = 8080


# ===========================================================================
# HTTP Response Builder
# ===========================================================================

def build_response(status_line: str, content_type: str, body: str) -> bytes:
    """
    Assemble a complete HTTP/1.1 response.

    HTTP response format:
        STATUS_LINE\r\n          <- e.g. "HTTP/1.1 200 OK"
        Header: Value\r\n        <- one header per line
        \r\n                     <- blank line signals end of headers
        body                     <- the actual content

    The \r\n (carriage return + newline) delimiter is defined in RFC 2616.
    It MUST be \r\n, not just \n — some strict clients will reject \n-only.
    """
    body_bytes = body.encode('utf-8')

    # Headers describe metadata about the response.
    # Content-Length tells the client exactly how many bytes the body contains
    # so it knows when the response is complete.
    headers = (
        f"{status_line}\r\n"
        f"Content-Type: {content_type}; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        # Connection: close tells the client we won't reuse this connection.
        # HTTP/1.1 keeps connections alive by default (keep-alive) for efficiency,
        # but implementing that adds complexity we're skipping here.
        f"Connection: close\r\n"
        f"Server: RawSocketServer/1.0\r\n"
        f"\r\n"  # blank line — end of headers, body follows
    )

    return headers.encode('utf-8') + body_bytes


def response_200_html(body: str) -> bytes:
    return build_response("HTTP/1.1 200 OK", "text/html", body)


def response_200_json(data: dict) -> bytes:
    return build_response("HTTP/1.1 200 OK", "application/json", json.dumps(data))


def response_404() -> bytes:
    body = "<html><body><h1>404 Not Found</h1></body></html>"
    return build_response("HTTP/1.1 404 Not Found", "text/html", body)


def response_405() -> bytes:
    body = "<html><body><h1>405 Method Not Allowed</h1></body></html>"
    return build_response("HTTP/1.1 405 Method Not Allowed", "text/html", body)


# ===========================================================================
# HTTP Request Parser
# ===========================================================================

def parse_request(raw: str) -> tuple[str, str, str, dict, str]:
    """
    Parse a raw HTTP request string.

    Returns: (method, path, http_version, headers_dict, body)

    Example input:
        GET /hello HTTP/1.1\r\n
        Host: localhost:8080\r\n
        User-Agent: curl/7.88.0\r\n
        \r\n

    The request is split into two parts by the first blank line (\r\n\r\n):
    - Everything before = request line + headers
    - Everything after  = body (empty for GET requests)
    """
    # Split on the blank line that separates headers from body.
    # \r\n\r\n is the "double CRLF" that signals end of headers.
    if '\r\n\r\n' in raw:
        header_section, body = raw.split('\r\n\r\n', 1)
    else:
        header_section, body = raw, ''

    lines = header_section.split('\r\n')

    # First line: "GET /path HTTP/1.1"
    request_line = lines[0]
    parts = request_line.split(' ')
    if len(parts) < 3:
        return 'UNKNOWN', '/', 'HTTP/1.1', {}, body

    method = parts[0].upper()       # GET, POST, PUT, etc.
    path = parts[1]                  # /hello, /api/users, etc.
    http_version = parts[2]          # HTTP/1.1

    # Parse headers — each line is "Key: Value"
    headers = {}
    for line in lines[1:]:
        if ':' in line:
            key, value = line.split(':', 1)
            # Header names are case-insensitive by spec — normalize to lowercase
            headers[key.strip().lower()] = value.strip()

    return method, path, http_version, headers, body


# ===========================================================================
# Router — maps paths to handler functions
# ===========================================================================

def route_request(method: str, path: str, headers: dict, body: str) -> bytes:
    """
    Determine which response to send based on the HTTP method and path.
    This is exactly what Flask's @app.route() decorator does internally.
    """

    # Route: GET /
    if path == '/' and method == 'GET':
        html = """<!DOCTYPE html>
<html>
<head><title>Raw Socket Server</title></head>
<body>
  <h1>Hello from a Raw Socket Server!</h1>
  <p>This entire HTTP server is built on a TCP socket with no frameworks.</p>
  <ul>
    <li><a href="/hello">GET /hello</a> — returns JSON</li>
    <li><a href="/headers">GET /headers</a> — echoes your request headers</li>
    <li>Anything else — 404</li>
  </ul>
</body>
</html>"""
        return response_200_html(html)

    # Route: GET /hello
    elif path == '/hello' and method == 'GET':
        return response_200_json({"message": "Hello!", "status": "ok"})

    # Route: GET /headers — echo back what the client sent
    elif path == '/headers' and method == 'GET':
        return response_200_json({"your_headers": headers})

    # Route: POST /echo — echo the request body back as JSON
    elif path == '/echo' and method == 'POST':
        return response_200_json({"you_sent": body, "length": len(body)})

    # Method not allowed for known paths
    elif path in ('/', '/hello', '/headers', '/echo'):
        return response_405()

    # Catch-all: 404
    else:
        return response_404()


# ===========================================================================
# Connection Handler
# ===========================================================================

def handle_connection(conn: socket.socket, addr: tuple):
    """
    Handle one HTTP request on one TCP connection.
    In HTTP/1.1 with 'Connection: close', each TCP connection carries one request.
    """
    with conn:
        # Read the full request. For small requests this arrives in one chunk.
        # A production server would handle partial reads and large bodies carefully.
        try:
            raw_bytes = conn.recv(4096)
            if not raw_bytes:
                return

            raw_request = raw_bytes.decode('utf-8', errors='replace')

            # Log the request line (first line of the request)
            first_line = raw_request.split('\r\n')[0]
            print(f"[{addr[0]}:{addr[1]}] {first_line}")

            # Parse the request into its components
            method, path, version, headers, body = parse_request(raw_request)

            # Route to the correct handler and get the response bytes
            response = route_request(method, path, headers, body)

            # Send the response back to the client
            conn.sendall(response)

        except Exception as e:
            # If anything goes wrong, try to send a 500 error
            error_response = build_response(
                "HTTP/1.1 500 Internal Server Error",
                "text/plain",
                f"Internal Server Error: {e}"
            )
            try:
                conn.sendall(error_response)
            except Exception:
                pass


# ===========================================================================
# Main Server Loop
# ===========================================================================

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(10)

        print(f"[*] HTTP server listening on http://{HOST}:{PORT}")
        print(f"[*] Try:")
        print(f"    curl http://{HOST}:{PORT}/")
        print(f"    curl http://{HOST}:{PORT}/hello")
        print(f"    curl http://{HOST}:{PORT}/headers")
        print(f"    curl -X POST -d 'hello world' http://{HOST}:{PORT}/echo")
        print()

        while True:
            conn, addr = server.accept()
            # Handle each connection in its own thread
            t = threading.Thread(target=handle_connection, args=(conn, addr))
            t.daemon = True
            t.start()


if __name__ == '__main__':
    main()


# Exercise:
# 1. Run the server and visit http://127.0.0.1:8080/ in your browser.
#    Use browser DevTools (F12 → Network tab) to inspect the raw request and response headers.
# 2. Use curl with -v to see the full HTTP exchange:
#    curl -v http://127.0.0.1:8080/hello
# 3. Add a new route: GET /time → returns JSON with the current server time.
# 4. Add a route: GET /status → returns JSON {"status": "ok", "connections_handled": N}
#    You'll need a global counter (use threading.Lock() to make it thread-safe).
# 5. Hard mode: implement persistent connections (Connection: keep-alive).
#    Instead of one request per connection, loop inside handle_connection
#    to read and respond to multiple requests until the client sends
#    "Connection: close" or disconnects.
