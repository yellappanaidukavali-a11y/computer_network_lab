
import socket
import os
import struct

# Server IP address and port
SERVER_HOST = "127.0.0.1"  # Change to server computer's IPv4 address
SERVER_PORT = 5001

# Get file path from user
file_path = input(
    "Enter the full path of the file to send: "
).strip().strip('"')

# Check whether file exists
if not os.path.isfile(file_path):
    print("File not found.")
    raise SystemExit

# Get filename
filename = os.path.basename(file_path)
name_bytes = filename.encode("utf-8")

# Check filename length
if len(name_bytes) > 65535:
    print("Filename is too long.")
    raise SystemExit

# Get file size
file_size = os.path.getsize(file_path)

try:
    # Create TCP socket and connect to server
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:

        client.connect((SERVER_HOST, SERVER_PORT))

        print("Connected to TCP server.")

        # Send filename length
        client.sendall(struct.pack("!H", len(name_bytes)))

        # Send filename
        client.sendall(name_bytes)

        # Send file size
        client.sendall(struct.pack("!Q", file_size))

        # Send file contents in blocks
        with open(file_path, "rb") as file:

            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                client.sendall(chunk)

        # Receive server confirmation
        response = client.recv(1024).decode("utf-8")

        print("Server:", response)

    print("File transfer completed successfully.")

except ConnectionRefusedError:
    print("Error: TCP server is not running.")

except OSError as error:
    print("Network error:", error)
