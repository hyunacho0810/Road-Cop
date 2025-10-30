from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps.auth import get_current_station, CurrentStation
from app.schemas.dashboard import (
    DashboardMainResponse, CctvDetailResponse, CctvItem, TypeCount
)
from app.services.aggregation import station_meta_and_cctvs, station_today, cctv_today
from app.models import CCTV

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])

@router.get("/", response_model=DashboardMainResponse)
def get_dashboard_main(
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    st, cctvs_rows = station_meta_and_cctvs(db, me.id)
    if not st:
        raise HTTPException(status_code=404, detail="PoliceStation not found")

    total, by_type = station_today(db, me.id)

    cctvs = [CctvItem(**row) for row in cctvs_rows]
    return DashboardMainResponse(
        stationId=st.id,
        stationName=st.station_name,
        boundaryPolygon=st.boundary_polygon,
        cctvs=cctvs,
        todayTotal=total,
        todayByType=[TypeCount(**x) for x in by_type],
    )

@router.get("/{cctvId}", response_model=CctvDetailResponse)
def get_cctv_detail(
    cctvId: int = Path(...),
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    c = db.get(CCTV, cctvId)
    if not c or c.station_fk != me.id:
        # 존재하지 않거나 타 관할이면 같은 메시지로 흐림 처리
        raise HTTPException(status_code=404, detail="CCTV not found")

    total, by_type = cctv_today(db, cctvId)
    return CctvDetailResponse(
        cctvId=cctvId,
        todayTotal=total,
        todayByType=[TypeCount(**x) for x in by_type],
    )
