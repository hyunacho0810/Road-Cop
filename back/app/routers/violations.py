# app/routers/violations.py
from fastapi import (
    APIRouter, HTTPException, Header, Depends, Query, Path,
    Security, HTTPException, status
)

from sqlalchemy.orm import Session, joinedload
import math
from botocore.exceptions import ClientError
import logging

from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select
from app.utils.auth_utils import CurrentStation, get_current_station, generate_qr_token
from app.utils.ws_manager import ws_manager
from app.utils.timebox import today_range
from app.utils.redis_utils import invalidate_station_snapshot

from app.database import get_db
from app.models import CCTV, ViolationType, ViolationEvent, MediaFile, Notice, VideoQR, CarInfo
from app.utils.auth_utils import verify_cctv_token
from app.utils.violation_utils import verify_device_token, generate_notice_number, device_token_header
from app.schemas.violation import (
    CreateViolationRequest,
    CreateViolationResponse,
    CreateViolationData,
    UploadUrls,
    UploadUrlInfo,
    ViolationInfo,
    SearchViolationResponse,
    SearchViolationData,
    CctvViolationData,
    CctvViolationResponse,
    CctvViolationItem,
    ViolationDetailData,
    ViolationDetailResponse,
)
from app.schemas.base_schema import ErrorResponse, COMMON_RESPONSES
from app.services.s3_service import S3Service
from app.services.video_transcoder import VideoTranscoder

router = APIRouter(prefix="/api/v1/violations", tags=["violations"])

s3_service = S3Service()
video_transcoder = VideoTranscoder(s3_service)
logger = logging.getLogger("uvicorn.error")


@router.post(
    "",
    status_code=201,
    response_model=CreateViolationResponse,
    responses={
        403: {"model": ErrorResponse, "description": "토큰 불일치"},
        404: {"model": ErrorResponse, "description": "CCTV 없음 또는 위반 유형 없음"},
        409: {"model": ErrorResponse, "description": "중복 이벤트"},
        413: {"model": ErrorResponse, "description": "파일 크기 초과"}
    }
)
async def create_violation_event(
        request: CreateViolationRequest,
        payload: dict = Depends(verify_device_token),
        db: Session = Depends(get_db)
):
    """
    이상 주행 이벤트 생성 및 S3 업로드 URL 반환

    1. 토큰 검증
    2. CCTV 검증
    3. 중복 체크
    4. DB 저장
    5. presigned URL 생성
    6. WebSocket 알림
    """

    # 1. 디바이스 토큰 검증
    cctv_id = payload["cctv_id"]

    # 2. 토큰의 CCTV ID와 요청의 CCTV ID 일치 확인
    if cctv_id != request.cctv_id:
        raise HTTPException(status_code=403, detail="해당 이벤트에 대한 권한이 없습니다.")

    # 3. DB에서 CCTV 존재 및 활성화 확인
    cctv = db.query(CCTV).filter(CCTV.id == cctv_id).first()
    if not cctv or not cctv.is_active:
        raise HTTPException(status_code=404, detail="활성화된 CCTV를 찾을 수 없습니다.")

    # 4. CCTV 마지막 통신 시각 업데이트
    cctv.last_heartbeat = datetime.now(timezone.utc)

    # 5. 위반 유형 조회
    violation_type = db.query(ViolationType).filter(
        ViolationType.code == request.violation_type_code
    ).first()
    if not violation_type:
        raise HTTPException(404, "위반 유형을 찾을 수 없습니다.")

    # 6. 파일 크기 검증
    if request.video_size > 50 * 1024 * 1024:  # 50MB
        raise HTTPException(413, "영상 파일은 50MB 이하여야 합니다.")

    # 7. 중복 체크 (2분 이내 동일 차량)
    detected_time = datetime.fromisoformat(request.detected_at.replace('Z', '+00:00'))
    time_threshold = detected_time - timedelta(minutes=2)

    duplicate = db.query(ViolationEvent).filter(
        ViolationEvent.license_plate == request.license_plate,
        ViolationEvent.type_fk == violation_type.id,
        ViolationEvent.cctv_fk == request.cctv_id,
        ViolationEvent.detected_at >= time_threshold,
        ViolationEvent.detected_at <= detected_time
    ).first()

    if duplicate:
        raise HTTPException(409, "중복된 이벤트입니다.")

    # 8. 위반 이벤트 생성 (status: 'PENDING')
    violation_event = ViolationEvent(
        cctv_fk=request.cctv_id,
        type_fk=violation_type.id,
        license_plate=request.license_plate,
        detected_at=detected_time,
        status='PENDING',
        expiration_date=detected_time + timedelta(days=30),
        created_at=datetime.now(timezone.utc)
    )
    db.add(violation_event)
    db.flush()

    violation_id = violation_event.id
    # 9. S3 경로 생성
    date_path = (detected_time + timedelta(days=30)).strftime('%Y/%m/%d')
    file_path_head = f"{date_path}/violation_{violation_id}"

    video_key = f"{file_path_head}_video.mp4"
    scene_key = f"{file_path_head}_scene.jpg"
    plate_key = f"{file_path_head}_plate.jpg"
    car_key = f"{file_path_head}_car.jpg"

    # 10. Pre-signed URL 생성 (기본 10분 유효)
    video_upload_url = s3_service.generate_upload_url(
        object_key=video_key,
        expiration=600,
        content_type="video/mp4",
    )
    scene_upload_url = s3_service.generate_upload_url(
        object_key=scene_key,
        expiration=600,
        content_type="image/jpeg",
    )
    plate_upload_url = s3_service.generate_upload_url(
        object_key=plate_key,
        expiration=600,
        content_type="image/jpeg",
    )
    car_upload_url = s3_service.generate_upload_url(
        object_key=car_key,
        expiration=600,
        content_type="image/jpeg",
    )
    now_utc = datetime.now(timezone.utc)

    # 11 . 미디어 파일 메타데이터 생성
    media_files = [
        MediaFile(
            violation_fk=violation_id,
            file_type='VIDEO',
            file_path_s3=video_key,
            file_size=request.video_size,
            created_at=now_utc
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='SCENE_IMG',
            file_path_s3=scene_key,
            file_size=request.scene_image_size,
            created_at=now_utc
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='PLATE_IMG',
            file_path_s3=plate_key,
            file_size=request.plate_image_size,
            created_at=now_utc
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='CAR_IMG',
            file_path_s3=car_key,
            file_size=request.car_image_size,
            created_at=now_utc
        )
    ]

    db.add_all(media_files)
    db.commit()

    # 12. WebSocket 실시간 알림 ====================
    start_utc, end_utc = today_range()
    station_by_type_stmt = (
                select(
                    ViolationType.code,
                    ViolationType.violation_name,
                    func.count(ViolationEvent.id).label("count"),
                )
                .select_from(ViolationEvent)
                .join(ViolationType)
                .join(CCTV)
                .where(
                    CCTV.station_fk == cctv.station_fk,
                    ViolationEvent.detected_at >= start_utc,
                    ViolationEvent.detected_at < end_utc,
                )
                .group_by(ViolationType.code, ViolationType.violation_name)
            )

    station_by_type_rows = db.execute(station_by_type_stmt).all()
    for code, name, cnt in station_by_type_rows:
        print(code, name, cnt)
    today_by_type = [
        {"typeCode": code, "typeName": name, "count": cnt} for code, name, cnt in station_by_type_rows
    ]

    updated_total = 0
    updated_by_type = {}
    for item in today_by_type:
        updated_total += item["count"]
        if item["typeCode"] == violation_type.code:
            updated_by_type = item

    # ---------- (2) CCTV violation type별 카운트 ----------
    cctv_by_type_stmt = (
        select(
                ViolationEvent.cctv_fk.label("cctv_id"),
                ViolationType.code,
                ViolationType.violation_name,
                func.count(ViolationEvent.id).label("count"),
            )
            .select_from(ViolationEvent)
            .join(ViolationType, ViolationType.id == ViolationEvent.type_fk)
            .where(
                ViolationEvent.cctv_fk == cctv_id,
                ViolationEvent.detected_at >= start_utc,
                ViolationEvent.detected_at < end_utc,
            )
            .group_by(
                ViolationEvent.cctv_fk,
                ViolationType.code,
                ViolationType.violation_name,
            )
        )

    cctv_rows = db.execute(cctv_by_type_stmt).all()
    cctv_item = {}
    updated_cctv_total = 0
    for cctv_id, code, name, cnt in cctv_rows:
        updated_cctv_total += cnt
        if code == violation_type.code:
            cctv_item["byType"] = {"typeCode": code, "typeName": name, "count": cnt}
    cctv_item["total"] = updated_cctv_total
    cctv_item["id"] = cctv_id

    payload = {
                "todayTotal": updated_total,
                "todayByType": updated_by_type,
                "updatedCctv": cctv_item,
    }

    # 🔥 캐시 무효화 (중요!)
    invalidate_station_snapshot(cctv.station_fk)

    # Socket.IO 브로드캐스트
    await ws_manager.broadcast_event(
        station_id=cctv.station_fk,
        payload=payload,
    )

    # 13. 응답 (스키마 사용)
    return CreateViolationResponse(
        success=True,
        data=CreateViolationData(
            violation_id=violation_id,
            status="PENDING",
            expires_at=(now_utc + timedelta(hours=1)).isoformat().replace("+00:00", "Z"),
            uploads=UploadUrls(
                video=UploadUrlInfo(
                    upload_url=video_upload_url,
                    s3_key=video_key,
                    file_id=media_files[0].id,
                    expires_at=3600
                ),
                scene_image=UploadUrlInfo(
                    upload_url=scene_upload_url,
                    s3_key=scene_key,
                    file_id=media_files[1].id,
                    expires_at=3600
                ),
                plate_image=UploadUrlInfo(
                    upload_url=plate_upload_url,
                    s3_key=plate_key,
                    file_id=media_files[2].id,
                    expires_at=3600
                ),
                car_image=UploadUrlInfo(
                    upload_url=car_upload_url,
                    s3_key=car_key,
                    file_id=media_files[3].id,
                    expires_at=3600
                )
            ),
            violation=ViolationInfo(
                type=violation_type.violation_name,
                fine_amount=violation_type.fine_amount
            ),
            created_at=violation_event.created_at.isoformat() + "Z"
        )
    )

@router.get(
    "",
    status_code=200,
    response_model=CctvViolationResponse,
    responses={
        **COMMON_RESPONSES,
        400: {"model": ErrorResponse, "description": "최대 페이지 수 초과"},
        403: {"model": ErrorResponse, "description": "CCTV 접근 권한 없음"},
        404: {"model": ErrorResponse, "description": "존재하지 않는 CCTV"}
    }
)
def get_cctv_violations(
        cctvId: int = Query(..., description="CCTV ID"),
        page: int = Query(1, ge=1, description="페이지 번호"),
        size: int = Query(10, ge=5, le=30, description="페이지당 항목 수"),
        me: CurrentStation = Depends(get_current_station),
        db: Session = Depends(get_db),
):
    """
    경찰서 관할구역 내 CCTV에서 발생한 오늘의 비정상주행 이벤트 불러오기
    1. 권한 검증: 해당 경찰서 관할 CCTV만 조회 가능
    2. 오늘 날짜 필터링
    3. 위반 정보와 함께 반환 (페이지네이션 지원, PENDING 지원)
    """
    start, now = today_range()

    # 1. CCTV 존재 여부 및 권한 검증
    cctv = db.get(CCTV, cctvId)
    if not cctv:
        raise HTTPException(status_code=404, detail="요청한 CCTV를 찾을 수 없습니다.")
    if cctv.station_fk != me.id:
        raise HTTPException(status_code=403, detail="해당 CCTV에 접근할 권한이 없습니다.")

    # 2. 쿼리 구성
    query = (
        db.query(
            ViolationEvent.id.label("ve_id"),
            ViolationType.code.label("v_code"),
            ViolationEvent.license_plate.label("plate"),
            ViolationType.violation_name.label("v_name"),
            ViolationEvent.detected_at.label("detected_at"),
            Notice.notice_number.label("notice_number"),
        )
        .join(ViolationType, ViolationEvent.type_fk == ViolationType.id)
        .outerjoin(Notice, Notice.violation_fk == ViolationEvent.id)  # ← 여기!
        .filter(
            ViolationEvent.cctv_fk == cctvId,
            ViolationEvent.detected_at >= start,
            ViolationEvent.detected_at <= now,
            # 필요 시 상태 제한:
            # ViolationEvent.status.in_(["PENDING", "SUCCEED"])
        )
    )

    # 3) 총 개수
    total_count = query.count()

    # 4) 페이지네이션
    total_pages = math.ceil(total_count / size) if total_count > 0 else 1
    if page > total_pages and total_count > 0:
        raise HTTPException(
            status_code=400,
            detail=f"페이지 번호가 범위를 초과했습니다. (최대: {total_pages})"
        )
    offset = (page - 1) * size

    # 5) 조회
    rows = (
        query.order_by(ViolationEvent.detected_at.desc()) # 최근 감지된 순으로 정렬
        .offset(offset)
        .limit(size)
        .all()
    )

    items = [
        CctvViolationItem(
            violation_id=r.ve_id,
            notice_number=r.notice_number,  # PENDING이면 None (nullable)
            violation_code=r.v_code,
            car_number=r.plate,
            violation_name=r.v_name,
            detected_at=r.detected_at.replace(tzinfo=timezone.utc).isoformat(),
        )
        for r in rows
    ]

    return CctvViolationResponse(
        data=CctvViolationData(
            items=items,
            cctv_name=cctv.cctv_name,
            total=total_count,
            page=page,
            size=size,
            total_pages=total_pages,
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
    # Notice 조회
    notice = db.query(Notice).options(
        joinedload(Notice.violation_event).joinedload(ViolationEvent.violation_type),
        joinedload(Notice.violation_event).joinedload(ViolationEvent.media_file),
        joinedload(Notice.video_qr),
        joinedload(Notice.car_info),
    ).filter(Notice.notice_number == noticeNumber).first()

    if not notice:
        raise HTTPException(404, "해당 고지서를 찾을 수 없습니다.")

    violation = notice.violation_event
    car_info = notice.car_info

    # 미디어 파일 URL 구성
    media_paths = {}
    for mf in violation.media_file:
        media_paths[mf.file_type] = mf.file_path_s3

    # Generate presigned URLs for media files
    media_files = s3_service.get_presigned_urls_for_violation(media_paths)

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
            media_files=media_files,

            # ✅ 추가 필드들
            name=car_info.name if car_info else None,
            address=car_info.address if car_info else None,
            phone_number=car_info.phone_number if car_info else None,
            law=violation.violation_type.law,
        )
    )


@router.get("/{violationId:int}",
            status_code=200,
            response_model=ViolationDetailResponse,
            responses={
                **COMMON_RESPONSES,
                403: {"model": ErrorResponse, "description": "CCTV 접근 권한 없음"},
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
        MediaFile,
        Notice.notice_number
    ).join(
        ViolationType, ViolationEvent.type_fk == ViolationType.id
    ).outerjoin(
        MediaFile, MediaFile.violation_fk == ViolationEvent.id
    ).join(
        Notice, Notice.violation_fk == ViolationEvent.id
    ).filter(
        ViolationEvent.id == violationId
    )

    # 결과 가져오기
    results = violation_query.all()

    # 결과 없을 경우 예외 처리
    if not results:
        raise HTTPException(status_code=404, detail="요청한 비정상주행 이벤트를 찾을 수 없습니다.")

    # 미디어 파일 정리
    media_paths = {}
    first_result = results[0]
    violation_event = first_result[0]
    violation_type = first_result[1]
    notice_number = first_result[3]

    for result in results:
        media_file = result[2]
        if media_file and media_file.file_type and media_file.file_path_s3:
            if media_file.file_type == "VIDEO":
                continue
            media_paths[media_file.file_type] = media_file.file_path_s3

    # Generate presigned URLs for media files
    media = s3_service.get_presigned_urls_for_violation(media_paths)

    # 결과 변환
    return ViolationDetailResponse(
        data=ViolationDetailData(
            car_number=violation_event.license_plate,
            code=violation_type.code,
            violation_name=violation_type.violation_name,
            detected_at=violation_event.detected_at.replace(tzinfo=timezone.utc).isoformat(),
            law=violation_type.law,
            notice_number=notice_number,
            media_files=media,
        )
    )
@router.post(
    "",
    status_code=201,
    response_model=CreateViolationResponse,
    responses={
        403: {"model": ErrorResponse, "description": "토큰 불일치"},
        404: {"model": ErrorResponse, "description": "CCTV 없음 또는 위반 유형 없음"},
        409: {"model": ErrorResponse, "description": "중복 이벤트"},
        413: {"model": ErrorResponse, "description": "파일 크기 초과"}
    }
)
@router.put(
    "/{violationId:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        **COMMON_RESPONSES,
        400: {"model": ErrorResponse, "description": "업로드 중이 아닌 이벤트 또는 S3 파일 없음"},
        404: {"model": ErrorResponse, "description": "CCTV 또는 이벤트 없음"}
    }
)
async def complete_upload(
        violationId: int = Path(..., description="Violation ID"),
        payload: dict = Depends(verify_device_token),
        db: Session = Depends(get_db)
):
    # 1. 디바이스 토큰 검증
    cctv_id = payload["cctv_id"]
    cctv = db.get(CCTV, cctv_id)
    if not cctv:
        raise HTTPException(status_code=404, detail="요청한 CCTV를 찾을 수 없습니다.")

    # 이벤트 조회
    event = db.query(ViolationEvent).filter(ViolationEvent.id == violationId).first()
    if not event:
        raise HTTPException(status_code=404, detail="요청한 이벤트를 찾을 수 없습니다.")

    if event.cctv_fk != cctv_id:
        raise HTTPException(status_code=400, detail="이 CCTV에서 접근할 수 없는 이벤트입니다.")

    if event.status != "PENDING":
        raise HTTPException(status_code=400, detail="이미 업로드 처리 완료된 이벤트입니다.")

    # 1) 해당 이벤트의 VIDEO S3 key 조회
    video_media = (
        db.query(MediaFile)
        .filter(
            MediaFile.violation_fk == event.id,
            MediaFile.file_type == "VIDEO",
        )
        .first()
    )

    if not video_media or not video_media.file_path_s3:
        raise HTTPException(
            status_code=400,
            detail="영상 메타데이터가 존재하지 않거나 S3 경로가 없습니다."
        )

    video_key = video_media.file_path_s3

    # 2) ffmpeg 사용해서 H.264로 재인코딩 (동기 처리)
    #    - 실패해도 전체 요청이 터지지 않게 하고 싶으면: 실패 시 로그만 남기고 계속 진행
    transcoded = video_transcoder.transcode_to_h264(video_key)
    if not transcoded:
        # 필요에 따라 500을 던질지, 그냥 경고만 찍고 넘어갈지 선택
        logger.warning(
            f"[complete_upload] Failed to transcode video for violation {event.id} "
            f"(s3_key={video_key}). Keeping original file."
        )
        raise HTTPException(500, "video transcode failed.")

    # 3) 상태 업데이트 및 Notice / QR 생성 (기존 로직 그대로)
    now_utc = datetime.now(timezone.utc)
    event.status = "SUCCEED"
    event.updated_at = now_utc

    # 차량번호 DB에 존재하는지 확인
    car = db.query(CarInfo).filter(CarInfo.id == event.license_plate).first()
    if not car:
        db.add(CarInfo(id=event.license_plate))

    # Notice 생성
    notice_number = generate_notice_number(event.type_fk, now_utc, db)
    notice = Notice(
        violation_fk=event.id,
        station_fk=cctv.station_fk,
        car_fk=event.license_plate,
        notice_number=notice_number,
        due_date=now_utc + timedelta(days=30),
        created_at=now_utc,
        expires_at=now_utc + timedelta(days=30),
    )
    db.add(notice)
    db.commit()
    db.refresh(notice)

    # Video QR 생성
    qr_row = generate_qr_token()
    qr = VideoQR(
        qr_token=qr_row["qr_token"],
        notice_fk=notice.id,
        expires_at=qr_row["expires_at"],
        created_at=qr_row["created_at"]
    )
    db.add(qr)
    db.commit()
