import cv2
from emb.src.camera.base_capture import BaseCapture

class Mp4Capture(BaseCapture):
    def __init__(self, file_path: str, loop: bool = False):
        self.file_path = file_path
        self.loop = loop
        self.cap = None

    def open(self):
        self.cap = cv2.VideoCapture(self.file_path)
        if not self.cap.isOpened():
            raise RuntimeError(f"MP4 파일을 열 수 없습니다: {self.file_path}")

        # FPS 정보
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        if self.fps <= 0:
            self.fps = 30  # fallback
        self.frame_delay = 1.0 / self.fps

    def read(self):
        if self.cap is None:
            return False, None

        ok, frame = self.cap.read()

        # 영상 끝남 → loop 모드면 처음으로
        if not ok:
            if self.loop:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = self.cap.read()
            else:
                return False, None

        return True, frame

    def close(self):
        if self.cap:
            self.cap.release()
