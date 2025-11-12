#!/usr/bin/env python3
"""
v2 파이프라인 HLS 스트림 테스트
사용법: python scripts/test_hls.py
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
from emb.src.camera.hls_capture import HlsCapture
from pipeline.main_pipeline import RoadCopPipeline


def main():
    # HLS URL (환경변수 또는 기본값)
    hls_url = os.getenv(
        "HLS_URL",
        "https://its.jinju.go.kr/its/cctv/1000001200.stream/playlist.m3u8"
    )

    # 설정
    config_path = "config/model_config.yaml"
    output_dir = "test_outputs/hls"
    max_frames = 100000  # 테스트용으로 100프레임만

    print("=" * 70)
    print("🚗 Road-Cop v2 Pipeline - HLS Stream Test")
    print("=" * 70)
    print(f"HLS URL: {hls_url}")
    print(f"Config: {config_path}")
    print(f"Output: {output_dir}")
    print(f"Max frames: {max_frames}")
    print("=" * 70)
    print()

    # HLS 캡처 생성
    print("📡 HLS 캡처 초기화 중...")
    hls_capture = HlsCapture(url=hls_url, buffer_size=1)

    try:
        hls_capture.open()
        print("✓ HLS 스트림 연결 성공\n")
    except Exception as e:
        print(f"❌ HLS 연결 실패: {e}")
        return

    # 파이프라인 초기화
    print("🚀 파이프라인 초기화 중...")
    try:
        pipeline = RoadCopPipeline(config_path=config_path)
        print()
    except Exception as e:
        print(f"❌ 파이프라인 초기화 실패: {e}")
        hls_capture.close()
        return

    # 프레임 처리 루프
    print("▶️  프레임 처리 시작 (Ctrl+C로 종료)...")
    print()

    frame_count = 0
    violation_count = 0

    try:
        while frame_count < max_frames:
            # 프레임 읽기
            ok, frame = hls_capture.read()
            if not ok:
                print(f"[WARN] 프레임 읽기 실패 (frame {frame_count})")
                continue

            # 파이프라인 처리
            result = pipeline.process_frame(frame)

            # 위반 확인
            if result and result.get('new_violations'):
                for v in result['new_violations']:
                    violation_count += 1
                    print(f"🚨 위반 감지 #{violation_count}: {v.violation_type} (track_id={v.track_id})")

            frame_count += 1

            # 진행 상황 표시
            if frame_count % 10 == 0:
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
        hls_capture.close()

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
