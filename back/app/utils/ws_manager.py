# app/utils/ws_manager.py
from __future__ import annotations
from typing import Dict, Any

from app.socket_server import sio   # Socket.IO 서버 인스턴스 가져오기

class WSManager:
    """
    예전에는 station_id마다 WebSocket 객체 set을 들고 있었지만,
    이제는 Socket.IO의 room 기능을 사용해 station별 방에 emit만 해주면 됨.
    """

    @staticmethod
    def _room_name(station_id: int) -> str:
        return f"station_{station_id}"

    async def broadcast_json(self, station_id: int, message: Dict[str, Any]):
        room = self._room_name(station_id)
        await sio.emit("message", message, room=room)

    async def broadcast_event(self, station_id: int, payload: Dict[str, Any]):
        """
        기존과 동일하게:
        {
          "type": "update",
          "payload": { ... }
        }
        형태로 내려주되 channel만 Socket.IO로 바뀜
        """
        room = self._room_name(station_id)
        print(f"WebSocket 전송: {payload}")
        await sio.emit(
            "update",
            {"type": "update", "payload": payload},
            room=room,
        )

ws_manager = WSManager()
