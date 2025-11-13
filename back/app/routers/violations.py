# app/routers/violations.py
from fastapi import (
    APIRouter, HTTPException, Header, Depends, Query, Path,
    Security, HTTPException, status
)

from sqlalchemy.orm import Session, joinedload
import math
from botocore.exceptions import ClientError

from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select
from app.utils.auth_utils import CurrentStation, get_current_station, generate_qr_token
from app.utils.ws_manager import ws_manager
from app.utils.timebox import today_range


from app.database import get_db
from app.models import CCTV, ViolationType, ViolationEvent, MediaFile, Notice, VideoQR
from app.utils.auth_utils import verify_cctv_token
from app.utils.violation_utils import verify_device_token, generate_notice_number, device_token_header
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
    CctvViolationData,
    CctvViolationResponse,
    CctvViolationItem,
    ViolationDetailData,
    ViolationDetailResponse,
)
from app.schemas.base_schema import ErrorResponse, COMMON_RESPONSES
from app.services.s3_service import S3Service
from seed_dummy import car_info

router = APIRouter(prefix="/api/v1/violations", tags=["violations"])

s3_service = S3Service()

@router.post(
    "/",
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
        expiration_date=detected_time + timedelta(days=60),
        created_at=datetime.now(timezone.utc)
    )
    db.add(violation_event)
    db.flush()

    violation_id = violation_event.id

    # 9. S3 경로 생성
    date_path = detected_time.strftime('%Y/%m/%d')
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

    # 11 . 미디어 파일 메타데이터 생성
    media_files = [
        MediaFile(
            violation_fk=violation_id,
            file_type='VIDEO',
            file_path_s3=video_key,
            file_size=request.video_size,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='SCENE_IMG',
            file_path_s3=scene_key,
            file_size=request.scene_image_size,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='PLATE_IMG',
            file_path_s3=plate_key,
            file_size=request.plate_image_size,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='CAR_IMG',
            file_path_s3=car_key,
            file_size=request.car_image_size,
            created_at=datetime.now(timezone.utc)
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
            expires_at=(datetime.now(timezone.utc) + timedelta(hours=1)).isoformat().replace("+00:00", "Z"),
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
            created_at=violation_event.created_at.replace().isoformat() + "Z"
        )
    )


@router.put(
    "/{violationId}",
    response_model=CompleteUploadResponse,
    responses={
        400: {"model": ErrorResponse, "description": "업로드 중이 아닌 이벤트 또는 S3 파일 없음"},
        404: {"model": ErrorResponse, "description": "이벤트 없음"}
    }
)
async def complete_upload(
        violationId: int,
        payload: dict = Depends(verify_device_token),
        db: Session = Depends(get_db)
):
    # 1. 이벤트 조회 + 기본 검증
    event = db.query(ViolationEvent).filter(ViolationEvent.id == violationId).first()
    if not event:
        raise HTTPException(404, "이벤트를 찾을 수 없습니다.")

    if event.cctv_fk != payload["cctv_id"]:
        raise HTTPException(403, "해당 이벤트에 대한 권한이 없습니다.")

    if event.status != "PENDING":
        raise HTTPException(400, "업로드 중인 이벤트가 아닙니다.")

    # 2. 미디어 파일 조회 및 S3 존재 여부 체크
    media_files = db.query(MediaFile).filter(MediaFile.violation_fk == violationId).all()

    # 필요하다면 이 정도 검증은 하는 게 좋음 (안 하고 싶으면 if 블록은 생략해도 되고)
    # if not media_files:
    #     raise HTTPException(400, "등록된 미디어 파일이 없습니다.")

    for media in media_files:
        try:
            # file_path_s3를 그대로 key로 쓰는 구조인 것 같아서 이렇게 호출한 건 괜찮아보임
            s3_service.check_file_exists(s3_key=media.file_path_s3)
        except ClientError:
            # TODO: 실제 서비스라면 log 남기고 400으로 막는 게 더 안전할 수도 있음
            pass

    # 3. CCTV 정보 조회 (Notice에 station_fk 채우기 위함)
    cctv = db.query(CCTV).filter(CCTV.id == event.cctv_fk).first()
    if not cctv:
        # 데이터 정합성 문제라 거의 안 나와야 하는 케이스지만, 방어적으로 처리
        raise HTTPException(500, "CCTV 정보를 찾을 수 없습니다.")

    # 4. 이벤트 상태 업데이트 + Notice 생성 (한 트랜잭션)
    # 상태 업데이트 (created_at은 건들지 않음)
    event.status = "SUCCEED"
    event.updated_at = now_seoul  # onupdate=func.now() 있어서 commit 시 DB가 찍어주긴 하지만, 명시적으로 넣어도 무방

    # notice_number 생성
    notice_number = generate_notice_number(
        violation_type=event.type_fk,
        now=now_seoul,
        db=db
    )

    # Notice 생성
    car = db.query(CarInfo).filter(CarInfo.id == event.license_plate).first()
    # 차량 정보가 DB에 존재하는지 조회 후 없으면 임시 운전자 추가
    if not car:
        db.add(CarInfo(id=event.license_plate))

    notice = Notice(
        violation_fk=event.id,
        station_fk=cctv.station_fk,
        car_fk=event.license_plate,    # CarInfo.id = 차량번호 라는 전제 하에 OK
        notice_number=notice_number,
        due_date=now_seoul + timedelta(days=30),
        created_at=now_seoul,
        expires_at=now_seoul + timedelta(days=30),
    )
    db.add(notice)

    # 5. 한 번에 커밋
    db.commit()
    db.refresh(event)
    db.refresh(notice)

    # 6. Video QR 생성
    new_notice = db.query(Notice).filter(Notice.notice_number == notice_number).first()

    qr_row = generate_qr_token()
    qr = VideoQR(
        qr_token=qr_row["qr_token"],
        notice_fk=new_notice.id,
        expires_at=qr_row["expires_at"],
        created_at=qr_row["created_at"]
    )
    db.add(qr)
    db.commit()

    return CompleteUploadResponse(
        success=True,
        data=CompleteUploadData(
            violation_id=event.id,
            status=event.status,
        )
    )


@router.get(
    "/",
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
            detected_at=r.detected_at,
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
    media_files = {}
    for mf in violation.media_file:
        media_files[mf.file_type] = mf.file_path_s3

    return SearchViolationResponse(
        success=True,
        data=SearchViolationData(
            violation_id=violation.id,
            notice_id=notice.id,
            notice_number=notice.notice_number,
            license_plate=violation.license_plate,
            violation_type=violation.violation_type.violation_name,
            fine_amount=violation.violation_type.fine_amount,
            detected_at=violation.detected_at.replace(tzinfo=seoul_tz).isoformat(),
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
            detected_at=violation_event.detected_at,
            law=violation_type.law,
            notice_number=notice_number,
            media_files=media,
        )
    )

