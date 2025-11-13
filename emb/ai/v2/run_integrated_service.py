#!/usr/bin/env python3
"""
Road-Cop v2 통합 서비스 실행 스크립트

실행 방법:
  프로젝트 루트에서:
    python -m emb.ai.v2.run_integrated_service

  또는 ai/v2 디렉토리에서:
    python run_integrated_service.py
"""
import sys
from pathlib import Path

# 프로젝트 루트를 sys.path에 추가
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

# v2 디렉토리도 추가 (pipeline 등 상대 import를 위해)
v2_root = Path(__file__).resolve().parent
sys.path.insert(0, str(v2_root))

from service.integrated_service import RoadCopIntegratedService, CameraConfig


def main():
    """메인 실행 함수"""
    print("=" * 70)
    print("🚗 Road-Cop v2 통합 서비스 시작")
    print("=" * 70)

    # config 파일 경로 (절대 경로로 설정)
    v2_dir = Path(__file__).resolve().parent
    config_path = v2_dir / "config" / "model_config.yaml"

    # 카메라 설정
    camera_configs = [
        # CSI 카메라 (GStreamer Python 바인딩 사용)
        CameraConfig(
            camera_id="csi_camera_01",
            camera_type="csi",
            source="0",  # sensor_id
            site_id="site_001",
            enabled=True  # CSI 활성화
        ),

        # HLS 스트림 (테스트용 - 실제 URL로 변경)
        # CameraConfig(
        #     camera_id="hls_test",
        #     camera_type="hls",
        #     source="https://its.jinju.go.kr/its/cctv/1000001200.stream/playlist.m3u8",
        #     site_id="jinju_001",
        #     enabled=True
        # ),
    ]

    # 서비스 초기화
    service = RoadCopIntegratedService(
        camera_configs=camera_configs,
        config_path=str(config_path),
        enable_mqtt=False,  # MQTT 테스트 시 True로 변경
        enable_s3_upload=False  # S3 테스트 시 True로 변경
    )

    try:
        # 초기화 및 실행
        service.initialize()
        service.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  사용자가 종료를 요청했습니다.")
    except Exception as e:
        print(f"\n❌ 서비스 실행 중 오류: {e}")
        import traceback
        traceback.print_exc()
    finally:
        service.shutdown()


if __name__ == "__main__":
    main()
