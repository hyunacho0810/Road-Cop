from __future__ import annotations
import os, json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
import jwt
from jwt import InvalidTokenError, ExpiredSignatureError
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.ws_manager import ws_manager
from app.services.aggregation import station_today
from app.deps.auth import decode_access_token_raw  # 이미 만들어 둔 디코더

router = APIRouter()
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"

@router.websocket("/ws/dashboard")
async def dashboard_ws(
    websocket: WebSocket,
    token: str = Query(..., description="Access token (JWT)"),
    db: Session = Depends(get_db),
):
    # 1) 토큰 검증
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            await websocket.close(code=4401); return
        station_id = payload.get("station_id")
        if not station_id:
            await websocket.close(code=4401); return
    except (ExpiredSignatureError, InvalidTokenError):
        await websocket.close(code=4401); return

    # 2) 접속 수락 및 채널 등록
    await ws_manager.connect(station_id, websocket)

    # 3) 최초 스냅샷(오늘 집계) 내려주기
    try:
        total, by_type = station_today(db, station_id)
        await websocket.send_json({
            "type": "aggregate_snapshot",
            "payload": {
                "scope": "station",
                "stationId": station_id,
                "todayTotal": total,
                "todayByType": by_type
            }
        })
        # 선택: “connected” 알림
        await websocket.send_json({"type": "server_notice", "payload": {"level": "info", "message": "connected"}})
    except Exception as e:
        # 스냅샷 에러 시에도 연결은 유지
        await websocket.send_json({"type": "server_notice", "payload": {"level": "error", "message": str(e)}})

    # 4) 수신 루프 (클라 ping 등)
    try:
        while True:
            _ = await websocket.receive_text()  # 필요 없으면 무시
    except WebSocketDisconnect:
        ws_manager.disconnect(station_id, websocket)
    except Exception:
        ws_manager.disconnect(station_id, websocket)
        try:
            await websocket.close()
        except Exception:
            pass
