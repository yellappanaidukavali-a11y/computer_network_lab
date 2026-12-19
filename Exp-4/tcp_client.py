import socket
import os
import struct

SERVER_HOST = "127.0.0.1"  # Change to server computer's IPv4 address
SERVER_PORT = 5001

file_path = input("Enter the full path of the file to send: ").strip().strip('"')

if not os.path.isfile(file_path):
    print("File not found.")
    raise SystemExit

filename = os.path.basename(file_path)
name_bytes = filename.encode("utf-8")

if len(name_bytes) > 65535:
    print("Filename is too long.")
    raise SystemExit

file_size = os.path.getsize(file_path)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((SERVER_HOST, SERVER_PORT))
    print("Connected to TCP server.")

    # Send filename length, filename and file size
    client.sendall(struct.pack("!H", len(name_bytes)))
    client.sendall(name_bytes)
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

print("File transfer completed.")

