# grpc-bidi-python-demo

A tiny educational Python project that demonstrates **gRPC bidirectional streaming**.

The demo has one RPC:

- `ChatStream(stream ChatMessage) returns (stream ChatMessage)`

The client sends a stream of messages, and the server immediately streams back one acknowledgement per message.

## Project layout

```text
grpc-bidi-python-demo/
├── proto/grpc_bidi_python_demo/generated/chat.proto
├── scripts/smoke_test.py
├── src/grpc_bidi_python_demo/
│   ├── __init__.py
│   ├── client.py
│   ├── generated/
│   │   ├── __init__.py
│   │   ├── chat_pb2.py
│   │   └── chat_pb2_grpc.py
│   └── server.py
└── pyproject.toml
```

## Prerequisites

This README uses tools already available on this machine:

- `python3`
- `uv`

## Setup

From the project root:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
uv venv
uv pip install -e .[dev]
```

## Generate the gRPC Python stubs

Run this whenever `chat.proto` changes:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_tools.protoc \
  -I proto \
  --python_out=src \
  --grpc_python_out=src \
  proto/grpc_bidi_python_demo/generated/chat.proto
```

## Run the server

In one terminal:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.server
```

Expected startup message:

```text
gRPC bidirectional streaming server listening on 127.0.0.1:50051
```

## Run the client

In another terminal:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.client hello streaming world
```

Example output:

```text
client sending #1: hello
client sending #2: streaming
client sending #3: world
client received #1 from server: ack for 'hello'
client received #2 from server: ack for 'streaming'
client received #3 from server: ack for 'world'
```

## Smoke test

This script starts the server, runs the client against it, checks for expected output, and shuts the server down:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
PYTHONPATH=src python scripts/smoke_test.py
```

## Notes

- The generated files are committed locally so the demo is runnable after install.
- The server uses insecure local transport for simplicity.
- This is intentionally minimal and focused only on bidirectional streaming.
