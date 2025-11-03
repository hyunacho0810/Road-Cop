# src/camera/csi_capture.py
from __future__ import annotations
import cv2
from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass
class CsiConfig:
    sensor_id: int = 0           # 카메라 인덱스 (0: CAM0, 1: CAM1)
    width: int = 1280
    height: int = 720
    fps: int = 30
    flip_method: int = 0         # 0~7 (nvarguscamerasrc의 영상 회전/반전)
    exposure_auto: bool = True   # True면 자동 노출
    exposure_time_us: Optional[int] = None  # 수동 노출 시 마이크로초
    wbmode: Optional[int] = None # 화이트밸런스 모드 (0=off, 1=auto, 2=incandescent, ...)
    capture_timeout_ms: int = 2000

class CsiCapture:
    def __init__(self, cfg: CsiConfig):
        self.cfg = cfg
        self.cap: Optional[cv2.VideoCapture] = None

    def _gst_pipeline(self) -> str:
        """
        nvarguscamerasrc → (NVMM) → nvvidconv → BGRx → videoconvert → BGR → appsink
        OpenCV가 바로 읽을 수 있게 appsink로 마무리.
        """
        w, h, fps = self.cfg.width, self.cfg.height, self.cfg.fps
        flip = self.cfg.flip_method

        # 옵션 파라미터 구성
        extra = []
        extra.append(f"sensor-id={self.cfg.sensor_id}")
        if not self.cfg.exposure_auto:
            extra.append("aeLock=true")
            if self.cfg.exposure_time_us:
                extra.append(f"exposuretimerange=\"{self.cfg.exposure_time_us} {self.cfg.exposure_time_us}\"")
        if self.cfg.wbmode is not None:
            extra.append(f"wbmode={self.cfg.wbmode}")

        src_opts = " ".join(extra)

        # caps: width/height/fps, NV12 → BGR로 변환
        # appsink에서 sync=false, drop=true로 지연 축적 방지
        pipeline = (
            f"nvarguscamerasrc {src_opts} ! "
            f"video/x-raw(memory:NVMM), width={w}, height={h}, framerate={fps}/1, format=NV12 ! "
            f"nvvidconv flip-method={flip} ! video/x-raw, format=BGRx ! "
            f"videoconvert ! video/x-raw, format=BGR ! "
            f"appsink sync=false drop=true max-buffers=1"
        )
        return pipeline

    def open(self) -> None:
        if self.cap is not None:
            return
        pipeline = self._gst_pipeline()
        self.cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
        if not self.cap.isOpened():
            self.cap = None
            raise RuntimeError("Failed to open CSI camera via GStreamer. "
                               "Check nvargus-daemon and camera connection.")

        # 읽기 타임아웃 설정 (지원되면)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.cap.set(cv2.CAP_PROP_FPS, self.cfg.fps)

    def read(self) -> Tuple[bool, Optional[any]]:
        """
        한 프레임 읽기. (ok, frame)
        ok=False면 frame은 None.
        """
        if self.cap is None:
            raise RuntimeError("Capture not opened. Call open() first.")
        ok, frame = self.cap.read()
        return ok, frame if ok else None

    def close(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    # 컨텍스트 매니저로도 사용 가능
    def __enter__(self) -> "CsiCapture":
        self.open()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
