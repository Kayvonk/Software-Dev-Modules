# TCP Echo Server — handles multiple clients with threading
# ==========================================================
# A socket is one end of a TCP connection.
# This server creates a new thread for each connected client
# so it can handle many clients simultaneously.

import socket
import threading

HOST = '127.0.0.1'  # loopback — only accepts connections from this machine
PORT = 9000         # port to listen on (must match the client)


def handle_client(conn: socket.socket, addr: tuple):
    """
    Runs in its own thread — one per connected client.
    Reads data from the client and echoes it back until the client disconnects.
    """
    print(f"[+] New connection from {addr}")

    # 'with conn' ensures the socket is closed when we leave this block,
    # even if an exception is raised.
    with conn:
        while True:
            # recv() blocks (waits) until data arrives or the connection closes.
            # 1024 is the maximum number of bytes to read in one call.
            # TCP is a stream protocol — data may arrive in any chunk sizes,
            # so a real protocol needs a framing strategy (length prefix, delimiter, etc.)
            data = conn.recv(1024)

            if not data:
                # recv() returns empty bytes when the client has closed the connection.
                break

            print(f"[{addr}] Received: {data.decode('utf-8', errors='replace')}")

            # sendall() is like send() but loops internally to ensure all bytes are sent.
            # send() can return before sending everything — never use it alone for important data.
            conn.sendall(data)  # echo the exact bytes back to the client

    print(f"[-] {addr} disconnected")


# AF_INET = IPv4 address family
# SOCK_STREAM = TCP (reliable, stream-oriented)
# For UDP you would use SOCK_DGRAM instead
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

    # SO_REUSEADDR lets the server rebind to the port immediately after restart.
    # Without it you would get "Address already in use" for ~60 seconds (TIME_WAIT state).
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # bind() claims the port — tells the OS "this process owns port 9000"
    server.bind((HOST, PORT))

    # listen() switches the socket to passive mode — ready to accept connections.
    # The optional backlog argument controls the queue size for incoming connections.
    server.listen()
    print(f"[*] Server listening on {HOST}:{PORT}")
    print("[*] Press Ctrl+C to stop\n")

    while True:
        # accept() blocks until a client connects.
        # Returns a new socket for that specific connection + the client's address.
        # The original 'server' socket continues listening for more clients.
        conn, addr = server.accept()

        # Spawn a thread to handle this client so we can immediately accept the next one.
        # Without threading, the second client would have to wait until the first disconnects.
        thread = threading.Thread(target=handle_client, args=(conn, addr))

        # daemon=True means this thread won't prevent the program from exiting
        # when the main thread ends (e.g., on Ctrl+C).
        thread.daemon = True
        thread.start()

        print(f"[*] Active connections: {threading.active_count() - 1}")


# Exercise:
# 1. Run this server, then connect with: telnet 127.0.0.1 9000
#    Type anything and press Enter — you should see it echoed back.
# 2. Open two terminals, connect two clients at the same time.
#    Verify both work simultaneously.
# 3. Modify handle_client to prepend "[ECHO] " to each echoed message.
# 4. Add a message counter — print how many messages each client has sent.
# 5. Hard mode: add a command — if the client sends "QUIT", close the connection cleanly.
