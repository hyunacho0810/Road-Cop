# emb/mqtt/mqtt_client.py
import logging
import time
import threading
from queue import Queue, Full
from typing import Dict, Any, Tuple

import paho.mqtt.client as mqtt

from emb.config.mqtt_config import (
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
    MAX_QUEUED_MESSAGES,
)
from .message_formatter import MessageFormatter

logger = logging.getLogger(__name__)


def _rc_value(rc) -> int:
    """
    paho-mqtt v2의 ReasonCode(객체) 또는 int/None을 일관되게 int로 변환
    - 성공: 0
    """
    if rc is None:
        return 0
    # ReasonCode 객체면 .value, 아니면 숫자 그대로
    return getattr(rc, "value", rc)


class MQTTClient:
    """
    젯슨 → MQTT 브로커 메시지 전송 클라이언트
    - paho-mqtt v2 콜백 시그니처 사용
    - 오프라인 시 메시지 큐 적재, 재연결 시 플러시
    - status / heartbeat / violation(detected|uploaded) 발행
    """

    def __init__(self):
        # paho v2 API 지정
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=MQTT_CLIENT_ID,
            clean_session=False,
            protocol=mqtt.MQTTv311,
        )
        if MQTT_USERNAME or MQTT_PASSWORD:
            self.client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

        # 콜백 등록 (v2 시그니처)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_publish = self._on_publish

        # 상태
        self.is_connected: bool = False
        self.reconnect_attempts: int = 0

        # 오프라인 큐 (topic, payload, qos)
        self.message_queue: "Queue[Tuple[str, str, int]]" = Queue(maxsize=MAX_QUEUED_MESSAGES)

        # 포맷터
        self.formatter = MessageFormatter()

        # 하트비트
        self.heartbeat_thread: threading.Thread | None = None
        self.heartbeat_running: bool = False

    # -------------------- 연결 제어 --------------------
    def connect(self) -> bool:
        """브로커 연결 및 네트워킹 루프 시작"""
        try:
            logger.info(f"MQTT connect -> {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}")
            self.client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, keepalive=60)
            self.client.loop_start()

            # 최대 10초 대기
            start = time.time()
            while not self.is_connected and time.time() - start < 10:
                time.sleep(0.1)

            if not self.is_connected:
                raise TimeoutError("MQTT 연결 시간 초과")

            self._start_heartbeat()
            logger.info("MQTT 연결 성공")
            return True

        except Exception as e:
            logger.error(f"MQTT 연결 실패: {e}")
            return False

    def disconnect(self):
        """정상 종료 처리"""
        logger.info("MQTT 연결 종료 중...")
        self._stop_heartbeat()
        # 오프라인 알림 (연결 중일 때만 시도)
        try:
            if self.is_connected:
                self.publish_status("offline")
        except Exception:
            pass
        finally:
            self.client.loop_stop()
            try:
                self.client.disconnect()
            finally:
                self.is_connected = False
        logger.info("MQTT 연결 종료 완료")

    # -------------------- 콜백 (paho v2) --------------------
    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        rc = _rc_value(reason_code)
        if rc == 0:
            self.is_connected = True
            self.reconnect_attempts = 0
            logger.info(f"MQTT connected ({MQTT_BROKER_HOST}:{MQTT_BROKER_PORT})")
            # 연결 직후 online 상태 retain
            self.publish_status("online", retain=True)
            # 오프라인 큐 플러시
            self._flush_message_queue()
        else:
            self.is_connected = False
            logger.error(f"MQTT connect failed rc={rc} ({reason_code})")

    def _on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        """
        paho-mqtt v2 disconnect 콜백
        시그니처: (client, userdata, disconnect_flags, reason_code, properties)
        """
        rc = _rc_value(reason_code)
        self.is_connected = False
        if rc == 0:
            logger.info("MQTT 정상 종료")
            return
        logger.warning(f"MQTT disconnected rc={rc} ({reason_code}), 재연결 시도")
        self._retry_reconnect()

    def _on_publish(self, client, userdata, mid, reason_code, properties=None):
        rc = _rc_value(reason_code)
        logger.info(f"✅ MQTT Publish ACK: mid={mid} rc={rc}")

    # -------------------- 발행 메서드 --------------------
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
        """연결 상태에 따라 즉시 발행 또는 큐 적재"""
        try:
            if self.is_connected:
                info = self.client.publish(topic, msg, qos=qos, retain=retain)
                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    logger.info(f"📤 MQTT Published: topic={topic}, mid={getattr(info, 'mid', None)}")
                    logger.debug(f"   Payload: {msg[:100]}...")  # 첫 100자만 출력
                else:
                    logger.warning(f"publish rc={info.rc} -> 큐에 저장")
                    self._queue_message(topic, msg, qos)
            else:
                logger.warning("오프라인 상태 -> 큐에 저장")
                self._queue_message(topic, msg, qos)
        except Exception as e:
            logger.error(f"MQTT 발행 오류: {e}")
            self._queue_message(topic, msg, qos)

    def _queue_message(self, topic: str, msg: str, qos: int):
        try:
            self.message_queue.put_nowait((topic, msg, qos))
            logger.debug(f"큐 적재 ok (size={self.message_queue.qsize()})")
        except Full:
            logger.warning("큐 full -> 가장 오래된 항목 드롭")
            try:
                self.message_queue.get_nowait()
            finally:
                self.message_queue.put_nowait((topic, msg, qos))

    def _flush_message_queue(self):
        sent = 0
        while self.is_connected and not self.message_queue.empty():
            try:
                topic, msg, qos = self.message_queue.get_nowait()
                info = self.client.publish(topic, msg, qos=qos)
                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    sent += 1
                else:
                    # 재시도 위해 다시 적재하고 중단
                    self._queue_message(topic, msg, qos)
                    break
            except Exception as e:
                logger.error(f"큐 플러시 중 오류: {e}")
                break
        if sent:
            logger.info(f"오프라인 큐 플러시 완료: {sent}개 전송")

    # -------------------- 재연결/하트비트 --------------------
    def _retry_reconnect(self):
        while not self.is_connected and self.reconnect_attempts < MAX_RECONNECT_ATTEMPTS:
            try:
                self.reconnect_attempts += 1
                logger.info(f"MQTT 재연결 시도 {self.reconnect_attempts}/{MAX_RECONNECT_ATTEMPTS}")
                self.client.reconnect()
                time.sleep(RECONNECT_DELAY)
            except Exception as e:
                logger.error(f"재연결 실패: {e}")
                time.sleep(RECONNECT_DELAY)

    def _start_heartbeat(self):
        if self.heartbeat_running:
            return
        self.heartbeat_running = True
        self.heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True, name=f"mqtt-heartbeat-{MQTT_CLIENT_ID}")
        self.heartbeat_thread.start()
        logger.info("Heartbeat 시작")

    def _stop_heartbeat(self):
        self.heartbeat_running = False
        if self.heartbeat_thread and self.heartbeat_thread.is_alive():
            self.heartbeat_thread.join(timeout=5)
            logger.info("Heartbeat 중지")

    def _heartbeat_loop(self):
        while self.heartbeat_running:
            try:
                if self.is_connected:
                    # 추후 실제 측정 FPS를 넣어 전달
                    self.publish_heartbeat(fps=3.0, buffer_size=self.message_queue.qsize())
                time.sleep(HEARTBEAT_INTERVAL)
            except Exception as e:
                logger.error(f"Heartbeat 루프 오류: {e}")
