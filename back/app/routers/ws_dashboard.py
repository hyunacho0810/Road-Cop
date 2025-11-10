from __future__ import annotations
import os
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy import func, select, and_, outerjoin
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.timebox import today_range
from typing import List, Tuple, Dict, Any
from app.models import ViolationType, ViolationEvent, CCTV
from app.utils.ws_manager import ws_manager

router = APIRouter(prefix="/api/v1/ws", tags=["websocket"])
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"


@router.websocket("/{station_id}")
async def dashboard_ws(
    websocket: WebSocket,
    # token: str = Query(..., description="Access token (JWT)"),
    station_id: int,
    db: Session = Depends(get_db),
):
    # 1) 토큰 검증
    # try:
        # payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # if payload.get("type") != "access":
        #     await websocket.close(code=4401); return
        # station_id = payload.get("station_id")
        # if not station_id:
        #     await websocket.close(code=4401); return
    # except (ExpiredSignatureError, InvalidTokenError):
    #     await websocket.close(code=4401); return

    # 2) 접속 수락 및 채널 등록
    await ws_manager.connect(station_id, websocket)

    # 3) 최초 스냅샷(오늘 집계) 내려주기
    try:
        response = station_snapshot(db, station_id)

        await websocket.send_json({
            "type": "data",
            "payload": response,
        })
        await websocket.send_json({"type": "server", "payload": {"message": "connected"}})
    except Exception as e:
        # 스냅샷 에러 시에도 연결은 유지
        await websocket.send_json({"type": "server", "payload": {"message": str(e)}})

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
