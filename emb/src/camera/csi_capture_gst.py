# src/camera/csi_capture_gst.py
"""
GStreamer Python 바인딩을 직접 사용하는 CSI 카메라 캡처
OpenCV의 GStreamer 지원이 없을 때 사용
"""
from __future__ import annotations
import numpy as np
from dataclasses import dataclass
from typing import Optional, Tuple
from emb.src.camera.base_capture import BaseCapture
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib
import threading
import queue
import time

@dataclass
class CsiConfig:
    sensor_id: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30
    flip_method: int = 0
    exposure_auto: bool = True
    exposure_time_us: Optional[int] = None
    wbmode: Optional[int] = None
    capture_timeout_ms: int = 2000

class CsiCaptureGst(BaseCapture):
    """GStreamer Python 바인딩을 사용한 CSI 카메라 캡처"""

    def __init__(self, cfg: CsiConfig):
        self.cfg = cfg
        self.pipeline = None
        self.appsink = None
        self.loop = None
        self.thread = None
        self.frame_queue = queue.Queue(maxsize=2)
        self.running = False

        # GStreamer 초기화
        Gst.init(None)

    def _build_pipeline(self) -> str:
        """GStreamer 파이프라인 문자열 생성"""
        w, h, fps = self.cfg.width, self.cfg.height, self.cfg.fps
        flip = self.cfg.flip_method

        # 옵션 파라미터
        extra = [f"sensor-id={self.cfg.sensor_id}"]
        if not self.cfg.exposure_auto:
            extra.append("aeLock=true")
            if self.cfg.exposure_time_us:
                extra.append(f'exposuretimerange="{self.cfg.exposure_time_us} {self.cfg.exposure_time_us}"')
        if self.cfg.wbmode is not None:
            extra.append(f"wbmode={self.cfg.wbmode}")

        src_opts = " ".join(extra)

        pipeline_str = (
            f"nvarguscamerasrc {src_opts} ! "
            f"video/x-raw(memory:NVMM),width={w},height={h},framerate={fps}/1,format=NV12 ! "
            f"nvvidconv flip-method={flip} ! "
            f"video/x-raw,format=BGRx ! "
            f"videoconvert ! "
            f"video/x-raw,format=BGR ! "
            f"appsink name=sink emit-signals=true sync=false drop=true max-buffers=2"
        )
        return pipeline_str

    def _on_new_sample(self, sink):
        """새로운 프레임 콜백"""
        sample = sink.emit('pull-sample')
        if sample:
            buffer = sample.get_buffer()
            caps = sample.get_caps()

            # 프레임 정보 추출
            height = caps.get_structure(0).get_value('height')
            width = caps.get_structure(0).get_value('width')

            # 버퍼를 numpy array로 변환
            success, map_info = buffer.map(Gst.MapFlags.READ)
            if success:
                frame = np.ndarray(
                    shape=(height, width, 3),
                    dtype=np.uint8,
                    buffer=map_info.data
                )

                # 큐가 가득 차면 오래된 프레임 버리기
                if self.frame_queue.full():
                    try:
                        self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass

                try:
                    self.frame_queue.put_nowait(frame.copy())
                except queue.Full:
                    pass

                buffer.unmap(map_info)

        return Gst.FlowReturn.OK

    def _bus_call(self, bus, message, loop):
        """GStreamer 버스 메시지 처리"""
        t = message.type
        if t == Gst.MessageType.EOS:
            print("[CSI-GST] End of stream")
            loop.quit()
        elif t == Gst.MessageType.ERROR:
            err, debug = message.parse_error()
            print(f"[CSI-GST] Error: {err}, {debug}")
            loop.quit()
        elif t == Gst.MessageType.WARNING:
            err, debug = message.parse_warning()
            print(f"[CSI-GST] Warning: {err}, {debug}")
        return True

    def _run_loop(self):
        """GStreamer 메인 루프 실행 (별도 스레드)"""
        self.loop = GLib.MainLoop()
        try:
            self.loop.run()
        except Exception as e:
            print(f"[CSI-GST] Loop error: {e}")

    def open(self) -> None:
        """카메라 열기"""
        if self.running:
            return

        # 파이프라인 생성
        pipeline_str = self._build_pipeline()
        print(f"[CSI-GST] Pipeline: {pipeline_str}")

        self.pipeline = Gst.parse_launch(pipeline_str)
        if not self.pipeline:
            raise RuntimeError("Failed to create GStreamer pipeline")

        # appsink 가져오기
        self.appsink = self.pipeline.get_by_name('sink')
        if not self.appsink:
            raise RuntimeError("Failed to get appsink from pipeline")

        # 콜백 연결
        self.appsink.connect('new-sample', self._on_new_sample)

        # 버스 메시지 처리
        bus = self.pipeline.get_bus()
        bus.add_signal_watch()
        bus.connect('message', self._bus_call, None)

        # 파이프라인 시작
        ret = self.pipeline.set_state(Gst.State.PLAYING)
        if ret == Gst.StateChangeReturn.FAILURE:
            raise RuntimeError("Failed to start GStreamer pipeline. "
                             "Check nvargus-daemon and camera connection.")

        # 메인 루프 스레드 시작
        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

        # 첫 프레임이 올 때까지 대기
        timeout = self.cfg.capture_timeout_ms / 1000.0
        start_time = time.time()
        while time.time() - start_time < timeout:
            if not self.frame_queue.empty():
                print("[CSI-GST] ✓ Camera ready")
                return
            time.sleep(0.1)

        # 타임아웃
        self.close()
        raise RuntimeError("Timeout waiting for first frame from CSI camera")

    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        """프레임 읽기"""
        if not self.running:
            return False, None

        try:
            frame = self.frame_queue.get(timeout=1.0)
            return True, frame
        except queue.Empty:
            return False, None

    def close(self) -> None:
        """카메라 닫기"""
        if not self.running:
            return

        self.running = False

        if self.pipeline:
            self.pipeline.set_state(Gst.State.NULL)

        if self.loop:
            self.loop.quit()

        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)

        print("[CSI-GST] Camera closed")
