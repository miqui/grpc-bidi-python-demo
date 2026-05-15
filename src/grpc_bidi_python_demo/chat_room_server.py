from __future__ import annotations

import argparse
import queue
import threading
import time
from collections import defaultdict
from concurrent import futures
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

import grpc

from grpc_bidi_python_demo.generated import chat_pb2, chat_pb2_grpc


@dataclass
class Subscription:
    room: str
    sender: str
    queue: queue.Queue


class ChatRoomState:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: Dict[str, List[queue.Queue]] = defaultdict(list)

    def add(self, room: str, listener: queue.Queue) -> None:
        with self._lock:
            self._subscribers[room].append(listener)

    def remove(self, room: str, listener: queue.Queue) -> None:
        with self._lock:
            listeners = self._subscribers.get(room, [])
            if listener in listeners:
                listeners.remove(listener)
            if not listeners and room in self._subscribers:
                del self._subscribers[room]

    def broadcast(self, room: str, message: chat_pb2.RoomMessage) -> None:
        with self._lock:
            listeners = list(self._subscribers.get(room, []))
        for listener in listeners:
            listener.put(message)


class ChatRoomService(chat_pb2_grpc.ChatRoomServiceServicer):
    def __init__(self) -> None:
        self._state = ChatRoomState()

    def RoomChat(
        self,
        request_iterator: Iterable[chat_pb2.RoomMessage],
        context: grpc.ServicerContext,
    ) -> Iterable[chat_pb2.RoomMessage]:
        outgoing: queue.Queue = queue.Queue()
        subscription: Optional[Subscription] = None

        def consume_requests() -> None:
            nonlocal subscription
            try:
                for message in request_iterator:
                    if subscription is None:
                        subscription = Subscription(
                            room=message.room,
                            sender=message.sender,
                            queue=outgoing,
                        )
                        self._state.add(subscription.room, outgoing)
                        self._state.broadcast(
                            subscription.room,
                            chat_pb2.RoomMessage(
                                room=subscription.room,
                                sender="system",
                                text=f"{subscription.sender} joined",
                                sequence=0,
                            ),
                        )
                    print(
                        f"room={message.room} sender={message.sender} #{message.sequence}: {message.text}",
                        flush=True,
                    )
                    self._state.broadcast(message.room, message)
            finally:
                if subscription is not None:
                    self._state.broadcast(
                        subscription.room,
                        chat_pb2.RoomMessage(
                            room=subscription.room,
                            sender="system",
                            text=f"{subscription.sender} left",
                            sequence=0,
                        ),
                    )
                    self._state.remove(subscription.room, outgoing)
                outgoing.put(None)

        threading.Thread(target=consume_requests, daemon=True).start()

        while True:
            message = outgoing.get()
            if message is None:
                break
            yield message


class CombinedServer(chat_pb2_grpc.ChatServiceServicer, ChatRoomService):
    def __init__(self) -> None:
        ChatRoomService.__init__(self)

    def SayHello(
        self,
        request: chat_pb2.HelloRequest,
        context: grpc.ServicerContext,
    ) -> chat_pb2.HelloReply:
        name = request.name or "friend"
        return chat_pb2.HelloReply(message=f"Hello, {name}! from the chat-room server")

    def ChatStream(
        self,
        request_iterator: Iterable[chat_pb2.ChatMessage],
        context: grpc.ServicerContext,
    ) -> Iterable[chat_pb2.ChatMessage]:
        for message in request_iterator:
            yield chat_pb2.ChatMessage(
                sender="room-server",
                text=f"ack for '{message.text}'",
                sequence=message.sequence,
            )


def serve(host: str = "127.0.0.1", port: int = 50053) -> None:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=20))
    service = CombinedServer()
    chat_pb2_grpc.add_ChatServiceServicer_to_server(service, server)
    chat_pb2_grpc.add_ChatRoomServiceServicer_to_server(service, server)
    address = f"{host}:{port}"
    server.add_insecure_port(address)
    server.start()
    print(f"chat-room server listening on {address}", flush=True)
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        print("shutting down chat-room server", flush=True)
        server.stop(grace=1)



def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=50053)
    args = parser.parse_args()
    serve(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
