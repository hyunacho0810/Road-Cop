# app/utils/ws_manager.py
from __future__ import annotations
from typing import Dict, Set
from fastapi import WebSocket
import anyio

class WSManager:
    def __init__(self):
        # station_id -> set(WebSocket)
        self._groups: Dict[int, Set[WebSocket]] = {}
        self._lock = anyio.Lock()

    async def connect(self, station_id: int, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            self._groups.setdefault(station_id, set()).add(websocket)

    def disconnect(self, station_id: int, websocket: WebSocket):
        group = self._groups.get(station_id)
        if group and websocket in group:
            group.remove(websocket)
            if not group:
                self._groups.pop(station_id, None)

    async def broadcast_json(self, station_id: int, message: dict):
        """
        해당 station_id에 연결된 모든 소켓으로 JSON 전송.
        죽은 연결은 정리.
        """
        async with self._lock:
            group = self._groups.get(station_id, set()).copy()

        dead = []
        for ws in group:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(station_id, ws)

    async def broadcast_event(self, station_id: int, payload: dict):
        """이벤트 푸시용 편의 메서드"""
        await self.broadcast_json(station_id, {"type": "event", "payload": payload})

    async def broadcast_snapshot(self, station_id: int, payload: dict):
        """스냅샷(집계) 갱신 푸시"""
        await self.broadcast_json(station_id, {"type": "data", "payload": payload})


ws_manager = WSManager()
