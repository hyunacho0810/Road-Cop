# # app/routers/violations_mqtt.py
# import os
# import logging
# from datetime import datetime, timezone, timedelta
# from sqlalchemy.orm import Session
#
# from app.database import SessionLocal
# from app.models import CCTV, ViolationEvent, Notice, VideoQR, CarInfo
# from app.utils.mqtt_manager import mqtt_client
# from app.utils.auth_utils import generate_qr_token
# from app.utils.violation_utils import generate_notice_number
#
#
# logger = logging.getLogger("uvicorn.error")
# logger.info("🔵 violations_mqtt.py 모듈 로드됨!")
#
#
# # ============ MQTT 핸들러 ============
#
# @mqtt_client.on_connect()
# def on_mqtt_connect(client, flags, rc, properties):
#     """브로커 연결 성공 시 자동 호출"""
#     if rc == 0:
#         logger.info("✅ MQTT 브로커 연결 성공")
#
#         # 환경변수에서 정의된 Heartbeat 토픽 구독
#         heartbeat_topic = os.getenv('TOPIC_HEARTBEAT', 'traffic/siteA/cam01/heartbeat')
#         heartbeat_qos = int(os.getenv('QOS_HEARTBEAT', 1))
#         mqtt_client.client.subscribe(heartbeat_topic, qos=heartbeat_qos)
#         logger.info(f"📩 토픽 구독: {heartbeat_topic} (QoS: {heartbeat_qos})")
#     else:
#         logger.error(f"❌ MQTT 연결 실패 (code: {rc})")
#
#
# @mqtt_client.on_disconnect()
# def on_mqtt_disconnect(client, packet, exc=None):
#     """브로커 연결 끊김 시 자동 호출"""
#     logger.warning("⚠️ MQTT 연결 끊김, 재연결 시도 중...")
#
#
# @mqtt_client.on_message()
# async def on_mqtt_message(client, topic: str, payload: bytes, qos: int, properties):
#     """모든 MQTT 메시지를 받는 글로벌 핸들러"""
#     import json
#
#     try:
#         message_dict = json.loads(payload.decode())
#
#         # 토픽별 라우팅
#         if "heartbeat" in topic:
#             await handle_heartbeat(topic, message_dict)
#         elif "complete" in topic:
#             await handle_upload_complete(topic, json.loads(payload.decode()))
#         else:
#             logger.warning(f"⚠️ 알 수 없는 토픽: {topic}")
#
#     except json.JSONDecodeError:
#         logger.error(f"❌ JSON 파싱 실패: {payload}")
#     except Exception as e:
#         logger.error(f"❌ 메시지 처리 오류: {e}", exc_info=True)
#
#
# # ============ 비즈니스 로직 ============
#
# async def handle_heartbeat(topic: str, payload: dict):
#     """
#     CCTV Heartbeat 처리
#     - 디바이스가 살아있는지 주기적 확인
#     - DB의 last_heartbeat 필드 업데이트
#     """
#     db: Session = SessionLocal()
#
#     try:
#         cctv_id = payload.get("cctvId")
#
#         if not cctv_id:
#             logger.error(f"❌ cctvId 누락: {payload}")
#             return
#
#         cctv = db.query(CCTV).filter(CCTV.id == cctv_id).first()
#
#         if not cctv:
#             logger.warning(f"⚠️ 알 수 없는 CCTV ID: {cctv_id}")
#             return
#
#         # Heartbeat 시각 업데이트
#         cctv.last_heartbeat = datetime.now(timezone.utc)
#         db.commit()
#
#         logger.info(f"💓 Heartbeat 수신: CCTV {cctv_id} ({cctv.cctv_name})")
#
#     except Exception as e:
#         logger.error(f"❌ Heartbeat 처리 오류: {e}", exc_info=True)
#         db.rollback()
#     finally:
#         db.close()
#
#
# async def handle_upload_complete(topic: str, payload: dict):
#     """업로드 완료 알림 처리 (MQTT)"""
#     db = SessionLocal()
#
#     try:
#         violation_id = payload.get("violationId")
#         cctv_id = payload.get("cctvId")
#
#         # 이벤트 조회
#         event = db.query(ViolationEvent).filter(ViolationEvent.id == violation_id).first()
#         if not event or event.cctv_fk != cctv_id:
#             logger.warning(f"⚠️ 잘못된 완료 알림: {violation_id}")
#             return
#
#         if event.status != "PENDING":
#             logger.warning(f"⚠️ 이미 처리된 이벤트: {violation_id}")
#             return
#
#         # CCTV 조회
#         cctv = db.query(CCTV).filter(CCTV.id == event.cctv_fk).first()
#         if not cctv:
#             logger.error(f"❌ CCTV 정보 없음: {event.cctv_fk}")
#             return
#
#         # 상태 업데이트
#         now_utc = datetime.now(timezone.utc)
#         event.status = "SUCCEED"
#         event.updated_at = now_utc
#
#         # 차량번호 DB에 존재하는지 확인
#         car = db.query(CarInfo).filter(CarInfo.id == event.license_plate).first()
#         if not car:
#             db.add(CarInfo(id=event.license_plate))
#
#         # Notice 생성 (HTTP 버전과 동일)
#         notice_number = generate_notice_number(event.type_fk, now_utc, db)
#         notice = Notice(
#             violation_fk=event.id,
#             station_fk=cctv.station_fk,
#             car_fk=event.license_plate,
#             notice_number=notice_number,
#             due_date=now_utc + timedelta(days=30),
#             created_at=now_utc,
#             expires_at=now_utc + timedelta(days=30),
#         )
#         db.add(notice)
#         db.commit()
#         db.refresh(notice)
#
#         # Video QR 생성
#         qr_row = generate_qr_token()
#         qr = VideoQR(
#             qr_token=qr_row["qr_token"],
#             notice_fk=notice.id,
#             expires_at=qr_row["expires_at"],
#             created_at=qr_row["created_at"]
#         )
#         db.add(qr)
#         db.commit()
#
#         logger.info(f"✅ 업로드 완료 처리: {violation_id}")
#
#     except Exception as e:
#         logger.error(f"❌ 완료 처리 오류: {e}", exc_info=True)
#         db.rollback()
#     finally:
#         db.close()