import cv2
import os
from pathlib import Path

# -----------------------------
# 설정
# -----------------------------
video_dir = Path(r"D:\yolo_data\rccar_video")
output_dir = Path(r"D:\yolo_data\rccar")
output_dir.mkdir(parents=True, exist_ok=True)

# 지원하는 동영상 확장자
video_exts = [".mp4", ".avi", ".mov", ".mkv"]


def extract_frames(video_path, save_dir, fps_interval=0.5):
    """
    - video_path : 비디오 파일 경로(Path)
    - save_dir   : 이미지 저장 경로(Path)
    - fps_interval: 몇 초마다 저장할지 (0.5초 = 2 FPS)
    """
    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        print(f"❌ 영상 열기 실패: {video_path}")
        return

    video_fps = cap.get(cv2.CAP_PROP_FPS)

    # 0.5초마다 저장 → frame_step = video_fps * 0.5
    frame_step = max(1, int(video_fps * fps_interval))

    frame_idx = 0
    saved_count = 0

    print(f"🎞 처리 중: {video_path.name} (FPS: {video_fps:.2f})")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 일정 간격마다 프레임 저장
        if frame_idx % frame_step == 0:
            save_path = save_dir / f"{video_path.stem}_frame_{saved_count:04d}.jpg"
            cv2.imwrite(str(save_path), frame)
            saved_count += 1

        frame_idx += 1

    cap.release()
    print(f"✅ {video_path.name} 완료 — 총 {saved_count}장 저장\n")


# -----------------------------
# 모든 영상 처리
# -----------------------------
video_files = [p for p in video_dir.iterdir() if p.suffix.lower() in video_exts]

if not video_files:
    print("❌ rccar_video 폴더에 mp4 영상이 없습니다.")
else:
    for video in video_files:
        extract_frames(video, output_dir, fps_interval=0.5)

print("🎉 모든 동영상 → 이미지 변환 완료 (0.5초 간격)!")
