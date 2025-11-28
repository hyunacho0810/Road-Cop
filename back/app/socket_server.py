# app/socketio_server.py
from __future__ import annotations
import socketio
from urllib.parse import parse_qs
from socketio.exceptions import ConnectionRefusedError
import logging
import uuid
from app.utils.redis_utils import get_redis_url

logger = logging.getLogger("uvicorn.error")
INSTANCE_ID = uuid.uuid4().hex

# ========== Redis Manager 설정 ==========
redis_url = get_redis_url()  # 🔥 기존 Redis 설정 재사용

redis_manager = socketio.AsyncRedisManager(
    url=redis_url,
    write_only=False
)

logger.info(f"🔴 [Redis] Manager 초기화: instance={INSTANCE_ID}")

# ========== AsyncServer에 client_manager 추가 ==========
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=["http://localhost:5173", "https://k13a302.p.ssafy.io", "https://roadcop.store"],
    client_manager=redis_manager,  # 🔥 Redis Manager 연결
    logger=True,
    engineio_logger=False  # 너무 많은 로그 방지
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
        logger.info(f"🔌 [Socket] 연결 시도: sid={sid}, params={params}")

        station_ids = params.get("stationId") or params.get("station_id")
        if not station_ids:
            # stationId 안 주면 연결 거부
            logger.warning(f"❌ [Socket] 연결 거부: stationId 없음, sid={sid}")
            raise ConnectionRefusedError("stationId is required")

        station_id = int(station_ids[0])
        # 세션에 station_id 저장
        await sio.save_session(sid, {"station_id": station_id})

        room = f"station_{station_id}"
        # 연결 완료 메세지
        await sio.enter_room(sid, room)

        # room에 연결된 클라이언트 수 확인
        room_info = sio.manager.rooms.get(room, set())
        connected_count = len(room_info) if room_info else 0
        logger.info(f"✅ [Socket] 연결 성공: sid={sid}, station_id={station_id}, room={room}, room_clients={connected_count}")
        logger.info(f"🟢 WS CONNECT instance={INSTANCE_ID}, sid={sid}, room=station_{station_id}")

    except Exception as e:
        logger.error(f"❌ [Socket] 연결 실패: sid={sid}, error={e}", exc_info=True)
        raise ConnectionRefusedError(str(e))


@sio.event
async def disconnect(sid):
    """연결 종료 시 룸 정리"""
    try:
        session = await sio.get_session(sid)
        station_id = session.get("station_id") if session else None
        if station_id is not None:
            room = f"station_{station_id}"
            await sio.leave_room(sid, room)
            logger.info(f"🔌 [Socket] 연결 해제: sid={sid}, station_id={station_id}, room={room}")
        else:
            logger.warning(f"⚠️ [Socket] 연결 해제: sid={sid}, station_id 정보 없음")
    except Exception as e:
        logger.error(f"❌ [Socket] 연결 해제 중 오류: sid={sid}, error={e}", exc_info=True)
