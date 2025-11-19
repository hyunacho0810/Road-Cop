#!/usr/bin/env python3
"""
Road-Cop v5 통합 서비스 실행 스크립트

실행 방법:
  프로젝트 루트에서:
    python -m emb.ai.v5.run_integrated_service

  또는 emb/ai/v5 디렉토리에서:
    python run_integrated_service.py
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# 🔑 emb/.env 파일 로드
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# ---------------------------------------------------------------------
# PYTHONPATH에 "emb" 루트 추가
#   __file__ = .../S13P31A302/emb/ai/v5/run_integrated_service.py
#   parent.parent.parent = .../S13P31A302/emb
# ---------------------------------------------------------------------
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

# v5 디렉토리도 추가 (service / pipeline 상대 import용)
v5_root = Path(__file__).resolve().parent
sys.path.insert(0, str(v5_root))

# 통합 서비스 import
from service.integrated_service import RoadCopIntegratedService, CameraConfig


def main():
    print("=" * 70)
    print("🚗 Road-Cop v5 통합 서비스 시작")
    print("=" * 70)

    v5_dir = Path(__file__).resolve().parent
    config_path = v5_dir / "config" / "model_config.yaml"

    # 🔑 환경변수에서 CCTV ID 읽기
    cctv_id = int(os.getenv("CCTV_ID", "0"))
    if cctv_id == 0:
        print("⚠️ WARNING: CCTV_ID가 설정되지 않았습니다. .env 파일을 확인하세요.")

    camera_configs = [
        # CSI 카메라
        CameraConfig(
            camera_id="csi_01",
            camera_type="csi",
            source="0",
            site_id="site_001",
            cctv_id=cctv_id,
            enabled=False,
        ),

        # HLS
        CameraConfig(
            camera_id="hls_test",
            camera_type="hls",
            source="https://utis.changwon.go.kr/live/video7.stream/playlist.m3u8",        # 창원 실시간
            # source="https://its.jinju.go.kr/its/cctv/1000002175.stream/playlist.m3u8",      # 진주 실시간
            #source= "https://strm4.spatic.go.kr/live/338.stream/playlist.m3u8",              # 역삼역 사거리 실시간
            site_id="jinju_001",
            cctv_id=cctv_id,
            enabled=True,  # 테스트 시 비활성화
        ),

        # MP4 (테스트용)
        CameraConfig(
            camera_id="video_test",
            camera_type="mp4",
            source="/home/roadcop/workspace/S13P31A302/emb/tests/fixtures/stopline.mp4",
            site_id="video_test",
            cctv_id=cctv_id,
            enabled=False,  # MP4 테스트 활성화
        ),
    ]

    service = RoadCopIntegratedService(
        camera_configs=camera_configs,
        config_path=str(config_path),
        enable_mqtt=True,
        enable_s3_upload=True,
    )

    try:
        service.initialize()
        service.run()
    except KeyboardInterrupt:
        print("\n⚠️ 사용자가 종료(Ctrl+C)를 요청했습니다.")
    except Exception as e:
        print(f"\n❌ 서비스 실행 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()
    finally:
        service.shutdown()


if __name__ == "__main__":
    main()
