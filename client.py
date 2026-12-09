import os
from socket import *
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SERVER_NAME = "localhost"
SERVER_PORT = 20000
UDP_PORT = 20001

client_socket = socket(AF_INET, SOCK_STREAM)
client_socket.connect((SERVER_NAME, SERVER_PORT))
print("Connected to server via TCP.")

# Generer AES-256 nøgle og send den over UDP
key = AESGCM.generate_key(bit_length=256)
aesgcm = AESGCM(key)

udp_socket = socket(AF_INET, SOCK_DGRAM)
udp_socket.sendto(key, (SERVER_NAME, UDP_PORT))
udp_socket.close()
print("AES key sent via UDP.")

# Chat starter direkte efter nøgleudveksling
while True:
    message = input("Message: ")

    # Krypter beskeden med en unik 12-byte nonce
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, message.encode(), None)
    client_socket.send(nonce + ciphertext)

    if not message or message == "STOP":
        break

    # Modtag krypteret svar fra serveren og dekrypter det
    encrypted_reply = client_socket.recv(2048)
    reply_nonce = encrypted_reply[:12]
    reply_ciphertext = encrypted_reply[12:]

    decrypted_reply = aesgcm.decrypt(reply_nonce, reply_ciphertext, None)
    print("From server:", decrypted_reply.decode())

client_socket.close()
