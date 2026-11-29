"""Prints the number of players online on a Minecraft server (Server List Ping), or -1 if it doesn't answer.
usage: python mcping.py host port"""
import json, socket, struct, sys


def varint(n):
    out = b''
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def read_varint(s):
    n = shift = 0
    while True:
        b = s.recv(1)
        if not b:
            raise IOError('closed')
        n |= (b[0] & 0x7F) << shift
        shift += 7
        if not b[0] & 0x80:
            return n


def main(host, port):
    with socket.create_connection((host, port), timeout=8) as s:
        h = host.encode()
        hs = varint(0) + varint(767) + varint(len(h)) + h + struct.pack('>H', port) + varint(1)
        s.sendall(varint(len(hs)) + hs + varint(1) + varint(0))
        read_varint(s)
        read_varint(s)
        size = read_varint(s)
        data = b''
        while len(data) < size:
            chunk = s.recv(size - len(data))
            if not chunk:
                break
            data += chunk
    return json.loads(data.decode('utf-8', 'replace'))['players']['online']


try:
    print(main(sys.argv[1], int(sys.argv[2])))
except Exception:
    print(-1)
