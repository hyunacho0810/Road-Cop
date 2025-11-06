# emb/mqtt/messagge_formatter.py
import json
from datetime import datetime
from typing import Dict, Any
from emb.config.mqtt_config import MQTT_CLIENT_ID


class MessageFormatter:
    """MQTT로 전송할 메시지를 JSON 형식으로 변환"""

    @staticmethod
    def format_status(status: str, info: Dict[str, Any] | None = None) -> str:
        """
        시스템 상태(status) 메시지 포맷
        retain=True로 발행됨
        """
        message = {
            "schema_version": "v1",
            "client_id": MQTT_CLIENT_ID,
            "status": status,  # online / offline / error 등
            "timestamp": datetime.now().isoformat()
        }
        if info:
            message.update(info)
        return json.dumps(message, ensure_ascii=False, separators=(",", ":"))

    @staticmethod
    def format_heartbeat(fps: float, buffer_size: int = 0) -> str:
        """
        heartbeat 메시지 포맷 (정기 전송)
        """
        message = {
            "schema_version": "v1",
            "client_id": MQTT_CLIENT_ID,
            "timestamp": datetime.now().isoformat(),
            "fps": round(fps, 2),
            "buffer_size": buffer_size
        }
        return json.dumps(message, ensure_ascii=False, separators=(",", ":"))

    @staticmethod
    def format_violation_detected(metadata: Dict[str, Any]) -> str:
        """
        violation/detected 메시지 포맷
        """
        message = {
            "schema_version": "v1",
            "event_id": metadata.get("event_id"),
            "timestamp": metadata.get("timestamp", datetime.now().isoformat()),
            "site_id": metadata.get("site_id"),
            "camera_id": metadata.get("camera_id"),
            "vehicle_id": metadata.get("vehicle_id"),
            "violation_type": metadata.get("violation_type"),
            "confidence": metadata.get("confidence")
        }
        return json.dumps(message, ensure_ascii=False, separators=(",", ":"))

    @staticmethod
    def format_violation_uploaded(metadata: Dict[str, Any]) -> str:
        """
        violation/uploaded 메시지 포맷
        """
        message = {
            "schema_version": "v1",
            "event_id": metadata.get("event_id"),
            "timestamp": datetime.now().isoformat(),
            "s3": {
                "key": metadata.get("s3_key"),
                "etag": metadata.get("etag"),
                "size": metadata.get("size")
            }
        }
        return json.dumps(message, ensure_ascii=False, separators=(",", ":"))
