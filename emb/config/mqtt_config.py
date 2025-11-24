# emb/config/mqtt_config.py
import os
from dotenv import load_dotenv
from pathlib import Path

# .env 파일 로드 (emb/.env)
dotenv_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=dotenv_path)

# MQTT Broker 설정
MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "127.0.0.1")
MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", 1883))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "jetson_user")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "your_password")
MQTT_CLIENT_ID = os.getenv("MQTT_CLIENT_ID", "jetson_orin_nano_001")

# Topic 구조
SITE_ID = os.getenv("SITE_ID", "siteA")
CAMERA_ID = os.getenv("CAMERA_ID", "cam01")

TOPIC_VIOLATION_DETECTED = f"traffic/{SITE_ID}/{CAMERA_ID}/violation/detected"
TOPIC_VIOLATION_UPLOADED = f"traffic/{SITE_ID}/{CAMERA_ID}/violation/complete"  # uploaded → complete로 변경
TOPIC_SYSTEM_STATUS = f"traffic/{SITE_ID}/{CAMERA_ID}/status"
TOPIC_HEARTBEAT = f"traffic/{SITE_ID}/{CAMERA_ID}/heartbeat"

# QoS 설정
QOS_VIOLATION = 1
QOS_STATUS = 1
QOS_HEARTBEAT = 0

# 재연결 설정
RECONNECT_DELAY = 5
MAX_RECONNECT_ATTEMPTS = 10

# 하트비트 설정 (초 단위)
HEARTBEAT_INTERVAL = 10

# 메시지 버퍼 설정
MAX_QUEUED_MESSAGES = 100
