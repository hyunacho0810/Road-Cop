from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import Optional
import math

from app.database import get_db
from app.utils.get_station import get_current_station, CurrentStation
from app.schemas.dashboard import (
    DashboardMainResponse, DashboardData, CctvDetailResponse, CctvItem, TypeCount, DashboardResult,
    CCTVResult, CCTVItem, CCTVData, CCTVEventResponse, MediaFileInfo,
    EventDetailResponse, EventDetailData, EventDetailResult
)

from app.models import CCTV, PoliceStation, ViolationEvent, ViolationType, Notice, MediaFile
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

@router.get("/{cctvId}", response_model=CCTVEventResponse)
def get_cctv_violations(
    cctvId: int = Path(..., description="CCTV ID"),
    page: int = Query(1, ge=1, description="페이지 번호"),
    size: int = Query(10, ge=5, le=30, description="페이지당 항목 수"),
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    """
    특정 CCTV ID에 대한 모든 위반 이벤트 목록 조회
    """
    # CCTV 존재 여부 확인 및 권한 검증
    cctv = db.get(CCTV, cctvId)
    if not cctv:
        raise HTTPException(status_code=404, detail="요청한 CCTV를 찾을 수 없습니다.")

    if cctv.station_fk != me.id:
        raise HTTPException(status_code=403, detail="해당 CCTV에 접근할 권한이 없습니다.")

    # 전체 항목 수 계산을 위한 쿼리
    total_count = db.query(func.count(ViolationEvent.id))\
        .filter(ViolationEvent.cctv_fk == cctv.id)\
        .scalar()

    # 페이지네이션 계산
    total_pages = math.ceil(total_count / size)
    offset = (page - 1) * size

    # 최대 페이지보다 큰 값 들어올 경우 오류 반환
    if page > total_pages:
        raise HTTPException(400, detail=f"최대 페이지 수를 초과했습니다. 최대 페이지: {total_pages}")

    # ViolationEvent, ViolationType 조인 쿼리
    query = db.query(
        ViolationEvent.id,
        ViolationType.code,
        ViolationEvent.license_plate,
        ViolationType.violation_name,
        ViolationEvent.detected_at
    ).join(
        ViolationType, ViolationEvent.type_fk == ViolationType.id
    ).filter(
        ViolationEvent.cctv_fk == cctv.id
    ).order_by(
        ViolationEvent.detected_at.desc()  # 최근 감지된 순으로 정렬
    ).offset(offset).limit(size)

    results = query.all()

    # 결과 변환
    items = []
    for result in results:
        violation_id, violation_code, car_number, violation_name, detected_at = result
        items.append(
            CCTVItem(
                violation_id=violation_id,
                violation_code=violation_code,
                car_number=car_number,
                violation_name=violation_name,
                detected_at=detected_at
            )
        )

    return CCTVEventResponse(
        data=CCTVData(
            result=CCTVResult(
                items=items,
                total=total_count,
                page=page,
                size=size,
                total_pages=total_pages
            )
        )
    )

@router.get("/{cctvId}/{violationId}")
def get_violation_details(
    cctvId: int = Path(..., description="CCTV ID"),
    violationId: int = Path(..., description="Violation ID"),
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    """
    특정 비정상주행 이벤트 상세 조회
    """
    # 존재 여부 확인 및 권한 검증
    cctv = db.get(CCTV, cctvId)
    if not cctv:
        raise HTTPException(status_code=404, detail="요청한 CCTV를 찾을 수 없습니다.")

    violation_event = db.get(ViolationEvent, violationId)
    if not violation_event:
        raise HTTPException(status_code=404, detail="요청한 비정상주행 이벤트를 찾을 수 없습니다.")

    if cctv.station_fk != me.id:
        raise HTTPException(status_code=403, detail="해당 CCTV에 접근할 권한이 없습니다.")

    # ViolationEvent, ViolationType, MediaFile 조인 쿼리
    media_files = db.query(
        MediaFile.file_type,
        MediaFile.file_path_s3,
        MediaFile.file_name
    ).filter(
        MediaFile.violation_fk == violation_event.id
    ).all()

    media = []
    for media_file in media_files:
        file_type, file_path_s3, file_name = media_file
        media.append(
            MediaFileInfo(
                file_type=file_type,
                file_path_s3=file_path_s3,
                file_name=file_name,
            )
        )

    item = db.query(
        ViolationType.code,
        ViolationEvent.license_plate,
        ViolationType.violation_name,
        ViolationEvent.detected_at,
        ViolationType.law,
    ).join(
        ViolationType, ViolationEvent.type_fk == ViolationType.id
    ).filter(
        ViolationEvent.id == violation_event.id
    ).first()

    # 결과 변환
    return EventDetailResponse(
        data=EventDetailData(
            result=EventDetailResult(
                code=item.code,
                car_number=item.license_plate,
                violation_name=item.violation_name,
                detected_at=item.detected_at,
                law=item.law,
                media=media,
            )
        )
    )