from __future__ import annotations

import os
import signal
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV = os.environ.copy()
ENV["PYTHONPATH"] = str(PROJECT_ROOT / "src")



def main() -> int:
    server = subprocess.Popen(
        [sys.executable, "-m", "grpc_bidi_python_demo.async_server", "--port", "50072"],
        cwd=PROJECT_ROOT,
        env=ENV,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        start_line = server.stdout.readline().strip()
        print(start_line)
        if "grpc.aio chat server listening on 127.0.0.1:50072" not in start_line:
            raise RuntimeError("async server did not start correctly")

        client = subprocess.run(
            [
                sys.executable,
                "-m",
                "grpc_bidi_python_demo.async_client",
                "--target",
                "127.0.0.1:50072",
                "--hello",
                "Async Demo",
                "alpha",
                "beta",
                "--delay",
                "0",
            ],
            cwd=PROJECT_ROOT,
            env=ENV,
            capture_output=True,
            text=True,
            check=True,
        )
        print(client.stdout)
        assert "async client unary response: Hello, Async Demo! from the grpc.aio server" in client.stdout
        assert "async client received #2 from async-server: async ack for 'beta'" in client.stdout
        return 0
    finally:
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
