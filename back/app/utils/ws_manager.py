# app/utils/ws_manager.py
from __future__ import annotations
from typing import Dict, Any
import logging

from app.socket_server import sio   # Socket.IO 서버 인스턴스 가져오기

logger = logging.getLogger("uvicorn.error")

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
        message = {"type": "update", "payload": payload}
        
        # room에 연결된 클라이언트 수 확인
        try:
            # Socket.IO의 room 관리 기능 사용
            # sio.manager.rooms는 현재 연결된 room 정보를 담고 있음
            room_info = sio.manager.rooms.get(room, set())
            connected_clients = len(room_info) if room_info else 0
            logger.info(f"📡 [WSManager] 브로드캐스트 시도: room={room}, station_id={station_id}, connected_clients={connected_clients}, event=update")
            logger.info(f"📦 [WSManager] Payload: {payload}")
        except Exception as e:
            logger.warning(f"⚠️ [WSManager] Room 정보 확인 실패: {e}")
            connected_clients = 0
        
        try:
            await sio.emit(
                "update",
                message,
                room=room,
            )
            logger.info(f"✅ [WSManager] 브로드캐스트 성공: room={room}, connected_clients={connected_clients}")
        except Exception as e:
            logger.error(f"❌ [WSManager] 브로드캐스트 실패: room={room}, error={e}", exc_info=True)
            raise

ws_manager = WSManager()
