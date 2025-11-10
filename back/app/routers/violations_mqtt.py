# app/routers/violations_mqtt.py
import os
import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import CCTV
from app.utils.mqtt_manager import mqtt_client


logger = logging.getLogger(__name__)
logger.info("🔵 violations_mqtt.py 모듈 로드됨!")


# ============ MQTT 핸들러 ============

@mqtt_client.on_connect()
def on_mqtt_connect(client, flags, rc, properties):
    """브로커 연결 성공 시 자동 호출"""
    if rc == 0:
        logger.info(f"✅ MQTT 브로커 연결 성공")

        # Heartbeat 토픽만 구독
        mqtt_client.client.subscribe("device/+/heartbeat", qos=1)
        logger.info(f"📩 토픽 구독: device/+/heartbeat (QoS 1)")
    else:
        logger.error(f"❌ MQTT 연결 실패 (code: {rc})")


@mqtt_client.on_disconnect()
def on_mqtt_disconnect(client, packet, exc=None):
    """브로커 연결 끊김 시 자동 호출"""
    logger.warning(f"⚠️ MQTT 연결 끊김, 재연결 시도 중...")


@mqtt_client.on_message()
async def on_mqtt_message(client, topic: str, payload: bytes, qos: int, properties):
    """모든 MQTT 메시지를 받는 글로벌 핸들러"""
    import json

    try:
        message_dict = json.loads(payload.decode())

        # 토픽별 라우팅
        if "heartbeat" in topic:
            await handle_heartbeat(topic, message_dict)
        else:
            logger.warning(f"⚠️ 알 수 없는 토픽: {topic}")

    except json.JSONDecodeError:
        logger.error(f"❌ JSON 파싱 실패: {payload}")
    except Exception as e:
        logger.error(f"❌ 메시지 처리 오류: {e}", exc_info=True)


# ============ 비즈니스 로직 ============

async def handle_heartbeat(topic: str, payload: dict):
    """
    CCTV Heartbeat 처리
    - 디바이스가 살아있는지 주기적 확인
    - DB의 last_heartbeat 필드 업데이트
    """
    db: Session = SessionLocal()

    try:
        cctv_id = payload.get("cctvId")

        if not cctv_id:
            logger.error(f"❌ cctvId 누락: {payload}")
            return

        cctv = db.query(CCTV).filter(CCTV.id == cctv_id).first()

        if not cctv:
            logger.warning(f"⚠️ 알 수 없는 CCTV ID: {cctv_id}")
            return

        # Heartbeat 시각 업데이트
        cctv.last_heartbeat = datetime.now(timezone.utc)
        db.commit()

        logger.info(f"💓 Heartbeat 수신: CCTV {cctv_id} ({cctv.cctv_name})")

    except Exception as e:
        logger.error(f"❌ Heartbeat 처리 오류: {e}", exc_info=True)
        db.rollback()
    finally:
        db.close()