import socket
import zlib

def recover_key():
    # opcode + counter + challenge
    plain = bytes.fromhex("01dc02ec1a31bf")
    # CRC-32 of the first 7, little-endian
    plain += zlib.crc32(plain).to_bytes(4, "little")
    # same frame as captured, encrypted
    cipher = bytes.fromhex("5e53abc962c3ea95804238")
    # key = ciphertext XOR plaintext
    return bytes(a ^ b for a, b in zip(cipher, plain))


KEY = recover_key()
print("Key:", KEY.hex())

UNLOCK = 0x01

# the last command in the capture has counter 738
COUNTER = 739


def frame(counter, challenge):
    # 11 plaintext bytes: opcode + counter + challenge + CRC-32
    plain = bytes([UNLOCK]) + counter.to_bytes(2, "little") + challenge
    plain += zlib.crc32(plain).to_bytes(4, "little")
    # encrypt with the recovered key
    return bytes(a ^ b for a, b in zip(plain, KEY)).hex()


with socket.socket() as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 9101))
    s.listen()
    print("Listening on 9101...")

    for i in range(2):
        conn, _ = s.accept()
        with conn:
            # received NOTIFY 0x0030 <challenge>
            challenge = bytes.fromhex(conn.recv(1024).decode().split()[2])
            # sent WRITE 0x0033 <11-byte encrypted frame>
            conn.sendall(f"WRITE 0x0033 {frame(COUNTER + i, challenge)}\n".encode())
