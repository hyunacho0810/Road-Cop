from __future__ import annotations
import os
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy import func, select, and_, outerjoin
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.ws_manager import ws_manager
from app.utils.timebox import today_range_kst_to_utc
from typing import List, Tuple, Dict, Any
from app.models import ViolationType, ViolationEvent, CCTV

router = APIRouter(prefix="/api/v1/ws", tags=["websocket"])
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"

def station_snapshot(db: Session, station_id: int) -> Dict[str, Any]:
    """
    반환 스키마:
    {
      "station": {
        "todayTotal": int,
        "todayByType": [ { "typeCode": str, "typeName": str, "count": int }, ... ]
      },
      "perCctv": {
        "totals": [ { "cctvId": int, "count": int }, ... ],
        "byType": { <cctvId>: [ {typeCode, typeName, count}, ... ], ... }
      }
    }
    """
    start_utc, end_utc = today_range_kst_to_utc()

    # ---------- (1) 이 station의 오늘 전체 이벤트 수 ----------
    station_total_stmt = (
        select(func.count(ViolationEvent.id))
        .select_from(ViolationEvent)
        .join(CCTV, CCTV.id == ViolationEvent.cctv_fk)
        .where(
            CCTV.station_fk == station_id,
            ViolationEvent.detected_at >= start_utc,
            ViolationEvent.detected_at < end_utc,
        )
    )
    station_total = db.execute(station_total_stmt).scalar_one() or 0

    # ---------- (2) 이 station의 오늘 violation type별 이벤트 수 ----------
    station_by_type_stmt = (
        select(
            ViolationType.code,
            ViolationType.violation_name,
            func.count(ViolationEvent.id),
        )
        .select_from(ViolationType)
        .join(
            ViolationEvent,
            and_(
                ViolationEvent.type_fk == ViolationType.id,
                ViolationEvent.detected_at >= start_utc,
                ViolationEvent.detected_at < end_utc,
            ),
        )
        .join(CCTV, CCTV.id == ViolationEvent.cctv_fk)
        .where(CCTV.station_fk == station_id)
        .group_by(ViolationType.code, ViolationType.violation_name)
    )
    station_by_type_rows = db.execute(station_by_type_stmt).all()
    station_by_type = [
        {"typeCode": code, "typeName": name, "count": cnt}
        for code, name, cnt in station_by_type_rows
    ]

    # ---------- (3) 각 CCTV의 전체 이벤트 수 (0건 CCTV 포함) ----------
    # CCTV LEFT JOIN ViolationEvent (시간 조건은 ON 절에 넣어야 OUTER JOIN이 유지됨)
    cctv_totals_stmt = (
        select(
            CCTV.id.label("cctvId"),
            func.coalesce(func.count(ViolationEvent.id), 0).label("count"),
        )
        .select_from(
            outerjoin(
                CCTV,
                ViolationEvent,
                and_(
                    ViolationEvent.cctv_fk == CCTV.id,
                    ViolationEvent.detected_at >= start_utc,
                    ViolationEvent.detected_at < end_utc,
                ),
            )
        )
        .where(CCTV.station_fk == station_id)
        .group_by(CCTV.id)
        .order_by(CCTV.id)
    )
    cctv_totals = [
        {"cctvId": cid, "count": cnt}
        for cid, cnt in db.execute(cctv_totals_stmt).all()
    ]

    # ---------- (4) 각 CCTV의 violation type별 이벤트 수 (이벤트 있는 타입만) ----------
    cctv_by_type_stmt = (
        select(
            ViolationEvent.cctv_fk.label("cctvId"),
            ViolationType.code,
            ViolationType.violation_name,
            func.count(ViolationEvent.id).label("count"),
        )
        .select_from(ViolationEvent)
        .join(ViolationType, ViolationType.id == ViolationEvent.type_fk)
        .join(CCTV, CCTV.id == ViolationEvent.cctv_fk)
        .where(
            CCTV.station_fk == station_id,
            ViolationEvent.detected_at >= start_utc,
            ViolationEvent.detected_at < end_utc,
        )
        .group_by(ViolationEvent.cctv_fk, ViolationType.code, ViolationType.violation_name)
        .order_by(ViolationEvent.cctv_fk)
    )
    rows = db.execute(cctv_by_type_stmt).all()
    per_cctv_by_type: Dict[int, List[Dict[str, Any]]] = {}
    for cctv_id, code, name, cnt in rows:
        per_cctv_by_type.setdefault(cctv_id, []).append(
            {"typeCode": code, "typeName": name, "count": cnt}
        )

    return {
        "station": {
            "todayTotal": station_total,
            "todayByType": station_by_type,
        },
        "perCctv": {
            "totals": cctv_totals,
            "byType": per_cctv_by_type,
        },
    }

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
            "type": "aggregate_snapshot",
            "payload": response,
        })
        await websocket.send_json({"type": "server_notice", "payload": {"message": "connected"}})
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
