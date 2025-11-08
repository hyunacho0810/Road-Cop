# app/routers/violations.py
from fastapi import APIRouter, HTTPException, Header, Depends, Query, Path
from sqlalchemy.orm import Session, joinedload
import os
import math
from dotenv import load_dotenv
import boto3
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from app.utils.auth_utils import CurrentStation, get_current_station
from app.utils.ws_manager import ws_manager
from app.utils.timebox import today_range
from typing import Optional

load_dotenv()

from app.database import get_db
from app.models import CCTV, ViolationType, ViolationEvent, MediaFile, Notice, ViolationEvent, MediaFile, VideoQR
from app.utils.auth_utils import verify_cctv_token
from app.schemas.violation import (
    CreateViolationRequest,
    CreateViolationResponse,
    CreateViolationData,
    UploadUrls,
    UploadUrlInfo,
    ViolationInfo,
    CompleteUploadResponse,
    CompleteUploadData,
    SearchViolationResponse,
    SearchViolationData,
    CCTVEventData,
    CCTVEventResponse,
    CCTVEventItem,
    ViolationDetailData,
    ViolationDetailResponse,
)
from app.schemas.base_schema import ErrorResponse, COMMON_RESPONSES

router = APIRouter(prefix="/api/v1/violations", tags=["violations"])
region = os.getenv("AWS_REGION")
aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
bucket_name = os.getenv("S3_BUCKET_NAME")

@router.get(
    "/",
    status_code=200,
    response_model=CCTVEventResponse,
    responses={
        **COMMON_RESPONSES,
        400: {"model": ErrorResponse, "description": "최대 페이지 수 초과"},
        403: {"model": ErrorResponse, "description": "CCTV 접근 권한 없음"},
        404: {"model": ErrorResponse, "description": "존재하지 않는 CCTV"}
    }
)
def get_cctv_violations(
        cctvId: Optional[int] = Query(None, description="CCTV ID, null이면 전체 CCTV 조회"),
        page: int = Query(1, ge=1, description="페이지 번호"),
        size: int = Query(10, ge=5, le=30, description="페이지당 항목 수"),
        me: CurrentStation = Depends(get_current_station),
        db: Session = Depends(get_db),
):
    """
    오늘 해당 경찰서의 CCTV에서 발생한 오늘의 비정상주행 이벤트 불러오기
    1. 경찰서의 특정 CCTV 조회
    2. 오늘 날짜의 위반 이벤트 조회
    3. 위반 정보와 함께 반환
    """
    start, now = today_range()

    # CCTV 존재 여부 확인 및 권한 검증
    query_filter = []
    if cctvId:
        cctv = db.get(CCTV, cctvId)
        if not cctv:
            raise HTTPException(status_code=404, detail="요청한 CCTV를 찾을 수 없습니다.")
        if cctv.station_fk != me.id:
            raise HTTPException(status_code=403, detail="해당 CCTV에 접근할 권한이 없습니다.")

        query_filter.append(ViolationEvent.cctv_fk == cctvId)

    # 공통 필터 추가
    query_filter.extend([
        ViolationEvent.detected_at >= start,
        ViolationEvent.detected_at <= now
    ])

    # 쿼리 최적화: 한 번의 쿼리로 count와 데이터 가져오기
    query = db.query(
        ViolationEvent.id,
        ViolationType.code,
        ViolationEvent.license_plate,
        ViolationType.violation_name,
        ViolationEvent.detected_at,
        Notice.notice_number
    ).join(
        ViolationType, ViolationEvent.type_fk == ViolationType.id
    ).join(
        Notice, ViolationEvent.id == Notice.violation_fk
    ).filter(*query_filter)

    # 총 개수 계산
    total_count = query.count()

    # 페이지네이션 계산
    total_pages = math.ceil(total_count / size)
    offset = (page - 1) * size

    # 최대 페이지보다 큰 값 들어올 경우 오류 반환
    if page > total_pages:
        raise HTTPException(400, detail=f"최대 페이지 수를 초과했습니다. 최대 페이지: {total_pages}")

    # 결과 쿼리
    results = query.order_by(
        ViolationEvent.detected_at.desc()  # 최근 감지된 순으로 정렬
    ).offset(offset).limit(size).all()

    # 결과 변환
    items = [
        CCTVEventItem(
            violation_id=result.id,
            notice_number=result.notice_number,
            violation_code=result.code,
            car_number=result.license_plate,
            violation_name=result.violation_name,
            detected_at=result.detected_at
        ) for result in results
    ]

    return CCTVEventResponse(
        data=CCTVEventData(
            items=items,
            total=total_count,
            page=page,
            size=size,
            total_pages=total_pages
        )
    )

@router.get("/{violationId}",
            status_code=200,
            response_model=ViolationDetailResponse,
            responses={
                **COMMON_RESPONSES,
                404: {"model": ErrorResponse, "description": "존재하지 않는 CCTV"}
            }
)
def get_violation_details(
        violationId: int = Path(..., description="Violation ID"),
        me: CurrentStation = Depends(get_current_station),
        db: Session = Depends(get_db),
):
    """
    특정 비정상주행 이벤트 상세 조회
    """
    # 최적화된 쿼리: 한 번의 조인으로 모든 정보 가져오기
    violation_query = db.query(
        ViolationEvent,
        ViolationType,
        MediaFile
    ).join(
        ViolationType, ViolationEvent.type_fk == ViolationType.id
    ).outerjoin(
        MediaFile, MediaFile.violation_fk == ViolationEvent.id
    ).filter(
        ViolationEvent.id == violationId
    )

    # 결과 가져오기
    results = violation_query.all()

    # 결과 없을 경우 예외 처리
    if not results:
        raise HTTPException(status_code=404, detail="요청한 비정상주행 이벤트를 찾을 수 없습니다.")

    # 미디어 파일 정리
    media = {}
    first_result = results[0]
    violation_event = first_result[0]
    violation_type = first_result[1]

    for result in results:
        media_file = result[2]
        if media_file and media_file.file_type and media_file.file_path_s3:
            media[media_file.file_type] = media_file.file_path_s3

    # 결과 변환
    return ViolationDetailResponse(
        data=ViolationDetailData(
            car_number=violation_event.license_plate,
            code=violation_type.code,
            violation_name=violation_type.violation_name,
            detected_at=violation_event.detected_at,
            law=violation_type.law,
            media_files=media,
        )
    )

@router.get(
    "/search",
    response_model=SearchViolationResponse,
    responses={
        **COMMON_RESPONSES,
        404: {"model": ErrorResponse, "description": "고지서 없음"}
    }
)
async def search_violations(
        noticeNumber: str,  # camelCase
        me: CurrentStation = Depends(get_current_station),
        db: Session = Depends(get_db)
):
    """
    고지서 번호로 위반 이벤트 검색

    Query Parameters:
    - noticeNumber: 고지서 번호 (예: NT-2025-000001)
    """
    # Notice 조회 (violation_event, media_file, video_qr 조인)
    notice = db.query(Notice).options(
        joinedload(Notice.violation_event).joinedload(ViolationEvent.violation_type),
        joinedload(Notice.violation_event).joinedload(ViolationEvent.media_file),
        joinedload(Notice.video_qr)
    ).filter(Notice.notice_number == noticeNumber).first()

    if not notice:
        raise HTTPException(404, "해당 고지서를 찾을 수 없습니다.")

    violation = notice.violation_event

    # 미디어 파일 URL 구성
    media = {}
    for media in violation.media_file:
        file_type, file_path_s3 = media
        media[file_type] = file_path_s3

    return SearchViolationResponse(
        success=True,
        data=SearchViolationData(
            violation_id=violation.id,
            notice_id=notice.id,
            notice_number=notice.notice_number,
            license_plate=violation.license_plate,
            violation_type=violation.violation_type.violation_name,
            fine_amount=violation.violation_type.fine_amount,
            detected_at=violation.detected_at.replace(tzinfo=timezone.utc).isoformat(),
            due_date=notice.due_date.isoformat() if notice.due_date else None,
            status=violation.status,
            media_files=media
        )
    )

"""
def generate_notice_number(db: Session, year: int) -> str:
    # 해당 연도 마지막 번호 조회
    last_notice = db.query(Notice)\
        .filter(Notice.notice_number.like(f"RN-{year}-%"))\
        .order_by(Notice.id.desc())\
        .first()
    
    if last_notice:
        last_num = int(last_notice.notice_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    
    return f"RN-{year}-{new_num:06d}"
"""