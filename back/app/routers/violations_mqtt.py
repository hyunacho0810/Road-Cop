# app/routers/violations_mqtt.py
import os
import boto3
import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import CCTV, ViolationType, ViolationEvent, MediaFile, CarInfo, Notice, VideoQR
from app.utils.mqtt_manager import mqtt_client
from app.utils.ws_manager import ws_manager
from app.utils.auth_utils import verify_cctv_token, generate_qr_token


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

logger.info("🔵 violations_mqtt.py 모듈 로드됨!")

# AWS S3 설정
region = os.getenv("AWS_REGION")
aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
bucket_name = os.getenv("S3_BUCKET_NAME")

s3_client = boto3.client(
    's3',
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key,
    region_name=region
)


# ============ 헬퍼 함수 (맨 위에 정의) ============

def send_error_response(topic: str, message: str, status_code: int):
    """
    에러 응답 발행 (동기 함수)
    """
    error_payload = {
        "success": False,
        "error": {
            "message": message,
            "statusCode": status_code
        }
    }

    error_topic = f"{topic}/error"
    mqtt_client.publish(error_topic, error_payload, qos=1)
    logger.error(f"📤 에러 응답 발행: {error_topic} - {message}")


# ============ MQTT 핸들러 ============

@mqtt_client.on_message()
async def on_mqtt_message(client, topic: str, payload: bytes, qos: int, properties):
    """모든 MQTT 메시지를 받는 글로벌 핸들러"""
    import json

    try:
        message_dict = json.loads(payload.decode())
        logger.info(f"📨 MQTT 메시지 수신 - Topic: {topic}")

        # 토픽별 라우팅
        if "violation/create" in topic:
            await handle_violation_create(topic, message_dict)
        elif "violation/complete" in topic:
            await handle_violation_complete(topic, message_dict)
        else:
            logger.warning(f"⚠️ 알 수 없는 토픽: {topic}")

    except json.JSONDecodeError as e:
        logger.error(f"❌ JSON 파싱 실패: {payload}")
        send_error_response(topic, f"Invalid JSON: {str(e)}", 400)
    except Exception as e:
        logger.error(f"❌ 메시지 처리 오류: {e}", exc_info=True)
        send_error_response(topic, str(e), 500)


@mqtt_client.on_connect()
def on_mqtt_connect(client, flags, rc, properties):
    """브로커 연결 성공 시 자동 호출"""
    print(f"🔴 on_connect 호출됨! rc={rc}")

    if rc == 0:
        logger.info(f"✅ MQTT 브로커 연결 성공")

        topics = [
            ("device/+/violation/create", 1),
            ("device/+/violation/complete", 1),
        ]

        for topic, qos in topics:
            mqtt_client.client.subscribe(topic, qos)
            logger.info(f"📩 토픽 구독: {topic} (QoS {qos})")
    else:
        logger.error(f"❌ MQTT 연결 실패 (code: {rc})")


@mqtt_client.on_disconnect()
def on_mqtt_disconnect(client, packet, exc=None):
    """브로커 연결 끊김 시 자동 호출"""
    logger.warning(f"⚠️ MQTT 연결 끊김, 재연결 시도 중...")


# ============ 비즈니스 로직 핸들러 ============

async def handle_violation_create(topic: str, payload: dict):
    """디바이스에서 위반 생성 요청 시 처리"""
    db: Session = SessionLocal()

    try:
        # ==================== 토큰 검증 (테스트용 주석 처리) ====================
        """
        device_token = payload.get("deviceToken")
        if not device_token:
            send_error_response(topic, "deviceToken is required", 400)
            return

        try:
            token_payload = verify_cctv_token(device_token)
            cctv_id = token_payload["cctv_id"]
        except HTTPException as e:
            send_error_response(topic, str(e.detail), e.status_code)
            return

        if cctv_id != payload.get("cctvId"):
            send_error_response(topic, "CCTV ID mismatch", 403)
            return
        """

        # 임시: 토큰 검증 생략
        cctv_id = payload.get("cctvId")
        logger.info(f"⚠️ [테스트 모드] 토큰 검증 생략, CCTV ID: {cctv_id}")

        # ==================== CCTV 검증 ====================
        cctv = db.query(CCTV).filter(CCTV.id == cctv_id).first()
        if not cctv or not cctv.is_active:
            send_error_response(topic, "CCTV not found or inactive", 404)
            return

        # 마지막 통신 시각 업데이트
        cctv.last_heartbeat = datetime.now(timezone.utc)

        # ==================== 위반 유형 조회 ====================
        violation_type = db.query(ViolationType).filter(
            ViolationType.code == payload.get("violationTypeCode")
        ).first()

        if not violation_type:
            send_error_response(topic, "Violation type not found", 404)
            return

        # ==================== 파일 크기 검증 ====================
        video_size = payload.get("videoSize", 0)
        if video_size > 50 * 1024 * 1024:
            send_error_response(topic, "Video file too large (max 50MB)", 413)
            return

        # ==================== 중복 체크 ====================
        detected_time = datetime.fromisoformat(
            payload["detectedAt"].replace('Z', '+00:00')
        )
        time_threshold = detected_time - timedelta(minutes=2)

        duplicate = db.query(ViolationEvent).filter(
            ViolationEvent.license_plate == payload.get("licensePlate"),
            ViolationEvent.cctv_fk == cctv_id,
            ViolationEvent.detected_at >= time_threshold,
            ViolationEvent.detected_at <= detected_time
        ).first()

        if duplicate:
            send_error_response(topic, "Duplicate event", 409)
            return

        # ==================== 위반 이벤트 생성 ====================
        violation_event = ViolationEvent(
            cctv_fk=cctv_id,
            type_fk=violation_type.id,
            license_plate=payload.get("licensePlate"),
            detected_at=detected_time,
            status='uploading',
            expiration_date=detected_time + timedelta(days=60),
            created_at=datetime.now(timezone.utc)
        )
        db.add(violation_event)
        db.flush()

        violation_id = violation_event.id

        # ==================== S3 경로 생성 ====================
        date_path = detected_time.strftime('%Y/%m/%d')
        file_path_head = f"{date_path}/violation_{violation_id}"

        video_key = f"{file_path_head}_video.mp4"
        scene_key = f"{file_path_head}_scene.jpg"
        plate_key = f"{file_path_head}_plate.jpg"
        car_key = f"{file_path_head}_car.jpg"

        # ==================== Pre-signed URL 생성 ====================
        def create_presigned_url(key, content_length, content_type='image/jpeg'):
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

        video_upload_url = create_presigned_url(video_key, video_size, 'video/mp4')
        scene_upload_url = create_presigned_url(scene_key, payload.get("sceneImageSize"))
        plate_upload_url = create_presigned_url(plate_key, payload.get("plateImageSize"))
        car_upload_url = create_presigned_url(car_key, payload.get("carImageSize"))

        # ==================== 미디어 파일 메타데이터 생성 ====================
        media_files = [
            MediaFile(
                violation_fk=violation_id,
                file_type='VIDEO',
                file_path_s3=video_key,
                file_size=video_size,
                created_at=datetime.now(timezone.utc)
            ),
            MediaFile(
                violation_fk=violation_id,
                file_type='SCENE_IMG',
                file_path_s3=scene_key,
                file_size=payload.get("sceneImageSize"),
                created_at=datetime.now(timezone.utc)
            ),
            MediaFile(
                violation_fk=violation_id,
                file_type='PLATE_IMG',
                file_path_s3=plate_key,
                file_size=payload.get("plateImageSize"),
                created_at=datetime.now(timezone.utc)
            ),
            MediaFile(
                violation_fk=violation_id,
                file_type='CAR_IMG',
                file_path_s3=car_key,
                file_size=payload.get("carImageSize"),
                created_at=datetime.now(timezone.utc)
            )
        ]

        db.add_all(media_files)
        db.commit()

        # ==================== WebSocket 실시간 알림 ====================
        await ws_manager.broadcast_event(
            station_id=cctv.station_fk,
            payload={
                "cctvId": violation_event.cctv_fk,
                "typeCode": violation_type.code,
                "typeName": violation_type.violation_name
            }
        )

        # ==================== MQTT 응답 발행 ====================
        response_payload = {
            "success": True,
            "violationId": violation_id,
            "status": "uploading",
            "expiresAt": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat() + "Z",
            "uploads": {
                "video": {
                    "uploadUrl": video_upload_url,
                    "filePath": video_key,
                    "fileId": media_files[0].id,
                    "expiresAt": 3600
                },
                "sceneImage": {
                    "uploadUrl": scene_upload_url,
                    "filePath": scene_key,
                    "fileId": media_files[1].id,
                    "expiresAt": 3600
                },
                "plateImage": {
                    "uploadUrl": plate_upload_url,
                    "filePath": plate_key,
                    "fileId": media_files[2].id,
                    "expiresAt": 3600
                },
                "carImage": {
                    "uploadUrl": car_upload_url,
                    "filePath": car_key,
                    "fileId": media_files[3].id,
                    "expiresAt": 3600
                }
            },
            "violation": {
                "type": violation_type.violation_name,
                "fineAmount": violation_type.fine_amount
            },
            "createdAt": violation_event.created_at.isoformat() + "Z"
        }

        response_topic = f"server/violation/response/{violation_id}"
        mqtt_client.publish(response_topic, response_payload, qos=1)

        logger.info(f"✅ 위반 이벤트 생성 완료: ID={violation_id}")

    except Exception as e:
        logger.error(f"❌ 위반 생성 처리 오류: {e}", exc_info=True)
        send_error_response(topic, str(e), 500)
    finally:
        db.close()


async def handle_violation_complete(topic: str, payload: dict):
    """디바이스에서 업로드 완료 알림 처리"""
    db: Session = SessionLocal()

    try:
        violation_id = payload.get("violationId")
        if not violation_id:
            send_error_response(topic, "violationId is required", 400)
            return

        event = db.query(ViolationEvent).filter(
            ViolationEvent.id == violation_id
        ).first()

        if not event:
            send_error_response(topic, "Event not found", 404)
            return

        if event.status != 'uploading':
            send_error_response(topic, "Event is not in uploading status", 400)
            return

        # 상태 업데이트
        event.status = 'pending'
        event.updated_at = datetime.now(timezone.utc)
        db.commit()

        # 응답 발행
        response_payload = {
            "success": True,
            "violationId": violation_id,
            "status": "pending"
        }

        response_topic = f"server/violation/complete/{violation_id}"
        mqtt_client.publish(response_topic, response_payload, qos=1)

        logger.info(f"✅ 업로드 완료 처리: ID={violation_id}")

    except Exception as e:
        logger.error(f"❌ 업로드 완료 처리 오류: {e}", exc_info=True)
        send_error_response(topic, str(e), 500)
    finally:
        db.close()

    # 상태 업데이트
    event.status = 'pending'
    event.updated_at = datetime.now(timezone.utc)

    # ✅ 자동으로 고지서 생성
    car_info = db.query(CarInfo).filter(CarInfo.id == event.license_plate).first()

    if car_info:  # 차량 정보 있으면 바로 발급
        notice_number = f"NT-{datetime.now().year}-{str(violation_id).zfill(6)}"
        qr_data = generate_qr_token(expires_days=60)

        notice = Notice(
            violation_fk=violation_id,
            station_fk=event.cctv.station_fk,
            car_fk=event.license_plate,
            qr_fk=qr_data["qr_token"],
            notice_number=notice_number,
            due_date=datetime.now(timezone.utc) + timedelta(days=15),
            expires_at=datetime.now(timezone.utc) + timedelta(days=60)
        )
        db.add(notice)

        video_qr = VideoQR(
            qr_token=qr_data["qr_token"],
            notice_fk=notice.id,
            expires_at=qr_data["expires_at"]
        )
        db.add(video_qr)

        event.status = 'approved'

    db.commit()