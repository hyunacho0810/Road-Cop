# app/utils/mqtt_manager.py
import os
from fastapi_mqtt import FastMQTT, MQTTConfig
from gmqtt.mqtt.constants import MQTTv311
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger("uvicorn.error")

# MQTT 설정
mqtt_config = MQTTConfig(
    host=os.getenv("MQTT_BROKER_HOST", "localhost"),
    port=int(os.getenv("MQTT_BROKER_PORT", 1883)),
    username=os.getenv("MQTT_USERNAME"),
    password=os.getenv("MQTT_PASSWORD"),
    keepalive=60,
    version=MQTTv311,
    # 재연결 설정
    reconnect_retries=5,
    reconnect_delay=5,
    # 세션 유지 (중요!)
    clean_session=False,
    # QoS 기본값
    qos=1
)

# logger.info(
#     f"🟡 MQTT 설정: host={mqtt_config.host}, port={mqtt_config.port}, user={mqtt_config.username}"
# )


# FastMQTT 인스턴스 생성 (싱글톤처럼 동작)
mqtt_client = FastMQTT(config=mqtt_config)