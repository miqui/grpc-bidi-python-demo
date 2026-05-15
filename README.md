# grpc-bidi-python-demo

A tiny educational Python project that demonstrates a few local gRPC patterns in one repo:

- a sync service with both **unary** and **bidirectional streaming** RPCs
- a separate **grpc.aio** asyncio variant
- a simple **multi-client chat-room** example using bidirectional streams

## Project layout

```text
grpc-bidi-python-demo/
├── proto/grpc_bidi_python_demo/generated/chat.proto
├── scripts/
│   ├── aio_smoke_test.py
│   ├── chat_room_smoke_test.py
│   ├── smoke_test.py
│   └── unary_bidi_smoke_test.py
├── src/grpc_bidi_python_demo/
│   ├── __init__.py
│   ├── async_client.py
│   ├── async_server.py
│   ├── chat_room_client.py
│   ├── chat_room_server.py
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

## 1) Original sync bidirectional stream

Start the sync server:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.server
```

Then run the sync client:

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

Smoke test:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
PYTHONPATH=src python scripts/smoke_test.py
```

## 2) Unary + bidi in the same service

The same `ChatService` now exposes both:

- `SayHello(HelloRequest) returns (HelloReply)`
- `ChatStream(stream ChatMessage) returns (stream ChatMessage)`

Run the same sync server as above, then call unary + streaming from one client command:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.client --hello "Unary Demo" red blue
```

Example output:

```text
client unary response: Hello, Unary Demo! from the sync gRPC server
client sending #1: red
client sending #2: blue
client received #1 from server: ack for 'red'
client received #2 from server: ack for 'blue'
```

Smoke test:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
PYTHONPATH=src python scripts/unary_bidi_smoke_test.py
```

## 3) grpc.aio asyncio variant

Start the async server:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.async_server
```

Run the async client:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.async_client --hello "Async Demo" alpha beta
```

Example output:

```text
async client unary response: Hello, Async Demo! from the grpc.aio server
async client sending #1: alpha
async client sending #2: beta
async client received #1 from async-server: async ack for 'alpha'
async client received #2 from async-server: async ack for 'beta'
```

Smoke test:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
PYTHONPATH=src python scripts/aio_smoke_test.py
```

## 4) Simple multi-client chat room

Start the chat-room server:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.chat_room_server
```

In separate terminals, join the same room with different senders:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.chat_room_client --room demo-room --sender alice --linger 5
```

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.chat_room_client --room demo-room --sender bob --linger 5
```

Send actual messages from another client:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
python -m grpc_bidi_python_demo.chat_room_client --room demo-room --sender carol --linger 1 "hi-room" "goodbye-room"
```

You should see join/leave notices and Carol's messages appear in the other clients.

Smoke test:

```bash
cd /Users/miqui/development/grpc-bidi-python-demo
. .venv/bin/activate
PYTHONPATH=src python scripts/chat_room_smoke_test.py
```

## Notes

- The generated files are committed locally so the demo is runnable after install.
- All examples use insecure local transport for simplicity.
- The chat-room example is intentionally lightweight: one process, in-memory room subscriptions, no auth, no persistence.
