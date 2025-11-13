#!/usr/bin/env python3
"""
HLS 스트림 파이프라인 간단 테스트
S3 업로드 없이 HLS 스트림이 제대로 처리되는지만 확인
"""
import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from emb.src.camera.hls_capture import HlsCapture
from emb.src.core.integrated_pipeline import IntegratedPipeline


def main():
    hls_url = os.getenv(
        "HLS_URL",
        "https://its.jinju.go.kr/its/cctv/1000001200.stream/playlist.m3u8"
    )

    print("=" * 60)
    print("🧪 HLS 파이프라인 간단 테스트")
    print("=" * 60)
    print(f"HLS URL: {hls_url}")
    print("=" * 60 + "\n")

    # HLS 캡처 생성
    print("📡 HLS 캡처 생성 중...")
    hls_capture = HlsCapture(url=hls_url, buffer_size=1)

    # 파이프라인 생성 (S3 비활성화, MQTT 비활성화)
    print("\n🚀 파이프라인 초기화 중...")
    pipeline = IntegratedPipeline(
        capture=hls_capture,
        frame_width=1280,   # 처리 해상도 (다운스케일)
        frame_height=720,
        fps=15,
        max_queue=3,
        enable_plate_detection=False,   # 번호판 비활성화 (빠른 테스트)
        enable_clip_saving=False,        # 영상 저장 비활성화
        enable_display=False,
        enable_s3_upload=False,          # S3 비활성화
        mqtt_client=None,                # MQTT 비활성화
        site_id="test_site",
        camera_id="test_hls"
    )

    # 실행
    print("\n▶️  파이프라인 시작 (Ctrl+C로 종료)...\n")
    try:
        pipeline.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  사용자가 중단했습니다.")


if __name__ == "__main__":
    main()
