# tests/test_mqtt.py
import paho.mqtt.client as mqtt # 테스트 위해서는 pip install paho-mqtt 필요 지금 requirments에는 안 해놓음
import json
import time

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ 브로커 연결 성공")
        # 응답 토픽 구독
        client.subscribe("server/violation/response/+")
        client.subscribe("device/+/heartbeat")
        print("📩 응답 토픽 구독 완료")
    else:
        print(f"❌ 연결 실패 (code: {rc})")

def on_message(client, userdata, msg):
    """서버 응답 수신"""
    print(f"\n📨 응답 수신!")
    print(f"Topic: {msg.topic}")
    print(f"Payload: {msg.payload.decode()}")
    try:
        response = json.loads(msg.payload.decode())
        print(json.dumps(response, indent=2, ensure_ascii=False))
    except:
        pass

# MQTT 클라이언트 생성
client = mqtt.Client(client_id="test_device_1")
client.on_connect = on_connect
client.on_message = on_message

# 브로커 연결
print("🔌 브로커 연결 중...")
client.connect("localhost", 1883, 60)
client.loop_start()

# 연결 대기
time.sleep(2)

# 'complete' 토픽 발행
complete_payload = {
    "device_id": "test_device_1",
    "status": "complete"
}
print("\n📤 'complete' 토픽 발행 중...")
client.publish("device/test_device_1/complete", json.dumps(complete_payload))

# 응답 대기
print("\n⏳ 서버 응답 대기 중... (10초)")
time.sleep(10)

# 연결 종료
client.loop_stop()
client.disconnect()
print("\n🛑 테스트 종료")