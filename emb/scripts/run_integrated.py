"""
통합 위반 탐지 파이프라인 실행 스크립트
"""
from emb.src.camera.csi_capture import CsiConfig
from emb.src.core.integrated_pipeline import IntegratedPipeline
from emb.mqtt.mqtt_client import MQTTClient
import os


def main():
    # DISPLAY 환경변수 제거 (헤드리스 모드)
    # nvarguscamerasrc가 EGL 초기화를 시도하지 않도록 DISPLAY를 unset
    if 'DISPLAY' in os.environ:
        print(f"⚠️  DISPLAY 환경변수 감지됨 ({os.environ['DISPLAY']}) - 헤드리스 모드를 위해 제거")
        del os.environ['DISPLAY']

    # 환경변수에서 설정 읽기
    site_id = os.getenv("SITE_ID", "siteA")
    camera_id = os.getenv("CAMERA_ID", "cam01")

    # MQTT 클라이언트 초기화 및 연결
    print("🔌 MQTT 클라이언트 초기화 중...")
    mqtt_client = MQTTClient()

    try:
        if mqtt_client.connect():
            print("✅ MQTT 브로커 연결 성공!")
        else:
            print("⚠️  MQTT 브로커 연결 실패 - MQTT 없이 계속 진행")
            mqtt_client = None
    except Exception as e:
        print(f"⚠️  MQTT 초기화 오류: {e}")
        print("   MQTT 없이 계속 진행")
        mqtt_client = None

    # 카메라 설정
    cfg = CsiConfig(
        sensor_id=0,        # CAM0
        width=1280,
        height=720,
        fps=15,             # 목표 15 FPS
        flip_method=0       # 회전 없음
    )

    # 파이프라인 생성
    pipeline = IntegratedPipeline(
        cfg=cfg,
        max_queue=5,
        enable_plate_detection=True,   # 번호판 인식 활성화
        enable_clip_saving=True,        # 영상 저장 활성화
        enable_display=False,           # 화면 출력 비활성화 (헤드리스 모드)
        output_dir="emb/data/outputs/violations",
        mqtt_client=mqtt_client,
        site_id=site_id,
        camera_id=camera_id
    )

    # 실행
    try:
        pipeline.run()
    finally:
        # 종료 시 MQTT 연결 닫기
        if mqtt_client:
            print("\n🔌 MQTT 클라이언트 종료 중...")
            mqtt_client.disconnect()


if __name__ == "__main__":
    main()
