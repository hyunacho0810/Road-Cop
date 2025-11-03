import time
from typing import Iterator, Tuple
import cv2
import numpy as np

Frame = Tuple[int, int, np.ndarray]  # (index, ts_ms, image)

def iter_video_frames(video_path: str, target_fps: int = 15) -> Iterator[Frame]:
    """비디오를 열어 정확히 target_fps 기준으로 시간 기반 샘플링."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")

    src_fps = cap.get(cv2.CAP_PROP_FPS)
    if not src_fps or src_fps <= 0:
        src_fps = 30  # 기본값
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_time = 1.0 / src_fps
    target_interval = 1.0 / target_fps

    idx = 0
    out_idx = 0
    last_emit_time = 0.0

    while True:
        ok, img = cap.read()
        if not ok:
            break

        current_time = idx * frame_time
        if current_time - last_emit_time >= target_interval:
            yield out_idx, int(time.time() * 1000), img
            last_emit_time = current_time
            out_idx += 1

        idx += 1

    cap.release()
