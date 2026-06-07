# TCP Echo Client
# ================
# Connects to the echo server, lets you type messages,
# and prints whatever the server sends back.

import socket
import threading
import sys

HOST = '127.0.0.1'  # must match the server
PORT = 9000         # must match the server


def receive_messages(sock: socket.socket):
    """
    Runs in a background thread — continuously reads data from the server
    and prints it. This allows the main thread to handle user input at the
    same time without blocking.
    """
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                print("\n[!] Server closed the connection.")
                # Force-exit the process — the main thread is blocked on input()
                # and won't notice the disconnect otherwise.
                sys.exit(0)
            print(f"[Server] {data.decode('utf-8', errors='replace')}")
        except OSError:
            # Socket was closed (likely because we disconnected)
            break


def main():
    print(f"[*] Connecting to {HOST}:{PORT}...")

    # Create a TCP socket and connect to the server.
    # connect() performs the TCP three-way handshake.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.connect((HOST, PORT))
        except ConnectionRefusedError:
            print(f"[!] Could not connect to {HOST}:{PORT}")
            print("[!] Make sure the server is running first: python server.py")
            sys.exit(1)

        print(f"[+] Connected to server at {HOST}:{PORT}")
        print("[*] Type a message and press Enter to send. Type 'quit' to exit.\n")

        # Start a background thread to receive and print server responses.
        # This lets us send and receive at the same time (full-duplex).
        recv_thread = threading.Thread(target=receive_messages, args=(sock,))
        recv_thread.daemon = True
        recv_thread.start()

        # Main loop: read input from the user and send it to the server.
        while True:
            try:
                message = input()  # blocks until user presses Enter
            except (EOFError, KeyboardInterrupt):
                print("\n[*] Disconnecting...")
                break

            if message.lower() == 'quit':
                print("[*] Disconnecting...")
                break

            if not message:
                continue  # skip empty lines

            # Encode the string to bytes (TCP sends raw bytes, not strings).
            # sendall() ensures all bytes are sent even if the OS buffers them.
            sock.sendall(message.encode('utf-8'))

    print("[*] Connection closed.")


if __name__ == '__main__':
    main()


# Exercise:
# 1. Start the server (python server.py), then start this client (python client.py).
#    Send a few messages and observe the echo.
# 2. Start two clients in separate terminals — verify both can talk to the server at once.
# 3. Modify the client to send a message every 2 seconds automatically (remove the input loop,
#    use time.sleep(2) in a loop).
# 4. What happens if you start the client before the server? Handle this error gracefully
#    with a retry loop (try to reconnect every 3 seconds).
# 5. Hard mode: add a message counter on the client side — print "Sent 5 messages" after
#    every 5 messages sent.
