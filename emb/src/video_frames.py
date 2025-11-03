import time
from typing import Iterator, Tuple, Union
import cv2
import numpy as np
import os

Frame = Tuple[int, int, np.ndarray]  # (index, ts_ms, image)

def _gstreamer_csi_pipeline(width=1280, height=720, fps=30) -> str:
    # nvarguscamerasrc -> BGR for OpenCV
    return (
        f"nvarguscamerasrc ! "
        f"video/x-raw(memory:NVMM), width=(int){width}, height=(int){height}, "
        f"format=(string)NV12, framerate=(fraction){fps}/1 ! "
        f"nvvidconv ! video/x-raw, format=(string)BGRx ! "
        f"videoconvert ! video/x-raw, format=(string)BGR ! appsink"
    )

def open_capture(src: Union[str, int]) -> cv2.VideoCapture:
    """
    src:
      - 파일 경로(str)
      - 정수(0,1...)는 USB 웹캠
      - 'csi'는 Jetson CSI 카메라(/dev/video0, nvargus) 파이프라인
      - 'test'는 ./test_cam.mp4
    """
    if isinstance(src, str):
        if src == "csi":
            return cv2.VideoCapture(_gstreamer_csi_pipeline(), cv2.CAP_GSTREAMER)
        if src == "test":
            src = os.path.abspath("./test_cam.mp4")
        return cv2.VideoCapture(src)
    return cv2.VideoCapture(int(src))

def iter_video_frames(
    src: Union[str, int],
    target_fps: int = 15,
    max_frames: int | None = None,
) -> Iterator[Frame]:
    """
    비디오/카메라에서 target_fps로 시간 기반 샘플링.
    """
    cap = open_capture(src)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video source: {src}")

    # 소스 FPS 추정 (카메라일 때 0이 나올 수 있음)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    if src_fps <= 0:
        src_fps = 30.0  # 카메라/불명일 때 기본값

    frame_interval = 1.0 / src_fps
    emit_interval = 1.0 / float(target_fps)

    idx_src = 0
    idx_emit = 0
    last_emit_t = 0.0

    try:
        while True:
            ok, img = cap.read()
            if not ok or img is None:
                break

            t_src = idx_src * frame_interval  # 소스 타임라인
            if (t_src - last_emit_t) + 1e-9 >= emit_interval:
                ts_ms = int(time.monotonic() * 1000)
                yield idx_emit, ts_ms, img
                last_emit_t = t_src
                idx_emit += 1
                if max_frames is not None and idx_emit >= max_frames:
                    break

            idx_src += 1
    finally:
        cap.release()
