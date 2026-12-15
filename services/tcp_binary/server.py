"""Wrapper TCP generik untuk binary rentan (bind 127.0.0.1, child per koneksi)."""

from __future__ import annotations

import os
import signal
import socket
import subprocess
import threading

HOST = "127.0.0.1"
PORT = int(os.environ["LAB_PORT"])
DATA_DIR = os.environ["LAB_DATA_DIR"]
BINARY_NAME = os.environ["LAB_BINARY_NAME"]
BINARY_PATH = os.path.join(DATA_DIR, BINARY_NAME)
STOP = threading.Event()


def handle_client(conn: socket.socket) -> None:
    try:
        env = os.environ.copy()
        proc = subprocess.Popen(
            [BINARY_PATH],
            stdin=conn,
            stdout=conn,
            stderr=conn,
            cwd=DATA_DIR,
            env=env,
            close_fds=True,
        )
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)
    except Exception:
        pass
    finally:
        try:
            conn.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            conn.close()
        except OSError:
            pass


def _stop(_signum, _frame):
    STOP.set()
    try:
        server_socket.close()
    except Exception:
        pass


server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(64)
signal.signal(signal.SIGTERM, _stop)
signal.signal(signal.SIGINT, _stop)

while not STOP.is_set():
    try:
        client, _addr = server_socket.accept()
    except OSError:
        break
    thread = threading.Thread(target=handle_client, args=(client,), daemon=True)
    thread.start()
