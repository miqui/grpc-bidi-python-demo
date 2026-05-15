from __future__ import annotations

import argparse
import time
from collections.abc import Iterable, Sequence

import grpc

from grpc_bidi_python_demo.generated import chat_pb2, chat_pb2_grpc


def make_messages(
    room: str,
    sender: str,
    texts: Sequence[str],
    delay: float,
    linger: float,
) -> Iterable[chat_pb2.RoomMessage]:
    yield chat_pb2.RoomMessage(room=room, sender=sender, text="(joined)", sequence=0)
    for sequence, text in enumerate(texts, start=1):
        print(f"[{sender}] sending #{sequence}: {text}")
        yield chat_pb2.RoomMessage(room=room, sender=sender, text=text, sequence=sequence)
        if delay:
            time.sleep(delay)
    if linger:
        time.sleep(linger)



def run(
    target: str = "127.0.0.1:50053",
    room: str = "demo-room",
    sender: str = "alice",
    messages: Sequence[str] = (),
    delay: float = 0.2,
    linger: float = 1.0,
) -> None:
    with grpc.insecure_channel(target) as channel:
        stub = chat_pb2_grpc.ChatRoomServiceStub(channel)
        responses = stub.RoomChat(
            make_messages(room=room, sender=sender, texts=messages, delay=delay, linger=linger)
        )
        for response in responses:
            print(
                f"[{sender}] received room={response.room} from {response.sender} #{response.sequence}: {response.text}"
            )



def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="127.0.0.1:50053")
    parser.add_argument("--room", default="demo-room")
    parser.add_argument("--sender", default="alice")
    parser.add_argument("--delay", type=float, default=0.2)
    parser.add_argument("--linger", type=float, default=1.0)
    parser.add_argument("messages", nargs="*", help="chat messages to broadcast to the room")
    args = parser.parse_args()
    run(
        target=args.target,
        room=args.room,
        sender=args.sender,
        messages=args.messages,
        delay=args.delay,
        linger=args.linger,
    )


if __name__ == "__main__":
    main()
