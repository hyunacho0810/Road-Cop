# src/camera/hls_capture.py
"""
HLS (HTTP Live Streaming) 캡처 클래스
m3u8 스트림을 받아서 실시간으로 프레임 제공
"""
from __future__ import annotations
import cv2
from typing import Optional, Tuple
from emb.src.camera.base_capture import BaseCapture


class HlsCapture(BaseCapture):
    """
    HLS 스트림 캡처 클래스

    OpenCV VideoCapture를 사용하여 m3u8 스트림을 읽음
    (OpenCV가 FFmpeg로 빌드되어 있어야 함)
    """

    def __init__(
        self,
        url: str,
        buffer_size: int = 1,
        reconnect_attempts: int = 3,
        low_latency: bool = True  # 저지연 모드
    ):
        """
        Args:
            url: HLS 스트림 URL (m3u8)
            buffer_size: 내부 버퍼 크기 (작을수록 지연 감소)
            reconnect_attempts: 재연결 시도 횟수
            low_latency: 저지연 모드 활성화 (FFmpeg 옵션 설정)
        """
        self.url = url
        self.buffer_size = buffer_size
        self.reconnect_attempts = reconnect_attempts
        self.low_latency = low_latency
        self.cap: Optional[cv2.VideoCapture] = None
        self._frame_count = 0

    def open(self) -> None:
        """
        HLS 스트림 열기

        Raises:
            RuntimeError: 스트림 열기 실패 시
        """
        if self.cap is not None:
            return

        print(f"[HlsCapture] 스트림 연결 중: {self.url}")

        # OpenCV VideoCapture로 직접 URL 열기
        self.cap = cv2.VideoCapture(self.url)

        if not self.cap.isOpened():
            self.cap = None
            raise RuntimeError(
                f"Failed to open HLS stream: {self.url}\n"
                f"Make sure OpenCV is built with FFmpeg support."
            )

        # 저지연 옵션 설정
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, self.buffer_size)

        if self.low_latency:
            # FFmpeg 기반 저지연 설정 (OpenCV backend가 지원하는 경우)
            # 프레임 드롭 허용 (최신 프레임 우선)
            try:
                # OpenCV 4.5.4+ 에서 지원하는 옵션들
                self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
                self.cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 2000)
            except Exception as e:
                print(f"[HlsCapture] WARN: 타임아웃 설정 실패: {e}")

            print(f"[HlsCapture] 저지연 모드 활성화")

        # 스트림 정보 출력
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = self.cap.get(cv2.CAP_PROP_FPS)

        print(f"[HlsCapture] ✅ 스트림 연결 성공")
        print(f"[HlsCapture]    해상도: {width}x{height}")
        print(f"[HlsCapture]    FPS: {fps:.2f}")

    def read(self) -> Tuple[bool, Optional[any]]:
        """
        프레임 읽기

        Returns:
            Tuple[bool, Optional[np.ndarray]]: (성공 여부, 프레임)

        Raises:
            RuntimeError: 캡처가 열리지 않은 경우
        """
        if self.cap is None:
            raise RuntimeError("Capture not opened. Call open() first.")

        ok, frame = self.cap.read()

        if ok:
            self._frame_count += 1

        return ok, frame if ok else None

    def close(self) -> None:
        """스트림 닫기"""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
            print(f"[HlsCapture] 스트림 종료 (총 {self._frame_count} 프레임 읽음)")

    def is_opened(self) -> bool:
        """스트림이 열려있는지 확인"""
        return self.cap is not None and self.cap.isOpened()

    def get_frame_count(self) -> int:
        """읽은 프레임 수 반환"""
        return self._frame_count

    def get_stream_info(self) -> dict:
        """
        스트림 정보 반환

        Returns:
            dict: width, height, fps 등
        """
        if self.cap is None or not self.cap.isOpened():
            return {}

        return {
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': self.cap.get(cv2.CAP_PROP_FPS),
            'frame_count': self._frame_count,
            'url': self.url
        }
