"""
실시간 모니터링 시각화 테스트 스크립트
매 프레임마다 차량/횡단보도/정지선/차선을 시각화하고
위반 발생 시 빨간색으로 표시
"""
import sys
import cv2
import argparse
from pathlib import Path

# Add project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from pipeline.main_pipeline import RoadCopPipeline


def test_realtime_visualization(
    video_path: str,
    config_path: str = "config/model_config.yaml",
    output_video: str = None,
    display: bool = True
):
    """
    실시간 시각화 테스트

    Args:
        video_path: 입력 비디오 파일 경로
        config_path: Config 파일 경로
        output_video: 출력 비디오 저장 경로 (옵션)
        display: 화면 표시 여부
    """
    print("\n" + "=" * 70)
    print("🎥 실시간 모니터링 시각화 테스트")
    print("=" * 70)
    print(f"입력 비디오: {video_path}")
    if output_video:
        print(f"출력 비디오: {output_video}")
    print("=" * 70)

    # 비디오 열기
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ 비디오를 열 수 없습니다: {video_path}")
        return

    # 비디오 정보
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"\n📊 비디오 정보:")
    print(f"  - FPS: {fps}")
    print(f"  - 해상도: {width}x{height}")
    print(f"  - 총 프레임: {total_frames}")

    # Pipeline 초기화
    print("\n🚗 Pipeline 초기화 중...")
    pipeline = RoadCopPipeline(config_path=config_path)

    # 비디오 출력 설정
    writer = None
    if output_video:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(output_video, fourcc, fps, (width, height))

    # 프레임 처리
    print("\n▶️  프레임 처리 시작...")
    print("  - ESC 키를 누르면 종료합니다")
    print("  - SPACE 키를 누르면 일시정지합니다\n")

    frame_count = 0
    violation_count = 0
    paused = False

    try:
        while True:
            if not paused:
                ret, frame = cap.read()
                if not ret:
                    print("\n✅ 모든 프레임 처리 완료!")
                    break

                # Pipeline 처리
                result = pipeline.process_frame(frame)

                # 시각화 프레임 가져오기
                vis_frame = result.get('visualization', frame)

                # 프레임 정보 오버레이
                info_text = f"Frame: {frame_count}/{total_frames} | Violations: {violation_count}"
                cv2.putText(vis_frame, info_text, (10, height - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                # 위반 카운트 업데이트
                if result.get('violations'):
                    violation_count += len(result['violations'])

                frame_count += 1

                # 비디오 저장
                if writer:
                    writer.write(vis_frame)

                # 화면 표시
                if display:
                    cv2.imshow('Road-Cop Real-time Monitoring', vis_frame)

            # 키 입력 처리
            if display:
                key = cv2.waitKey(1) & 0xFF

                if key == 27:  # ESC
                    print("\n⏹️  사용자가 중단했습니다.")
                    break
                elif key == 32:  # SPACE
                    paused = not paused
                    if paused:
                        print("⏸️  일시정지 (SPACE로 재개)")
                    else:
                        print("▶️  재생 중...")

    except KeyboardInterrupt:
        print("\n⏹️  사용자가 중단했습니다.")

    finally:
        # 정리
        cap.release()
        if writer:
            writer.release()
        if display:
            cv2.destroyAllWindows()

        # 최종 통계
        print("\n" + "=" * 70)
        print("📊 처리 통계")
        print("=" * 70)
        print(f"처리된 프레임: {frame_count}/{total_frames}")
        print(f"감지된 위반: {violation_count}건")

        if output_video:
            print(f"\n💾 출력 비디오 저장됨: {output_video}")

        print("=" * 70)


def main():
    parser = argparse.ArgumentParser(
        description="Road-Cop 실시간 모니터링 시각화 테스트"
    )
    parser.add_argument(
        "--video",
        type=str,
        required=True,
        help="입력 비디오 파일 경로"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/model_config.yaml",
        help="Config 파일 경로 (기본값: config/model_config.yaml)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="출력 비디오 파일 경로 (옵션)"
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="화면 표시 비활성화 (서버 환경)"
    )

    args = parser.parse_args()

    # 테스트 실행
    test_realtime_visualization(
        video_path=args.video,
        config_path=args.config,
        output_video=args.output,
        display=not args.no_display
    )


if __name__ == "__main__":
    main()
