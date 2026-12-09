from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def read_hex(prompt):
    value = input(prompt).strip().replace(":", " ")
    try:
        return bytes.fromhex(value)
    except ValueError as error:
        raise SystemExit("Please enter valid hexadecimal bytes.") from error


def main():
    key = read_hex("AES-256 key from the UDP packet (hex): ")
    if len(key) != 32:
        raise SystemExit(f"Expected a 32-byte AES-256 key; got {len(key)} bytes.")

    packet_data = read_hex("Complete TCP payload (nonce + encrypted data, hex): ")
    if len(packet_data) < 28:
        raise SystemExit(
            "Payload is too short; it must contain a 12-byte nonce and "
            "at least a 16-byte AES-GCM authentication tag."
        )

    nonce = packet_data[:12]
    ciphertext = packet_data[12:]

    try:
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, None)
    except InvalidTag as error:
        raise SystemExit(
            "Decryption failed: the key or TCP payload is incorrect or incomplete."
        ) from error

    try:
        print("Decrypted message:", plaintext.decode("utf-8"))
    except UnicodeDecodeError as error:
        raise SystemExit("Decrypted bytes are not valid UTF-8 text.") from error


if __name__ == "__main__":
    main()
