#!/usr/bin/env python3
"""
v2 파이프라인 CSI 카메라 테스트
사용법: python scripts/test_csi.py
"""
import sys
import os
from pathlib import Path

# v2 디렉토리로 이동
v2_root = Path(__file__).resolve().parent.parent
os.chdir(str(v2_root))

# 프로젝트 루트를 Python 경로에 추가 (roadcop/)
project_root = v2_root.parent.parent
sys.path.insert(0, str(project_root))

# v2 디렉토리도 경로에 추가
sys.path.insert(0, str(v2_root))

import cv2
from emb.src.camera.csi_capture import CsiCapture, CsiConfig
from pipeline.main_pipeline import RoadCopPipeline


def main():
    # CSI 카메라 설정
    sensor_id = int(os.getenv("SENSOR_ID", "0"))  # 0: CAM0, 1: CAM1
    width = int(os.getenv("WIDTH", "1280"))
    height = int(os.getenv("HEIGHT", "720"))
    fps = int(os.getenv("FPS", "15"))
    flip_method = int(os.getenv("FLIP", "0"))

    # 파이프라인 설정
    config_path = "config/model_config.yaml"
    output_dir = "test_outputs/csi"
    max_frames = int(os.getenv("MAX_FRAMES", "300"))  # 기본 300프레임 (20초 @ 15fps)

    print("=" * 70)
    print("🚗 Road-Cop v2 Pipeline - CSI Camera Test")
    print("=" * 70)
    print(f"Sensor ID: {sensor_id}")
    print(f"Resolution: {width}x{height}")
    print(f"FPS: {fps}")
    print(f"Flip method: {flip_method}")
    print(f"Config: {config_path}")
    print(f"Output: {output_dir}")
    print(f"Max frames: {max_frames}")
    print("=" * 70)
    print()

    # CSI 카메라 설정
    print("📹 CSI 카메라 초기화 중...")
    csi_config = CsiConfig(
        sensor_id=sensor_id,
        width=width,
        height=height,
        fps=fps,
        flip_method=flip_method
    )
    csi_capture = CsiCapture(csi_config)

    try:
        csi_capture.open()
        print("✓ CSI 카메라 열기 성공\n")
    except Exception as e:
        print(f"❌ CSI 카메라 열기 실패: {e}")
        print("\n힌트:")
        print("  - Jetson 보드에서 실행 중인지 확인하세요")
        print("  - CSI 카메라가 제대로 연결되어 있는지 확인하세요")
        print("  - sensor_id가 올바른지 확인하세요 (0 또는 1)")
        return

    # 파이프라인 초기화
    print("🚀 파이프라인 초기화 중...")
    try:
        pipeline = RoadCopPipeline(config_path=config_path)
        print()
    except Exception as e:
        print(f"❌ 파이프라인 초기화 실패: {e}")
        csi_capture.close()
        return

    # 프레임 처리 루프
    print("▶️  프레임 처리 시작 (Ctrl+C로 종료)...")
    print()

    frame_count = 0
    violation_count = 0
    failed_reads = 0

    try:
        while frame_count < max_frames:
            # 프레임 읽기
            ok, frame = csi_capture.read()
            if not ok:
                failed_reads += 1
                if failed_reads > 10:
                    print(f"\n❌ 10회 연속 프레임 읽기 실패. 종료합니다.")
                    break
                print(f"[WARN] 프레임 읽기 실패 (frame {frame_count}, 실패 횟수: {failed_reads})")
                continue

            failed_reads = 0  # 성공하면 리셋

            # 파이프라인 처리
            result = pipeline.process_frame(frame)

            # 위반 확인
            if result and result.get('new_violations'):
                for v in result['new_violations']:
                    violation_count += 1
                    print(f"🚨 위반 감지 #{violation_count}: {v.violation_type} (track_id={v.track_id})")

            frame_count += 1

            # 진행 상황 표시
            if frame_count % 30 == 0:
                print(f"[진행] {frame_count}/{max_frames} 프레임 처리됨 (위반: {violation_count}건)")

    except KeyboardInterrupt:
        print("\n\n⚠️  사용자가 중단했습니다.")
    except Exception as e:
        print(f"\n❌ 처리 중 오류: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 정리
        print("\n🧹 정리 중...")
        csi_capture.close()

        # 통계 출력
        print("\n" + "=" * 70)
        print("📊 처리 완료")
        print("=" * 70)
        print(f"총 프레임: {frame_count}")
        print(f"총 위반: {violation_count}건")

        if violation_count > 0:
            stats = pipeline.get_statistics()
            print(f"\n위반 유형별:")
            for vtype, count in stats.get('by_type', {}).items():
                print(f"  - {vtype}: {count}건")

        print("=" * 70)


if __name__ == "__main__":
    main()
