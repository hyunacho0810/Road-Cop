from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.get_station import get_current_station, CurrentStation
from app.schemas.dashboard import (
    DashboardMainResponse, DashboardData, CctvDetailResponse, CctvItem, TypeCount, DashboardResult
)

from app.models import CCTV, PoliceStation
from decimal import Decimal

def _decimal_to_float(v):
    return float(v) if isinstance(v, Decimal) else v

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

@router.get("/", response_model=DashboardMainResponse)
def get_dashboard_main(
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
    return DashboardMainResponse(
        data=DashboardData(
            result=DashboardResult(
                items=cctvs,
            )
        )
    )
