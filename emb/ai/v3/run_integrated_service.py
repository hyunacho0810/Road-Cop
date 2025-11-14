#!/usr/bin/env python3
"""
Road-Cop v3 통합 서비스 실행 스크립트

실행 방법:
  프로젝트 루트에서:
    python -m emb.ai.v3.run_integrated_service

  또는 ai/v3 디렉토리에서:
    python run_integrated_service.py
"""

import sys
from pathlib import Path

# ---------------------------------------------------------------------
# PYTHONPATH에 프로젝트 루트를 추가
# ---------------------------------------------------------------------
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

# v3 디렉토리도 추가 (service / pipeline 상대 import용)
v3_root = Path(__file__).resolve().parent
sys.path.insert(0, str(v3_root))

# 통합 서비스 import
from service.integrated_service import RoadCopIntegratedService, CameraConfig


def main():
    print("=" * 70)
    print("🚗 Road-Cop v3 통합 서비스 시작")
    print("=" * 70)

    # -----------------------------------------------------------------
    # config/model_config.yaml (절대경로)
    # -----------------------------------------------------------------
    v3_dir = Path(__file__).resolve().parent
    config_path = v3_dir / "config" / "model_config.yaml"

    # -----------------------------------------------------------------
    # 카메라 설정
    # -----------------------------------------------------------------
    camera_configs = [
        # CSI 카메라 활성화 시 enabled=True
        CameraConfig(
            camera_id="csi_01",
            camera_type="csi",
            source="0",          # sensor_id
            site_id="site_001",
            enabled=False        # 필요하면 True 로
        ),

        # HLS 테스트 스트림
        CameraConfig(
            camera_id="hls_test",
            camera_type="hls",
            source="https://strm3.spatic.go.kr/live/299.stream/playlist.m3u8",
            site_id="jinju_001",
            enabled=True
        ),
    ]

    # -----------------------------------------------------------------
    # 서비스 객체 생성
    # -----------------------------------------------------------------
    service = RoadCopIntegratedService(
        camera_configs=camera_configs,
        config_path=str(config_path),
        enable_mqtt=False,       # 필요 시 True
        enable_s3_upload=False,  # 필요 시 True
    )

    # -----------------------------------------------------------------
    # 실행
    # -----------------------------------------------------------------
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
