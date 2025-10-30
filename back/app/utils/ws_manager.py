from __future__ import annotations
from collections import defaultdict
from typing import Dict, Set
from fastapi import WebSocket

class WSManager:
    """
    station_id 별로 WebSocket 세션을 관리하고 브로드캐스트하는 매니저
    """
    def __init__(self) -> None:
        self._by_station: Dict[int, Set[WebSocket]] = defaultdict(set)

    async def connect(self, station_id: int, ws: WebSocket):
        await ws.accept()
        self._by_station[station_id].add(ws)

    def disconnect(self, station_id: int, ws: WebSocket):
        if station_id in self._by_station:
            self._by_station[station_id].discard(ws)
            if not self._by_station[station_id]:
                del self._by_station[station_id]

    async def broadcast_station(self, station_id: int, message: dict):
        dead = []
        for ws in list(self._by_station.get(station_id, [])):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(station_id, ws)

# 전역 인스턴스 (단일 프로세스 기준)
ws_manager = WSManager()
