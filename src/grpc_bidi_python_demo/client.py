from __future__ import annotations

import argparse
import time
from typing import Iterable, Sequence

import grpc

from grpc_bidi_python_demo.generated import chat_pb2, chat_pb2_grpc


def make_messages(sender: str, texts: Sequence[str], delay: float) -> Iterable[chat_pb2.ChatMessage]:
    for sequence, text in enumerate(texts, start=1):
        print(f"client sending #{sequence}: {text}")
        yield chat_pb2.ChatMessage(sender=sender, text=text, sequence=sequence)
        if delay:
            time.sleep(delay)


def run(
    target: str = "127.0.0.1:50051",
    sender: str = "client",
    messages: Sequence[str] = ("hello", "from", "grpc"),
    delay: float = 0.2,
) -> None:
    with grpc.insecure_channel(target) as channel:
        stub = chat_pb2_grpc.ChatServiceStub(channel)
        responses = stub.ChatStream(make_messages(sender=sender, texts=messages, delay=delay))
        for response in responses:
            print(
                f"client received #{response.sequence} from {response.sender}: {response.text}"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="127.0.0.1:50051")
    parser.add_argument("--sender", default="client")
    parser.add_argument(
        "messages",
        nargs="*",
        default=["hello", "from", "grpc"],
        help="messages to send over the stream",
    )
    parser.add_argument("--delay", type=float, default=0.2)
    args = parser.parse_args()
    run(target=args.target, sender=args.sender, messages=args.messages, delay=args.delay)


if __name__ == "__main__":
    main()
