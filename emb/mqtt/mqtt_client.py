# emb/mqtt/mqtt_client.py
import paho.mqtt.client as mqtt
import logging
import time
import threading
from queue import Queue, Full
from typing import Dict, Any

from config.mqtt_config import (
    MQTT_BROKER_HOST,
    MQTT_BROKER_PORT,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    MQTT_CLIENT_ID,
    TOPIC_SYSTEM_STATUS,
    TOPIC_HEARTBEAT,
    TOPIC_VIOLATION_DETECTED,
    TOPIC_VIOLATION_UPLOADED,
    QOS_STATUS,
    QOS_HEARTBEAT,
    QOS_VIOLATION,
    RECONNECT_DELAY,
    MAX_RECONNECT_ATTEMPTS,
    HEARTBEAT_INTERVAL,
    MAX_QUEUED_MESSAGES
)
from .message_formatter import MessageFormatter

logger = logging.getLogger(__name__)


class MQTTClient:
    """젯슨 → MQTT 브로커 메시지 전송용 클라이언트"""

    def __init__(self):
        self.client = mqtt.Client(client_id=MQTT_CLIENT_ID, clean_session=False)
        self.client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

        # 콜백 설정
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

        # 상태 관리
        self.is_connected = False
        self.reconnect_attempts = 0

        # 큐 (네트워크 끊김 대비)
        self.message_queue = Queue(maxsize=MAX_QUEUED_MESSAGES)

        # 포맷터
        self.formatter = MessageFormatter()

        # 하트비트 쓰레드
        self.heartbeat_thread = None
        self.heartbeat_running = False

    # -------------------- 연결 관련 --------------------
    def connect(self):
        """브로커 연결"""
        try:
            logger.info(f"🔌 MQTT Broker 연결 시도: {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}")
            self.client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, keepalive=60)
            self.client.loop_start()

            # 연결 대기 (최대 10초)
            start_time = time.time()
            while not self.is_connected and time.time() - start_time < 10:
                time.sleep(0.1)

            if not self.is_connected:
                raise TimeoutError("MQTT 연결 시간 초과")

            self._start_heartbeat()
            logger.info("✅ MQTT 연결 성공")
            return True

        except Exception as e:
            logger.error(f"❌ MQTT 연결 실패: {e}")
            return False

    def disconnect(self):
        """연결 종료"""
        logger.info("MQTT 연결 종료 중...")
        self._stop_heartbeat()
        self.publish_status("offline")
        self.client.loop_stop()
        self.client.disconnect()
        self.is_connected = False
        logger.info("MQTT 연결 종료 완료")

    def _on_connect(self, client, userdata, flags, rc):
        """연결 콜백"""
        if rc == 0:
            self.is_connected = True
            self.reconnect_attempts = 0
            logger.info(f"✅ MQTT 연결 완료 ({MQTT_BROKER_HOST}:{MQTT_BROKER_PORT})")
            # 연결되면 status=online 발행
            self.publish_status("online", retain=True)
        else:
            logger.error(f"❌ MQTT 연결 실패 (code: {rc})")

    def _on_disconnect(self, client, userdata, rc):
        """연결 끊김 콜백"""
        self.is_connected = False
        if rc != 0:
            logger.warning(f"⚠️ 예기치 않은 MQTT 연결 끊김 (rc={rc})")
            self._retry_reconnect()

    def _retry_reconnect(self):
        """재연결 시도"""
        while not self.is_connected and self.reconnect_attempts < MAX_RECONNECT_ATTEMPTS:
            try:
                logger.info(f"MQTT 재연결 시도 ({self.reconnect_attempts + 1})")
                self.client.reconnect()
                time.sleep(RECONNECT_DELAY)
                self.reconnect_attempts += 1
            except Exception as e:
                logger.error(f"❌ 재연결 실패: {e}")
                time.sleep(RECONNECT_DELAY)

    # -------------------- 메시지 발행 --------------------
    def publish_status(self, status: str, info: Dict[str, Any] | None = None, retain: bool = False):
        msg = self.formatter.format_status(status, info)
        self._publish(TOPIC_SYSTEM_STATUS, msg, QOS_STATUS, retain)

    def publish_heartbeat(self, fps: float, buffer_size: int = 0):
        msg = self.formatter.format_heartbeat(fps, buffer_size)
        self._publish(TOPIC_HEARTBEAT, msg, QOS_HEARTBEAT)

    def publish_detected(self, metadata: Dict[str, Any]):
        msg = self.formatter.format_violation_detected(metadata)
        self._publish(TOPIC_VIOLATION_DETECTED, msg, QOS_VIOLATION)

    def publish_uploaded(self, metadata: Dict[str, Any]):
        msg = self.formatter.format_violation_uploaded(metadata)
        self._publish(TOPIC_VIOLATION_UPLOADED, msg, QOS_VIOLATION)

    # -------------------- 내부 헬퍼 --------------------
    def _publish(self, topic: str, msg: str, qos: int, retain: bool = False):
        """큐 처리 및 예외 방어 포함"""
        try:
            if self.is_connected:
                result = self.client.publish(topic, msg, qos=qos, retain=retain)
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    logger.debug(f"발행 완료: {topic}")
                else:
                    logger.warning(f"발행 실패 (RC={result.rc}), 큐에 저장")
                    self._queue_message(topic, msg, qos)
            else:
                logger.warning("MQTT 연결 끊김, 큐에 저장")
                self._queue_message(topic, msg, qos)
        except Exception as e:
            logger.error(f"❌ MQTT 발행 중 오류: {e}")

    def _queue_message(self, topic: str, msg: str, qos: int):
        try:
            self.message_queue.put_nowait((topic, msg, qos))
            logger.debug(f"큐에 메시지 저장 (현재 큐 크기: {self.message_queue.qsize()})")
        except Full:
            logger.warning("큐가 가득 참, 오래된 메시지 삭제")
            self.message_queue.get_nowait()
            self.message_queue.put_nowait((topic, msg, qos))

    # -------------------- 하트비트 --------------------
    def _start_heartbeat(self):
        if not self.heartbeat_running:
            self.heartbeat_running = True
            self.heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
            self.heartbeat_thread.start()
            logger.info("하트비트 시작")

    def _stop_heartbeat(self):
        self.heartbeat_running = False
        if self.heartbeat_thread and self.heartbeat_thread.is_alive():
            self.heartbeat_thread.join(timeout=5)
            logger.info("하트비트 중지")

    def _heartbeat_loop(self):
        while self.heartbeat_running:
            try:
                if self.is_connected:
                    # 추후 실제 FPS 측정값을 전달
                    self.publish_heartbeat(fps=3.0, buffer_size=self.message_queue.qsize())
                time.sleep(HEARTBEAT_INTERVAL)
            except Exception as e:
                logger.error(f"❌ 하트비트 루프 오류: {e}")
