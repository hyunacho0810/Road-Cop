#!/usr/bin/env python3
"""
Road-Cop v4 파이프라인 테스트 스크립트
MQTT/S3 없이 파이프라인만 단독 테스트
"""

import sys
from pathlib import Path

# PYTHONPATH 설정
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

v4_root = Path(__file__).resolve().parent
sys.path.insert(0, str(v4_root))

import cv2
import time
from pipeline.main_pipeline import RoadCopPipeline


def test_pipeline_with_video(video_path: str, max_frames: int = 100):
    """
    비디오 파일로 파이프라인 테스트

    Args:
        video_path: 비디오 파일 경로
        max_frames: 최대 처리 프레임 수
    """
    print("\n" + "=" * 70)
    print("🧪 Road-Cop v4 파이프라인 테스트")
    print("=" * 70)
    print(f"📹 비디오: {video_path}")
    print(f"🎬 최대 프레임: {max_frames}")
    print("=" * 70 + "\n")

    # 설정 파일 경로
    v4_dir = Path(__file__).resolve().parent
    config_path = v4_dir / "config" / "model_config.yaml"

    # 파이프라인 초기화
    pipeline = RoadCopPipeline(config_path=str(config_path))

    # 비디오 열기
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ 비디오를 열 수 없습니다: {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"📊 비디오 정보: {fps:.1f} FPS, {total_frames} 프레임\n")

    frame_idx = 0
    violation_count = 0
    start_time = time.time()

    try:
        while frame_idx < max_frames:
            ret, frame = cap.read()
            if not ret:
                print("\n📌 비디오 끝")
                break

            # 프레임 처리
            result = pipeline.process_frame(frame)

            # 위반 감지 확인
            if result.get('violations'):
                violation_count += len(result['violations'])
                for v in result['violations']:
                    print(f"\n🚨 위반 감지! Frame #{frame_idx}")
                    print(f"   - Type: {v['type']}")
                    print(f"   - 차량 ID: {v['vehicle_id']}")
                    print(f"   - 신뢰도: {v['confidence']:.2f}")

            # 산출물 생성 확인
            if result.get('outputs_generated'):
                for output in result['outputs_generated']:
                    print(f"\n✅ 산출물 생성 완료!")
                    print(f"   - 위반 ID: {output['violation_id']}")
                    print(f"   - 이미지: {output.get('image_path', 'N/A')}")
                    print(f"   - 비디오: {output.get('video_path', 'N/A')}")
                    print(f"   - JSON: {output.get('json_path', 'N/A')}")

            frame_idx += 1

            # 진행 상황 출력
            if frame_idx % 10 == 0:
                elapsed = time.time() - start_time
                fps_current = frame_idx / elapsed if elapsed > 0 else 0
                print(f"⏱️  프레임 {frame_idx}/{max_frames} | "
                      f"{fps_current:.1f} FPS | "
                      f"위반: {violation_count}건", end='\r')

    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자가 중단했습니다.")

    finally:
        cap.release()
        elapsed = time.time() - start_time

        print("\n\n" + "=" * 70)
        print("📊 테스트 결과")
        print("=" * 70)
        print(f"✅ 처리 프레임: {frame_idx}")
        print(f"⏱️  소요 시간: {elapsed:.1f}초")
        print(f"🚀 평균 FPS: {frame_idx / elapsed if elapsed > 0 else 0:.1f}")
        print(f"🚨 위반 감지: {violation_count}건")
        print("=" * 70)


if __name__ == "__main__":
    # 테스트 비디오 경로
    video_path = "/home/roadcop/workspace/S13P31A302/emb/tests/fixtures/test4.mp4"

    # 테스트 실행
    test_pipeline_with_video(video_path, max_frames=200)
