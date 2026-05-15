from __future__ import annotations

import argparse
import asyncio
from typing import AsyncIterator, Optional, Sequence

import grpc

from grpc_bidi_python_demo.generated import chat_pb2, chat_pb2_grpc


async def make_messages(
    sender: str,
    texts: Sequence[str],
    delay: float,
) -> AsyncIterator[chat_pb2.ChatMessage]:
    for sequence, text in enumerate(texts, start=1):
        print(f"async client sending #{sequence}: {text}")
        yield chat_pb2.ChatMessage(sender=sender, text=text, sequence=sequence)
        if delay:
            await asyncio.sleep(delay)


async def run(
    target: str = "127.0.0.1:50052",
    sender: str = "async-client",
    messages: Sequence[str] = ("hello", "from", "grpc.aio"),
    delay: float = 0.2,
    hello_name: Optional[str] = None,
) -> None:
    async with grpc.aio.insecure_channel(target) as channel:
        stub = chat_pb2_grpc.ChatServiceStub(channel)
        if hello_name:
            unary_response = await stub.SayHello(chat_pb2.HelloRequest(name=hello_name))
            print(f"async client unary response: {unary_response.message}")
        responses = stub.ChatStream(make_messages(sender=sender, texts=messages, delay=delay))
        async for response in responses:
            print(
                f"async client received #{response.sequence} from {response.sender}: {response.text}"
            )



def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="127.0.0.1:50052")
    parser.add_argument("--sender", default="async-client")
    parser.add_argument("--hello", help="run the unary SayHello RPC before the stream")
    parser.add_argument(
        "messages",
        nargs="*",
        default=["hello", "from", "grpc.aio"],
        help="messages to send over the stream",
    )
    parser.add_argument("--delay", type=float, default=0.2)
    args = parser.parse_args()
    asyncio.run(
        run(
            target=args.target,
            sender=args.sender,
            messages=args.messages,
            delay=args.delay,
            hello_name=args.hello,
        )
    )


if __name__ == "__main__":
    main()
