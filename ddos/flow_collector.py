import socket
import os

RAW_FILE = "../data/raw_flow.log"
UDP_PORT = 9995

os.makedirs(os.path.dirname(RAW_FILE), exist_ok=True)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", UDP_PORT))
print(f"[Collector] Listening on UDP {UDP_PORT} -> {RAW_FILE}")

with open(RAW_FILE, "ab") as f:
    try:
        while True:
            data, addr = sock.recvfrom(65535)
            f.write(data)
            f.flush()
            print(f"[FLOW] {addr} size={len(data)}")
    except KeyboardInterrupt:
        print("Collector stopped.")

