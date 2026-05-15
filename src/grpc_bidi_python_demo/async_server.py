from __future__ import annotations

import argparse
import asyncio

import grpc

from grpc_bidi_python_demo.generated import chat_pb2, chat_pb2_grpc


class AsyncChatService(chat_pb2_grpc.ChatServiceServicer):
    async def SayHello(
        self,
        request: chat_pb2.HelloRequest,
        context: grpc.aio.ServicerContext,
    ) -> chat_pb2.HelloReply:
        name = request.name or "friend"
        print(f"async server unary request for {name}", flush=True)
        return chat_pb2.HelloReply(message=f"Hello, {name}! from the grpc.aio server")

    async def ChatStream(self, request_iterator, context):
        async for message in request_iterator:
            print(
                f"async server received #{message.sequence} from {message.sender}: {message.text}",
                flush=True,
            )
            yield chat_pb2.ChatMessage(
                sender="async-server",
                text=f"async ack for '{message.text}'",
                sequence=message.sequence,
            )


async def serve(host: str = "127.0.0.1", port: int = 50052) -> None:
    server = grpc.aio.server()
    chat_pb2_grpc.add_ChatServiceServicer_to_server(AsyncChatService(), server)
    address = f"{host}:{port}"
    server.add_insecure_port(address)
    await server.start()
    print(f"grpc.aio chat server listening on {address}", flush=True)
    try:
        await server.wait_for_termination()
    finally:
        await server.stop(grace=1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=50052)
    args = parser.parse_args()
    try:
        asyncio.run(serve(host=args.host, port=args.port))
    except KeyboardInterrupt:
        print("shutting down async server", flush=True)


if __name__ == "__main__":
    main()
