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

from fastapi_mqtt import FastMQTT, MQTTConfig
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
from app.schemas.base_schema import ErrorResponse

router = APIRouter(prefix="/api/v1/violations", tags=["violations"])
region = os.getenv("AWS_REGION")
aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
bucket_name = os.getenv("S3_BUCKET_NAME")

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
    xDeviceToken: str = Header(..., alias="X-Device-Token"),
    db: Session = Depends(get_db)
):
    """
    이상 주행 이벤트 생성 및 S3 업로드 URL 반환
    
    1. 메타데이터 검증
    2. DB에 이벤트 생성 (status: 'uploading')
    3. Pre-signed URL 생성
    4. 엣지 디바이스에 반환
    """

    # 1. 디바이스 토큰 검증
    payload = verify_cctv_token(xDeviceToken)
    cctv_id = payload["cctv_id"]

    # 2. 토큰의 CCTV ID와 요청의 CCTV ID 일치 확인
    if cctv_id != request.cctv_id:
        raise HTTPException(status_code=403, detail="요청한 CCTV에 유효하지 않은 토큰입니다.")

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
    
    # 8. 위반 이벤트 생성 (status: 'uploading')
    violation_event = ViolationEvent(
        cctv_fk=request.cctv_id,
        type_fk=violation_type.id,
        license_plate=request.license_plate,
        detected_at=detected_time,
        status='uploading',
        expiration_date=detected_time + timedelta(days=60),
        created_at=datetime.now(timezone.utc)
    )
    db.add(violation_event)
    db.flush()
    
    violation_id = violation_event.id
    
    # 9. S3 경로 생성
    s3_client = boto3.client('s3',
                      aws_access_key_id=aws_access_key,
                      aws_secret_access_key=aws_secret_key,
                      region_name=region
                      )
    date_path = detected_time.strftime('%Y/%m/%d')

    # TODO s3 이미지 구조 짜기
    # file_path_head = f"https://{bucket_name}.s3.amazonaws.com/2025/11/02/violation_9_car.jpg"
    video_key = f"videos/{date_path}/violation_{violation_id}.mp4"
    scene_key = f"images/{date_path}/violation_{violation_id}_scene.jpg"
    plate_key = f"images/{date_path}/violation_{violation_id}_plate.jpg"
    car_key = f"images/{date_path}/violation_{violation_id}_car.jpg"

    # 10. Pre-signed URL 생성 (1시간 유효)
    def create_presigned_url(key, content_length, content_type='image/jpeg'):
        """Helper to generate presigned URLs with consistent parameters"""
        return s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': bucket_name,
                'Key': key,
                'ContentType': content_type,
                'ContentLength': content_length
            },
            ExpiresIn=3600
        )

    # Generate URLs using the helper function
    video_upload_url = create_presigned_url(
        video_key, request.video_size, 'video/mp4'  # Override content type for video
    )

    scene_upload_url = create_presigned_url(
        scene_key, request.scene_image_size  # Use default 'image/jpeg' content type
    )

    plate_upload_url = create_presigned_url(
        plate_key, request.plate_image_size
    )

    car_upload_url = create_presigned_url(
        car_key, request.car_image_size
    )

    # 11 . 미디어 파일 메타데이터 생성
    media_files = [
        MediaFile(
            violation_fk=violation_id,
            file_type='VIDEO',
            file_path_s3=f"s3://{bucket_name}/{video_key}",
            file_name=f"violation_{violation_id}.mp4",
            file_size=request.video_size,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='SCENE_IMG',
            file_path_s3=f"s3://{bucket_name}/{scene_key}",
            file_name=f"violation_{violation_id}_scene.jpg",
            file_size=request.scene_image_size,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='PLATE_IMG',
            file_path_s3=f"s3://{bucket_name}/{plate_key}",
            file_name=f"violation_{violation_id}_plate.jpg",
            file_size=request.plate_image_size,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            violation_fk=violation_id,
            file_type='CAR_IMG',
            file_path_s3=f"s3://{bucket_name}/{car_key}",
            file_name=f"violation_{violation_id}_car.jpg",
            file_size=request.car_image_size,
            created_at=datetime.now(timezone.utc)
        )
    ]
    
    db.add_all(media_files)
    db.commit()

    # CCTV에 해당하는 경찰서 ID로 열린 WebSocket 세션에 브로드캐스트
    await ws_manager.broadcast_event(
        station_id=cctv.station_fk,  # relationship 있어야 함
        payload={
            "cctvId": violation_event.cctv_fk,
            "typeCode": violation_type.code,
            "typeName": violation_type.violation_name
        }
    )
    
    # 12. 응답 (스키마 사용)
    return CreateViolationResponse(
        success=True,
        data=CreateViolationData(
            violation_id=violation_id,
            status="uploading",
            expires_at=(datetime.now(timezone.utc) + timedelta(hours=1)).isoformat() + "Z",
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
    xDeviceToken: str = Header(..., alias="X-Device-Token"),
    db: Session = Depends(get_db)
):
    """
    파일 업로드 완료 알림
    status를 'uploading' → 'pending'으로 변경
    """
    
    event = db.query(ViolationEvent).filter(ViolationEvent.id == violationId).first()
    if not event:
        raise HTTPException(404, "이벤트를 찾을 수 없습니다.")
    
    if event.status != 'uploading':
        raise HTTPException(400, "업로드 중인 이벤트가 아닙니다.")
    
    # S3 파일 존재 확인 (선택적)
    media_files = db.query(MediaFile).filter(MediaFile.violation_fk == violationId).all()
    s3_client = boto3.client('s3',
                      aws_access_key_id=aws_access_key,
                      aws_secret_access_key=aws_secret_key,
                      region_name=region
                      )

    for media in media_files:
        s3_path = media.file_path_s3
        bucket = s3_path.split('/')[2]
        expected_owner = ""
        key = '/'.join(s3_path.split('/')[3:])
        
        try:
            s3_client.get_object(
                Bucket=bucket,
                Key=key,
                ExpectedBucketOwner=expected_owner
            )
        except HTTPException as e:
            raise e(400, f"파일이 S3에 업로드되지 않았습니다: {media.file_name}")
    
    # 상태 업데이트
    event.status = 'pending'
    event.updated_at = datetime.now(timezone.utc)
    db.commit()

    return CompleteUploadResponse(
        success=True,
        data=CompleteUploadData(
            violation_id=violationId,
            status="pending"
        )
    )


@router.get(
    "/",
    status_code=200,
    response_model=CCTVEventResponse,
    responses={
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
    cctv = None
    start, now = today_range()

    # CCTV 존재 여부 확인 및 권한 검증
    if cctvId:
        cctv = db.get(CCTV, cctvId)
        if not cctv:
            raise HTTPException(status_code=404, detail="요청한 CCTV를 찾을 수 없습니다.")
        if cctv.station_fk != me.id:
            raise HTTPException(status_code=403, detail="해당 CCTV에 접근할 권한이 없습니다.")

    # 전체 항목 수 계산을 위한 쿼리
    if cctv:
        total_count = db.query(
            func.count(ViolationEvent.id)
        ).filter(
            ViolationEvent.cctv_fk == cctv.id,
            ViolationEvent.detected_at >= start,
            ViolationEvent.detected_at <= now
        ).scalar()
    else:
        total_count = db.query(
            func.count(ViolationEvent.id)
        ).filter(
            ViolationEvent.detected_at >= start,
            ViolationEvent.detected_at <= now
        ).scalar()

    # 페이지네이션 계산
    total_pages = math.ceil(total_count / size)
    offset = (page - 1) * size

    # 최대 페이지보다 큰 값 들어올 경우 오류 반환
    if page > total_pages:
        raise HTTPException(400, detail=f"최대 페이지 수를 초과했습니다. 최대 페이지: {total_pages}")

    # ViolationEvent, ViolationType 조인 쿼리
    if cctv:
        query = db.query(
            ViolationEvent.id,
            ViolationType.code,
            ViolationEvent.license_plate,
            ViolationType.violation_name,
            ViolationEvent.detected_at
        ).join(
            ViolationType, ViolationEvent.type_fk == ViolationType.id
        ).filter(
            ViolationEvent.cctv_fk == cctv.id,
            ViolationEvent.detected_at >= start,
            ViolationEvent.detected_at <= now
        ).order_by(
            ViolationEvent.detected_at.desc()  # 최근 감지된 순으로 정렬
        ).offset(offset).limit(size)
    else:
        query = (db.query(
            ViolationEvent.id,
            ViolationType.code,
            ViolationEvent.license_plate,
            ViolationType.violation_name,
            ViolationEvent.detected_at
        ).join(
            ViolationType, ViolationEvent.type_fk == ViolationType.id
        ).filter(
            ViolationEvent.detected_at >= start,
            ViolationEvent.detected_at <= now
        ).order_by(
            ViolationEvent.detected_at.desc()  # 최근 감지된 순으로 정렬
        ).offset(offset).limit(size))

    results = query.all()

    # 결과 변환
    items = []
    for result in results:
        violation_id, violation_code, car_number, violation_name, detected_at = result
        items.append(
            CCTVEventItem(
                violation_id=violation_id,
                violation_code=violation_code,
                car_number=car_number,
                violation_name=violation_name,
                detected_at=detected_at
            )
        )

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
            response_model=ViolationDetailResponse,
            responses={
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
    # 존재 여부 확인 및 권한 검증
    violation_event = db.get(ViolationEvent, violationId)
    if not violation_event:
        raise HTTPException(status_code=404, detail="요청한 비정상주행 이벤트를 찾을 수 없습니다.")

    # ViolationEvent, ViolationType, MediaFile 쿼리
    media_files = db.query(
        MediaFile.file_type,
        MediaFile.file_path_s3,
    ).filter(
        MediaFile.violation_fk == violation_event.id
    ).all()

    media = {}
    for media_file in media_files:
        file_type, file_path_s3 = media_file
        media[file_type] = file_path_s3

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
    return ViolationDetailResponse(
        data=ViolationDetailData(
            code=item.code,
            car_number=item.license_plate,
            violation_name=item.violation_name,
            detected_at=item.detected_at,
            law=item.law,
            media_files=media,
        )
    )

@router.get(
    "/search",
    response_model=SearchViolationResponse,
    responses={
        404: {"model": ErrorResponse, "description": "고지서 없음"}
    }
)
async def search_violations(
        noticeNumber: str,  # camelCase
        db: Session = Depends(get_db)
):
    """
    고지서 번호로 위반 이벤트 검색

    Query Parameters:
    - noticeNumber: 고지서 번호 (예: RN-2025-001)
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
    media_files = {}
    for media in violation.media_file:
        # S3 URL 생성 (Pre-signed URL 또는 CloudFront URL)
        s3_url = f"https://traffic-violation-bucket.s3.amazonaws.com/{media.file_path_s3}"

        if media.file_type == "VIDEO":
            media_files["video"] = s3_url
        elif media.file_type == "SCENE_IMG":
            media_files["scene"] = s3_url
        elif media.file_type == "PLATE_IMG":
            media_files["plate"] = s3_url
        elif media.file_type == "CAR_IMG":
            media_files["car"] = s3_url

    # QR URL
    qr_url = notice.video_qr.qr_url if notice.video_qr else None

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
            qr_url=qr_url,
            media_files=media_files
        )
    )
