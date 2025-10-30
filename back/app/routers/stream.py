from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps.auth import get_current_station, CurrentStation
from app.schemas.dashboard import StreamUrlResponse
from app.services.stream_url import build_signed_hls_url
from app.models import CCTV

router = APIRouter(prefix="/api/v1/cctvs", tags=["stream"])

@router.get("/{cctvId}/stream-url", response_model=StreamUrlResponse)
def get_stream_url(
    cctvId: int = Path(...),
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    c = db.get(CCTV, cctvId)
    if not c or c.station_fk != me.id:
        raise HTTPException(status_code=404, detail="CCTV not found")

    # 외부 미디어 서버 키: external_key 사용 가정
    if not c.external_key:
        raise HTTPException(status_code=404, detail="Stream not configured")

    url, exp = build_signed_hls_url(c.external_key)
    return StreamUrlResponse(url=url, expiresAt=exp)
