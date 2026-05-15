from __future__ import annotations

import argparse
import time
from concurrent import futures
from typing import Iterable

import grpc

from grpc_bidi_python_demo.generated import chat_pb2, chat_pb2_grpc


class ChatService(chat_pb2_grpc.ChatServiceServicer):
    def SayHello(
        self,
        request: chat_pb2.HelloRequest,
        context: grpc.ServicerContext,
    ) -> chat_pb2.HelloReply:
        name = request.name or "friend"
        print(f"server unary request for {name}", flush=True)
        return chat_pb2.HelloReply(message=f"Hello, {name}! from the sync gRPC server")

    def ChatStream(
        self,
        request_iterator: Iterable[chat_pb2.ChatMessage],
        context: grpc.ServicerContext,
    ) -> Iterable[chat_pb2.ChatMessage]:
        for message in request_iterator:
            print(
                f"server received #{message.sequence} from {message.sender}: {message.text}",
                flush=True,
            )
            yield chat_pb2.ChatMessage(
                sender="server",
                text=f"ack for '{message.text}'",
                sequence=message.sequence,
            )


def serve(host: str = "127.0.0.1", port: int = 50051) -> None:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    chat_pb2_grpc.add_ChatServiceServicer_to_server(ChatService(), server)
    address = f"{host}:{port}"
    server.add_insecure_port(address)
    server.start()
    print(f"sync gRPC chat server listening on {address}", flush=True)
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        print("shutting down sync server", flush=True)
        server.stop(grace=1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=50051)
    args = parser.parse_args()
    serve(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
