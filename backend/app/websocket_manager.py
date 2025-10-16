from __future__ import annotations
from typing import Set, Any
from asyncio import Lock
from fastapi import WebSocket
import json


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: Set[WebSocket] = set()
        self._lock = Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.active_connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)

    async def broadcast_json(self, payload: Any) -> None:
        message = json.dumps(payload, default=str)
        async with self._lock:
            to_remove: list[WebSocket] = []
            for connection in list(self.active_connections):
                try:
                    await connection.send_text(message)
                except Exception:
                    to_remove.append(connection)
            for c in to_remove:
                try:
                    self.active_connections.remove(c)
                except KeyError:
                    pass


manager = ConnectionManager()
