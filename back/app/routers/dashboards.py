from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.database import get_db
from app.utils.auth_utils import get_current_station, CurrentStation
from app.schemas.dashboard import DashboardResponse, DashboardData, CctvItem
from app.schemas.base_schema import ErrorResponse

from app.models import CCTV, PoliceStation
from decimal import Decimal

def _decimal_to_float(v):
    return float(v) if isinstance(v, Decimal) else v

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

@router.get("/",
            status_code=200,
            response_model=DashboardResponse,
            responses={
                404: {"model": ErrorResponse, "description": "경찰서 없음"},
            })
def get_dashboard(
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    """
    대시보드 지도에 나타낼 CCTV 목록
    """
    st = db.get(PoliceStation, me.id)
    if not st:
        raise HTTPException(status_code=404, detail="요청한 경찰서 코드 데이터를 찾을 수 없습니다.")
    rows = (
        db.query(CCTV.id, CCTV.cctv_name, CCTV.x_coord, CCTV.y_coord, CCTV.external_kind, CCTV.external_key,
                 CCTV.address)
        .filter(CCTV.station_fk == me.id)
        .all()
        )
    cctvs_rows = [
        {
            "id": r[0],
            "name": r[1],
            "x_coord": _decimal_to_float(r[2]),
            "y_coord": _decimal_to_float(r[3]),
            "external_kind": r[4],
            "external_key": r[5],
            "address": r[6],
        } for r in rows
    ]
    cctvs = [CctvItem(**row) for row in cctvs_rows]
    return DashboardResponse(
        data=DashboardData(
            items=cctvs,
        )
    )
