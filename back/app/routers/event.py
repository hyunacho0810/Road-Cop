from fastapi import APIRouter, HTTPException, Header, Depends
from sqlalchemy.orm import Session
import boto3
from datetime import datetime, timedelta, timezone
import hashlib
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
import os
from dotenv import load_dotenv

load_dotenv()

from app.database import get_db
from app.models import CCTV, ViolationType, ViolationEvent, MediaFile
from app.schemas.event import CreateViolationRequest

router = APIRouter(prefix="/api/v1/events", tags=["event"])

SECRET_KEY = os.getenv("JWT_SECRET_KEY")

@router.post("/violations", status_code=201)
async def create_violation_event(
    request: CreateViolationRequest,
    x_device_token: str = Header(..., alias="X-Device-Token"),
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
    try:
        payload = jwt.decode(x_device_token, SECRET_KEY, algorithms=["HS256"])
        cctv_id = payload.get("cctv_id")

        if not cctv_id:
            raise HTTPException(status_code=401, detail="Invalid token: cctv_id missing")

    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="토큰이 만료됐습니다.")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="올바르지 않은 토큰입니다.")

    # 2. 토큰의 CCTV ID와 요청의 CCTV ID 일치 확인
    if cctv_id != request.cctvId:
        raise HTTPException(status_code=403, detail="Token CCTV ID mismatch")

    # 3. DB에서 CCTV 존재 및 활성화 확인
    cctv = db.query(CCTV).filter(CCTV.id == cctv_id).first()
    if not cctv or not cctv.is_active:
        raise HTTPException(status_code=404, detail="활성화된 CCTV를 찾을 수 없습니다.")

    # 4. CCTV 마지막 통신 시각 업데이트
    cctv.last_heartbeat = datetime.now(timezone.utc)

    # 5. 위반 유형 조회
    violation_type = db.query(ViolationType).filter(
        ViolationType.code == request.violationTypeCode
    ).first()
    if not violation_type:
        raise HTTPException(404, "위반 유형을 찾을 수 없습니다.")
    
    # 6. 파일 크기 검증
    if request.videoSize > 50 * 1024 * 1024:  # 50MB
        raise HTTPException(413, "영상 파일은 50MB 이하여야 합니다.")
    
    # 7. 중복 체크 (2분 이내 동일 차량)
    detected_time = datetime.fromisoformat(request.detectedAt.replace('Z', '+00:00'))
    time_threshold = detected_time - timedelta(minutes=2)
    
    duplicate = db.query(ViolationEvent).filter(
        ViolationEvent.license_plate == request.licensePlate,
        ViolationEvent.cctv_fk == request.cctvId,
        ViolationEvent.detected_at >= time_threshold,
        ViolationEvent.detected_at <= detected_time
    ).first()
    
    if duplicate:
        raise HTTPException(409, "중복된 이벤트입니다.")
    
    # 8. 위반 이벤트 생성 (status: 'uploading')
    violation_event = ViolationEvent(
        cctv_fk=request.cctvId,
        type_fk=violation_type.id,
        license_plate=request.licensePlate,
        detected_at=detected_time,
        status='uploading',  # 🔥 업로드 중 상태
        expiration_date=detected_time + timedelta(days=60),
        created_at=datetime.now(timezone.utc)
    )
    db.add(violation_event)
    db.flush()
    
    event_id = violation_event.id
    
    # 9. S3 경로 생성
    s3_client = boto3.client('s3')
    bucket_name = 'traffic-violation-bucket'
    date_path = detected_time.strftime('%Y/%m/%d')
    
    video_key = f"videos/{date_path}/event_{event_id}.mp4"
    scene_key = f"images/{date_path}/event_{event_id}_scene.jpg"
    plate_key = f"images/{date_path}/event_{event_id}_plate.jpg"
    thumbnail_key = f"images/{date_path}/event_{event_id}_thumbnail.jpg"
    
    # 10. Pre-signed URL 생성 (1시간 유효)
    video_upload_url = s3_client.generate_presigned_url(
        'put_object',
        Params={
            'Bucket': bucket_name,
            'Key': video_key,
            'ContentType': 'video/mp4',
            'ContentLength': request.videoSize
        },
        ExpiresIn=3600
    )
    
    scene_upload_url = s3_client.generate_presigned_url(
        'put_object',
        Params={
            'Bucket': bucket_name,
            'Key': scene_key,
            'ContentType': 'image/jpeg',
            'ContentLength': request.violationImageSize
        },
        ExpiresIn=3600
    )
    
    plate_upload_url = s3_client.generate_presigned_url(
        'put_object',
        Params={
            'Bucket': bucket_name,
            'Key': plate_key,
            'ContentType': 'image/jpeg',
            'ContentLength': request.licensePlateImageSize
        },
        ExpiresIn=3600
    )

    thumbnail_upload_url = s3_client.generate_presigned_url(
        'put_object',
        Params={
            'Bucket': bucket_name,
            'Key': thumbnail_key,
            'ContentType': 'image/jpeg',
            'ContentLength': request.thumbnailImageSize
        },
        ExpiresIn=3600
    )

    # 11 . 미디어 파일 메타데이터 생성
    media_files = [
        MediaFile(
            event_fk=event_id,
            file_type='video',
            file_path_s3=f"s3://{bucket_name}/{video_key}",
            file_name=f"event_{event_id}.mp4",
            file_size=request.videoSize,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            event_fk=event_id,
            file_type='violation_scene',
            file_path_s3=f"s3://{bucket_name}/{scene_key}",
            file_name=f"event_{event_id}_scene.jpg",
            file_size=request.violationImageSize,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            event_fk=event_id,
            file_type='license_plate',
            file_path_s3=f"s3://{bucket_name}/{plate_key}",
            file_name=f"event_{event_id}_plate.jpg",
            file_size=request.licensePlateImageSize,
            created_at=datetime.now(timezone.utc)
        ),
        MediaFile(
            event_fk=event_id,
            file_type='thumbnail',
            file_path_s3=f"s3://{bucket_name}/{thumbnail_key}",
            file_name=f"event_{event_id}_thumbnail.jpg",
            file_size=request.thumbnailImageSize,
            created_at=datetime.now(timezone.utc)
        )
    ]
    
    db.add_all(media_files)
    db.commit()
    
    # 12. 응답
    return {
        "success": True,
        "data": {
            "eventId": event_id,
            "status": "uploading",
            "expiresAt": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat() + "Z",
            "uploads": {
                "video": {
                    "uploadUrl": video_upload_url,
                    "s3Key": video_key,
                    "fileId": media_files[0].id,
                    "expiresIn": 3600
                },
                "violationImage": {
                    "uploadUrl": scene_upload_url,
                    "s3Key": scene_key,
                    "fileId": media_files[1].id,
                    "expiresIn": 3600
                },
                "licensePlateImage": {
                    "uploadUrl": plate_upload_url,
                    "s3Key": plate_key,
                    "fileId": media_files[2].id,
                    "expiresIn": 3600
                },
                "thumbnail": {
                    "uploadUrl": thumbnail_upload_url,
                    "s3Key": thumbnail_key,
                    "fileId": media_files[3].id,
                    "expiresIn": 3600
                }
            },
            "violation": {
                "type": violation_type.violation_name,
                "fineAmount": violation_type.fine_amount
            },
            "createdAt": violation_event.created_at.isoformat() + "Z"
        },
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z"
    }

@router.put("/violations/{event_id}/complete")
async def complete_upload(
    event_id: int,
    x_device_token: str = Header(..., alias="X-Device-Token"),
    db: Session = Depends(get_db)
):
    """
    파일 업로드 완료 알림
    status를 'uploading' → 'pending'으로 변경
    """
    
    event = db.query(ViolationEvent).filter(ViolationEvent.id == event_id).first()
    if not event:
        raise HTTPException(404, "이벤트를 찾을 수 없습니다.")
    
    if event.status != 'uploading':
        raise HTTPException(400, "업로드 중인 이벤트가 아닙니다.")
    
    # S3 파일 존재 확인 (선택적)
    media_files = db.query(MediaFile).filter(MediaFile.event_fk == event_id).all()
    s3_client = boto3.client('s3')
    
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
    
    # WebSocket 실시간 알림
    await broadcast_new_event(event.cctv.station_fk, {
        "eventId": event_id,
        "licensePlate": event.license_plate,
        "violationType": event.violation_type.violation_name
    })
    
    return {
        "success": True,
        "data": {
            "eventId": event_id,
            "status": "pending",
            "updatedAt": event.updated_at.isoformat() + "Z"
        }
    }