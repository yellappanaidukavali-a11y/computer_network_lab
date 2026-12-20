
import socket
import os
import struct

HOST = "0.0.0.0"  # Listen on all network interfaces
PORT = 5001

SAVE_DIR = "received_files"
os.makedirs(SAVE_DIR, exist_ok=True)


def receive_exact(conn, size):
    """Receive exactly size bytes or raise an error if connection ends."""
    data = bytearray()

    while len(data) < size:
        chunk = conn.recv(min(4096, size - len(data)))

        if not chunk:
            raise ConnectionError(
                "Client disconnected before transfer completed"
            )

        data.extend(chunk)

    return bytes(data)


# Create TCP socket
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# Bind socket to address
server.bind((HOST, PORT))

# Listen for client connections
server.listen(5)

print(f"TCP File Server listening on port {PORT}...")

try:
    while True:

        # Accept client connection
        conn, address = server.accept()
        print("Connected by:", address)

        try:
            with conn:

                # Read 2-byte filename length
                name_length = struct.unpack(
                    "!H", receive_exact(conn, 2)
                )[0]

                if name_length == 0:
                    raise ValueError("Invalid filename")

                # Receive filename
                filename = receive_exact(
                    conn, name_length
                ).decode("utf-8")

                # Prevent path traversal
                filename = os.path.basename(filename)

                if not filename:
                    raise ValueError("Invalid filename")

                # Read 8-byte file size
                file_size = struct.unpack(
                    "!Q", receive_exact(conn, 8)
                )[0]

                # Create save path
                save_path = os.path.join(SAVE_DIR, filename)

                remaining = file_size

                # Receive and save file
                with open(save_path, "wb") as file:

                    while remaining > 0:
                        chunk = conn.recv(
                            min(4096, remaining)
                        )

                        if not chunk:
                            raise ConnectionError(
                                "Incomplete file received"
                            )

                        file.write(chunk)
                        remaining -= len(chunk)

                print(
                    f"Received {filename} ({file_size} bytes)"
                )

                # Send confirmation to client
                conn.sendall(
                    b"File received successfully"
                )

        except Exception as error:
            print("Transfer error:", error)

except KeyboardInterrupt:
    print("\nServer stopped.")

finally:
    server.close()
