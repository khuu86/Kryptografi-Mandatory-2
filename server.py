import os
import threading
from socket import *
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SERVER_PORT = 20000
UDP_PORT = 20001

# Opsæt UDP-socket til at modtage AES-nøglen
udp_socket = socket(AF_INET, SOCK_DGRAM)
udp_socket.bind(("", UDP_PORT))

def handle_client(connection, address):
    print(f"Client connected: {address}")

    # Modtag AES-256 nøglen fra klienten over UDP
    key, udp_address = udp_socket.recvfrom(2048)
    aesgcm = AESGCM(key)
    print(f"Received AES key via UDP from {udp_address}")

    # Chat-loopet starter direkte efter nøgleudveksling
    while True:
        encrypted_data = connection.recv(2048)
        if not encrypted_data:
            break

        # Adskil de første 12 bytes (nonce) fra resten (ciphertext)
        nonce = encrypted_data[:12]
        ciphertext = encrypted_data[12:]

        # Dekrypter beskeden
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        message = plaintext.decode().strip()
        print(f"Decrypted from client: {message}")

        if message == "STOP":
            break

        # Krypter svaret med en ny nonce og send tilbage
        new_nonce = os.urandom(12)
        encrypted_reply = aesgcm.encrypt(new_nonce, message.encode(), None)
        connection.send(new_nonce + encrypted_reply)

    connection.close()
    print(f"Client disconnected: {address}")

server_socket = socket(AF_INET, SOCK_STREAM)
server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
server_socket.bind(("", SERVER_PORT))
server_socket.listen()

print(f"Server listening on TCP port {SERVER_PORT} and UDP port {UDP_PORT}")

while True:
    connection, address = server_socket.accept()
    thread = threading.Thread(
        target=handle_client,
        args=(connection, address)
    )
    thread.start()
    