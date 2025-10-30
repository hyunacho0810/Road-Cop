# app/ws.py (같은 앱에 포함해도 됨)
from collections import defaultdict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .main import app #, get_session, CCTV

router = APIRouter()

class WSManager:
    def __init__(self):
        self._by_station: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, station_id: int, ws: WebSocket):
        await ws.accept()
        self._by_station[station_id].add(ws)

    def disconnect(self, station_id: int, ws: WebSocket):
        self._by_station[station_id].discard(ws)

    async def broadcast_station(self, station_id: int, message: dict):
        dead = []
        for ws in list(self._by_station.get(station_id, [])):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(station_id, ws)

manager = WSManager()

@router.websocket("/ws/dashboard")
async def dashboard_ws(
    websocket: WebSocket,
    stationId: int = Query(...),
):
    await manager.connect(stationId, websocket)
    try:
        while True:
            # 클라에서 ping/설정 등 받을 수 있음. 서버는 필요시 ignore
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(stationId, websocket)

app.include_router(router)
