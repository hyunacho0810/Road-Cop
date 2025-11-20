"""
안정화된 차선 검출 테스트 스크립트
고정 CCTV 환경에서의 안정적인 차선 검출 테스트
"""
import cv2
import numpy as np
from pathlib import Path
import sys
import time

# 모듈 경로 추가
sys.path.append(str(Path(__file__).parent.parent))

from models.lane_detector import LaneDetector


def test_on_video(video_path: str,
                  model_path: str,
                  output_path: str = None,
                  use_stabilization: bool = True,
                  use_improved_polyline: bool = True):
    """
    영상 파일에서 안정화된 차선 검출 테스트

    Args:
        video_path: 입력 영상 경로
        model_path: 모델 경로
        output_path: 출력 영상 경로 (None이면 저장 안함)
        use_stabilization: 안정화 사용 여부
        use_improved_polyline: 개선된 polyline 사용 여부
    """
    print(f"\n{'='*80}")
    print(f"🎥 안정화된 차선 검출 테스트")
    print(f"{'='*80}")
    print(f"입력 영상: {video_path}")
    print(f"안정화: {'ON' if use_stabilization else 'OFF'}")
    print(f"개선 Polyline: {'ON' if use_improved_polyline else 'OFF'}")

    # 영상 열기
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ 영상을 열 수 없습니다: {video_path}")
        return

    # 영상 정보
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = total_frames / fps if fps > 0 else None

    print(f"\n영상 정보:")
    print(f"  - 해상도: {width}x{height}")
    print(f"  - FPS: {fps:.2f}")
    print(f"  - 총 프레임: {total_frames}")
    print(f"  - 길이: {duration:.2f}초" if duration else "  - 길이: 알 수 없음")

    # 차선 검출기 초기화
    detector = LaneDetector(
        model_path=model_path,
        device='cuda',
        use_stabilization=use_stabilization,
        fps=int(fps),
        video_duration=duration,
        use_improved_polyline=use_improved_polyline
    )

    # 출력 영상 설정
    writer = None
    if output_path:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        print(f"\n출력 영상: {output_path}")

    # 처리 시작
    print(f"\n{'='*80}")
    print("처리 시작...")
    print(f"{'='*80}\n")

    frame_idx = 0
    total_time = 0
    lane_counts = []

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_idx += 1

            # 차선 검출
            start_time = time.time()
            lanes = detector.detect(frame)
            elapsed = time.time() - start_time
            total_time += elapsed

            lane_counts.append(len(lanes))

            # 시각화
            vis_frame = draw_lanes_on_frame(frame, lanes)

            # 정보 표시
            info_text = [
                f"Frame: {frame_idx}/{total_frames}",
                f"Lanes: {len(lanes)}",
                f"FPS: {1/elapsed:.1f}",
                f"Stabilization: {'ON' if use_stabilization else 'OFF'}"
            ]

            # 안정화 통계
            if use_stabilization:
                stats = detector.get_stabilizer_stats()
                if 'temporal' in stats:
                    t_stats = stats['temporal']
                    info_text.append(f"Buffer: {t_stats['buffer_fill']*100:.0f}%")
                if 'fixed_camera' in stats:
                    f_stats = stats['fixed_camera']
                    if f_stats['is_calibrated']:
                        info_text.append(f"Calibrated: YES")
                        info_text.append(f"Ref Used: {f_stats['reference_usage_rate']*100:.0f}%")

            # 텍스트 그리기
            y_offset = 30
            for text in info_text:
                cv2.putText(vis_frame, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                y_offset += 30

            # 출력 영상 저장
            if writer:
                writer.write(vis_frame)

            # 화면 표시 (옵션)
            cv2.imshow('Stabilized Lane Detection', vis_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n사용자 중단")
                break

            # 진행률 표시
            if frame_idx % 30 == 0:
                progress = frame_idx / total_frames * 100
                avg_fps = frame_idx / total_time if total_time > 0 else 0
                print(f"  Progress: {progress:.1f}% | "
                      f"Frame: {frame_idx}/{total_frames} | "
                      f"Avg FPS: {avg_fps:.1f}")

    finally:
        cap.release()
        if writer:
            writer.release()
        cv2.destroyAllWindows()

    # 최종 통계
    print(f"\n{'='*80}")
    print("처리 완료!")
    print(f"{'='*80}")
    print(f"총 처리 프레임: {frame_idx}")
    print(f"총 처리 시간: {total_time:.2f}초")
    print(f"평균 FPS: {frame_idx/total_time:.2f}" if total_time > 0 else "평균 FPS: N/A")
    print(f"평균 차선 개수: {np.mean(lane_counts):.1f}개")
    print(f"차선 개수 표준편차: {np.std(lane_counts):.1f}")

    # 안정화 통계
    if use_stabilization:
        print(f"\n[안정화 통계]")
        stats = detector.get_stabilizer_stats()

        if 'temporal' in stats:
            t_stats = stats['temporal']
            print(f"시간적 안정화:")
            print(f"  - 수용 비율: {t_stats['acceptance_rate']*100:.1f}%")
            print(f"  - 버퍼 채움: {t_stats['buffer_fill']*100:.1f}%")

        if 'fixed_camera' in stats:
            f_stats = stats['fixed_camera']
            print(f"고정 카메라 안정화:")
            print(f"  - 캘리브레이션: {'완료' if f_stats['is_calibrated'] else '미완료'}")
            print(f"  - 기준 차선 사용 비율: {f_stats['reference_usage_rate']*100:.1f}%")


def draw_lanes_on_frame(frame: np.ndarray, lanes: list) -> np.ndarray:
    """
    프레임에 차선 그리기

    Args:
        frame: 원본 프레임
        lanes: 차선 리스트

    Returns:
        vis_frame: 시각화된 프레임
    """
    vis = frame.copy()

    # 차선 타입별 색상
    colors = {
        'white_solid': (255, 255, 255),
        'white_dotted': (200, 200, 200),
        'yellow_solid': (0, 255, 255),
        'yellow_dotted': (0, 220, 220)
    }

    for lane in lanes:
        points = lane['points']
        lane_type = lane['lane_type']
        color = colors.get(lane_type, (0, 255, 0))

        # Polyline 그리기
        if len(points) >= 2:
            pts = np.array([(int(x), int(y)) for x, y in points], np.int32)
            pts = pts.reshape((-1, 1, 2))

            thickness = 4 if 'solid' in lane_type else 3

            # 점선/실선 구분
            if 'dotted' in lane_type:
                # 점선
                seg_len = 15
                for i in range(0, len(points) - 1, seg_len * 2):
                    end_idx = min(i + seg_len, len(points) - 1)
                    seg = np.array([(int(x), int(y)) for x, y in points[i:end_idx + 1]], np.int32)
                    seg = seg.reshape((-1, 1, 2))
                    cv2.polylines(vis, [seg], False, color, thickness, lineType=cv2.LINE_AA)
            else:
                # 실선
                cv2.polylines(vis, [pts], False, color, thickness, lineType=cv2.LINE_AA)

    return vis


def compare_with_without_stabilization(video_path: str, model_path: str):
    """
    안정화 ON/OFF 비교 테스트
    """
    print(f"\n{'='*80}")
    print("🔬 안정화 ON/OFF 비교 테스트")
    print(f"{'='*80}\n")

    # 안정화 OFF
    print("1️⃣  안정화 OFF 테스트")
    test_on_video(
        video_path=video_path,
        model_path=model_path,
        output_path="output_no_stabilization.mp4",
        use_stabilization=False,
        use_improved_polyline=False
    )

    print("\n" + "="*80 + "\n")

    # 안정화 ON
    print("2️⃣  안정화 ON 테스트")
    test_on_video(
        video_path=video_path,
        model_path=model_path,
        output_path="output_with_stabilization.mp4",
        use_stabilization=True,
        use_improved_polyline=True
    )


if __name__ == "__main__":
    # 설정
    VIDEO_PATH = "test_video.mp4"  # 테스트 영상 경로
    MODEL_PATH = "../checkpoints/line_detect/lane_seg_epoch40.pt"

    # 단일 테스트
    test_on_video(
        video_path=VIDEO_PATH,
        model_path=MODEL_PATH,
        output_path="output_stabilized.mp4",
        use_stabilization=True,
        use_improved_polyline=True
    )

    # 비교 테스트 (옵션)
    # compare_with_without_stabilization(VIDEO_PATH, MODEL_PATH)
