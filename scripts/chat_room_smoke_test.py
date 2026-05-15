from __future__ import annotations

import os
import signal
import subprocess
import sys
from pathlib import Path
from typing import List

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV = os.environ.copy()
ENV["PYTHONPATH"] = str(PROJECT_ROOT / "src")



def run_client(*args: str) -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, "-m", "grpc_bidi_python_demo.chat_room_client", *args],
        cwd=PROJECT_ROOT,
        env=ENV,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )



def main() -> int:
    server = subprocess.Popen(
        [sys.executable, "-m", "grpc_bidi_python_demo.chat_room_server", "--port", "50073"],
        cwd=PROJECT_ROOT,
        env=ENV,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    clients: List[subprocess.Popen] = []
    try:
        start_line = server.stdout.readline().strip()
        print(start_line)
        if "chat-room server listening on 127.0.0.1:50073" not in start_line:
            raise RuntimeError("chat-room server did not start correctly")

        clients.append(
            run_client(
                "--target",
                "127.0.0.1:50073",
                "--room",
                "local-demo",
                "--sender",
                "alice",
                "--delay",
                "0",
                "--linger",
                "1.5",
            )
        )
        clients.append(
            run_client(
                "--target",
                "127.0.0.1:50073",
                "--room",
                "local-demo",
                "--sender",
                "bob",
                "--delay",
                "0",
                "--linger",
                "1.5",
            )
        )
        sender = subprocess.run(
            [
                sys.executable,
                "-m",
                "grpc_bidi_python_demo.chat_room_client",
                "--target",
                "127.0.0.1:50073",
                "--room",
                "local-demo",
                "--sender",
                "carol",
                "--delay",
                "0",
                "--linger",
                "0.5",
                "hi-room",
                "goodbye-room",
            ],
            cwd=PROJECT_ROOT,
            env=ENV,
            capture_output=True,
            text=True,
            check=True,
        )
        print(sender.stdout)

        outputs = [client.communicate(timeout=10)[0] for client in clients]
        for output in outputs:
            print(output)

        combined = "\n".join([sender.stdout, *outputs])
        assert "carol joined" in combined
        assert "from carol #1: hi-room" in combined
        assert "from carol #2: goodbye-room" in combined
        assert "carol left" in combined
        return 0
    finally:
        for client in clients:
            if client.poll() is None:
                client.send_signal(signal.SIGINT)
                try:
                    client.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    client.kill()
        if server.poll() is None:
            server.send_signal(signal.SIGINT)
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
        remaining = server.stdout.read() if server.stdout else ""
        if remaining:
            print(remaining)


if __name__ == "__main__":
    raise SystemExit(main())
