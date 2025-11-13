# app/socketio_server.py
from __future__ import annotations
import socketio
from urllib.parse import parse_qs
from socketio.exceptions import ConnectionRefusedError

# CORS는 필요에 따라 조정
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=["http://localhost:5173", "https://k13a302.p.ssafy.io", "https://roadcop.store"],
)

# 1) 클라이언트 연결 시: stationId 쿼리 파라미터로 방 입장
@sio.event
async def connect(sid, environ, auth):
    """
    클라이언트는 다음처럼 연결:
        const socket = io("https://roadcop.store", {
        query: { stationId: 1 },
        transports: ["websocket"],
        })
    """
    try:
        query_string = environ.get("QUERY_STRING", "") or ""
        params = parse_qs(query_string)
        print(">>> [connect] params =", params)

        station_ids = params.get("stationId") or params.get("station_id")
        if not station_ids:
            # stationId 안 주면 연결 거부
            print(">>> [connect] NO stationId, reject")
            raise ConnectionRefusedError("stationId is required")

        station_id = int(station_ids[0])
        # 세션에 station_id 저장
        await sio.save_session(sid, {"station_id": station_id})

        room = f"station_{station_id}"
        # 연결 완료 메세지
        await sio.enter_room(sid, room)
        print(f">>> [connect] sid={sid} joined {room}")

    except Exception as e:
        print(">>> [connect] ERROR:", repr(e))
        raise ConnectionRefusedError(str(e))


@sio.event
async def disconnect(sid):
    """연결 종료 시 룸 정리"""
    session = await sio.get_session(sid)
    station_id = session.get("station_id") if session else None
    if station_id is not None:
        room = f"station_{station_id}"
        await sio.leave_room(sid, room)
