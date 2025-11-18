#!/usr/bin/env python3
"""
HLS 스트림 위반 탐지 파이프라인 실행 스크립트
m3u8 스트림을 받아서 실시간으로 위반 탐지 수행
"""
import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from emb.src.camera.hls_capture import HlsCapture
from emb.src.core.integrated_pipeline import IntegratedPipeline
from emb.mqtt.mqtt_client import MQTTClient


def main():
    # 환경변수에서 설정 읽기
    site_id = os.getenv("SITE_ID", "jinju_site")
    camera_id = os.getenv("CAMERA_ID", "cctv_1000001200")
    hls_url = os.getenv(
        "HLS_URL",
        "https://its.jinju.go.kr/its/cctv/1000001200.stream/playlist.m3u8"
    )

    print("=" * 60)
    print("🌐 HLS 스트림 위반 탐지 시작")
    print("=" * 60)
    print(f"Site ID: {site_id}")
    print(f"Camera ID: {camera_id}")
    print(f"HLS URL: {hls_url}")
    print("=" * 60 + "\n")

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

    # HLS 캡처 생성
    print(f"\n📡 HLS 캡처 생성 중...")
    hls_capture = HlsCapture(
        url=hls_url,
        buffer_size=1  # 지연 최소화
    )

    # 파이프라인 생성
    # HLS 스트림은 일반적으로 해상도가 다양하므로
    # 첫 프레임을 읽어서 해상도를 확인하거나 고정값 사용
    print("\n🚀 파이프라인 초기화 중...")
    pipeline = IntegratedPipeline(
        capture=hls_capture,
        frame_width=2048,   # HLS 스트림 해상도 (테스트에서 확인됨)
        frame_height=1536,
        fps=15,             # 목표 FPS (실제 스트림은 더 빠를 수 있음)
        max_queue=5,
        enable_plate_detection=True,   # 번호판 인식 활성화
        enable_clip_saving=True,        # 영상 저장 활성화
        enable_display=False,           # 화면 출력 비활성화 (헤드리스)
        output_dir="emb/data/outputs/hls_violations",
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
