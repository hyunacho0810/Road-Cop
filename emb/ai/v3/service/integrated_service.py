#!/usr/bin/env python3
"""
Road-Cop v3 통합 서비스
- 여러 영상 소스(CSI, HLS) 동시 처리
"""

from __future__ import annotations
import threading
import queue
import time
import cv2
from typing import Optional, Dict, List
from dataclasses import dataclass
from pathlib import Path

# 캡처 모듈
from emb.src.camera.base_capture import BaseCapture
from emb.src.camera.hls_capture import HlsCapture

try:
    from emb.src.camera.csi_capture_gst import CsiConfig, CsiCaptureGst as CsiCapture
    CSI_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ CSI 카메라 지원 불가: {e}")
    CSI_AVAILABLE = False
    CsiConfig = None
    CsiCapture = None

# MQTT, Backend, S3
from emb.mqtt.mqtt_client import MQTTClient
from emb.src.api.backend_client import BackendClient
from emb.src.storage.s3_uploader import S3Uploader

# v3 파이프라인
from emb.ai.v3.pipeline.main_pipeline import RoadCopPipeline



# --------------------------------------------------------------------
# 카메라 설정
# --------------------------------------------------------------------
@dataclass
class CameraConfig:
    camera_id: str
    camera_type: str       # csi / hls
    source: str
    site_id: str
    enabled: bool = True



# --------------------------------------------------------------------
# CameraProcessor
# --------------------------------------------------------------------
class CameraProcessor:
    """각 카메라 단위로 캡처 + 추론 + 위반처리 진행"""

    def __init__(
        self,
        config: CameraConfig,
        pipeline: RoadCopPipeline,
        mqtt_client: Optional[MQTTClient] = None,
        backend_client: Optional[BackendClient] = None,
        s3_uploader: Optional[S3Uploader] = None,
        enable_s3_upload: bool = True,
        max_queue_size: int = 20,
        frame_skip_n: int = 4,
        target_enqueue_fps: Optional[float] = None,
        target_width: int = 960,
        target_height: int = 540,
    ):
        self.config = config
        self.pipeline = pipeline
        self.mqtt_client = mqtt_client
        self.backend_client = backend_client
        self.s3_uploader = s3_uploader
        self.enable_s3_upload = enable_s3_upload

        self.frame_skip_n = frame_skip_n
        self.target_enqueue_fps = target_enqueue_fps
        self.target_width = target_width
        self.target_height = target_height

        self._frame_idx = 0
        self._last_enqueue_ts = 0.0
        self.stop_flag = threading.Event()

        self.frame_queue = queue.Queue(maxsize=max_queue_size)
        self.capture: Optional[BaseCapture] = None

        self.stats = {
            "total_frames": 0,
            "processed_frames": 0,
            "violations": 0,
            "dropped_decimation": 0,
            "dropped_queue_overflow": 0,
            "dropped_fps_limit": 0,
            "uploads_success": 0,
            "uploads_failed": 0,
            "start_time": None,
            "inference_time_ms": [],
            "max_inference_ms": 0.0,
            "avg_inference_ms": 0.0,
        }

    # ------------------------------------------------------------
    def initialize(self):
        print(f"\n[{self.config.camera_id}] 카메라 초기화 중...")

        if self.config.camera_type == "csi":
            if not CSI_AVAILABLE:
                raise RuntimeError("CSI 카메라 사용 불가")

            sensor_id = int(self.config.source)
            csi_config = CsiConfig(
                sensor_id=sensor_id,
                width=1280,
                height=720,
                fps=30,
                flip_method=0,
            )
            self.capture = CsiCapture(csi_config)

        else:
            self.capture = HlsCapture(
                url=self.config.source,
                buffer_size=1,
                reconnect_attempts=3,
                low_latency=True,
            )

        self.capture.open()
        print(f"[{self.config.camera_id}] ✓ 연결 성공")

    # ------------------------------------------------------------
    def capture_loop(self):
        print(f"[{self.config.camera_id}] Capture 스레드 시작")

        while not self.stop_flag.is_set():
            ok, frame = self.capture.read()
            if not ok:
                time.sleep(0.02)
                continue

            self.stats["total_frames"] += 1
            self._frame_idx += 1

            # FPS 제한
            if self.target_enqueue_fps:
                now = time.time()
                if now - self._last_enqueue_ts < (1.0 / self.target_enqueue_fps):
                    self.stats["dropped_fps_limit"] += 1
                    continue
                self._last_enqueue_ts = now

            # 리사이즈
            if frame.shape[0] != self.target_height:
                frame = cv2.resize(frame, (self.target_width, self.target_height))

            # 큐 최신화
            try:
                self.frame_queue.put(frame, block=False)
            except queue.Full:
                try:
                    while True:
                        self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
                finally:
                    self.frame_queue.put_nowait(frame)
                    self.stats["dropped_queue_overflow"] += 1

        print(f"[{self.config.camera_id}] Capture 스레드 종료")

    # ------------------------------------------------------------
    def inference_loop(self):
        print(f"[{self.config.camera_id}] Inference 스레드 시작")

        while not self.stop_flag.is_set():
            try:
                frame = self.frame_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            t0 = time.time()
            result = self.pipeline.process_frame(frame)
            proc_ms = (time.time() - t0) * 1000

            # 추론 통계
            self.stats["processed_frames"] += 1
            self.stats["inference_time_ms"].append(proc_ms)
            if len(self.stats["inference_time_ms"]) > 100:
                self.stats["inference_time_ms"].pop(0)

            self.stats["max_inference_ms"] = max(
                self.stats["max_inference_ms"], proc_ms
            )
            self.stats["avg_inference_ms"] = sum(self.stats["inference_time_ms"]) / len(
                self.stats["inference_time_ms"]
            )

            # 위반 처리
            violations = result.get("violations", []) if result else []
            for v in violations:
                self.stats["violations"] += 1
                print(
                    f"\n[{self.config.camera_id}] 🚨 위반 감지 - Type {v['violation_type']} | Track {v['track_id']} | conf={v['confidence']:.2f}"
                )
                self._handle_violation(v, frame)

        print(f"[{self.config.camera_id}] Inference 스레드 종료")

    # ------------------------------------------------------------
    def _handle_violation(self, v: Dict, frame):
        try:
            if self.mqtt_client:
                self.mqtt_client.publish_violation_detected(
                    site_id=self.config.site_id,
                    camera_id=self.config.camera_id,
                    violation_type=str(v["violation_type"]),
                    track_id=v["track_id"],
                    confidence=v["confidence"],
                )

            if self.enable_s3_upload:
                self._upload_to_s3(v)

        except Exception as e:
            print(f"[{self.config.camera_id}] ERROR handle violation: {e}")

    # ------------------------------------------------------------
    def _upload_to_s3(self, v: Dict):
        try:
            first_idx = v.get("first_frame_idx", v.get("frame_idx", 0))
            license_plate = v.get("metadata", {}).get("license_plate")

            response = self.backend_client.create_violation(
                cctv_id=self.config.camera_id,
                violation_type_code=str(v["violation_type"]),
                detected_at=first_idx,
                license_plate=license_plate,
            )

            if not response or "uploads" not in response:
                self.stats["uploads_failed"] += 1
                return

            uploads = response["uploads"]
            base = Path("outputs/violations")
            upload_results = {}

            for ft, info in uploads.items():
                file_path = self._get_output_path(base, v, ft)
                if file_path and file_path.exists():
                    ok = self.s3_uploader.upload_file(
                        file_path=str(file_path),
                        presigned_url=info["url"],
                        file_type=ft,
                    )
                    upload_results[ft] = ok
                    if ok:
                        self.stats["uploads_success"] += 1
                    else:
                        self.stats["uploads_failed"] += 1

            if self.mqtt_client:
                self.mqtt_client.publish_violation_uploaded(
                    site_id=self.config.site_id,
                    camera_id=self.config.camera_id,
                    event_id=response.get("eventId"),
                    upload_results=upload_results,
                )

        except Exception as e:
            self.stats["uploads_failed"] += 1
            print(f"[{self.config.camera_id}] ERROR uploading: {e}")

    # ------------------------------------------------------------
    def _get_output_path(self, base: Path, v: Dict, t: str):
        vid = f"{v['track_id']}_{v.get('first_frame_idx', v.get('frame_idx', 0))}"

        if t == "video":
            return base / "videos" / f"{vid}.mp4"
        if t == "sceneImage":
            return base / "images" / f"{vid}_scene.jpg"
        if t == "licensePlateImage":
            return base / "crops" / f"{vid}_plate.jpg"
        if t == "carImage":
            return base / "crops" / f"{vid}_car.jpg"
        return None

    # ------------------------------------------------------------
    def run(self):
        self.stats["start_time"] = time.time()

        cap_t = threading.Thread(target=self.capture_loop, daemon=True)
        inf_t = threading.Thread(target=self.inference_loop, daemon=True)

        cap_t.start()
        inf_t.start()

        return cap_t, inf_t

    def stop(self):
        self.stop_flag.set()
        if self.capture:
            try:
                self.capture.close()
            except:
                pass



# --------------------------------------------------------------------
# 통합 서비스
# --------------------------------------------------------------------
class RoadCopIntegratedService:
    def __init__(
        self,
        camera_configs: List[CameraConfig],
        config_path: str = "config/model_config.yaml",
        enable_mqtt: bool = True,
        enable_s3_upload: bool = True,
    ):
        self.camera_configs = camera_configs
        self.config_path = config_path

        self.enable_mqtt = enable_mqtt
        self.enable_s3_upload = enable_s3_upload

        self.mqtt_client = None
        self.backend_client = None
        self.s3_uploader = None

        self.pipelines = {}
        self.processors = {}
        self.threads = []
        self.stop_flag = threading.Event()

    # ------------------------------------------------------------
    def initialize(self):
        print("=" * 70)
        print("🚗 Road-Cop v3 초기화")
        print("=" * 70)

        # MQTT
        if self.enable_mqtt:
            try:
                self.mqtt_client = MQTTClient()
                self.mqtt_client.connect()
                print("✓ MQTT 연결 성공")
            except:
                print("⚠️ MQTT 연결 실패")
                self.mqtt_client = None

        # S3
        if self.enable_s3_upload:
            try:
                self.backend_client = BackendClient()
                self.s3_uploader = S3Uploader()
                print("✓ S3 업로드 초기화 완료")
            except:
                print("⚠️ S3 초기화 실패")
                self.s3_uploader = None

        # 각 카메라 초기화
        for cfg in self.camera_configs:
            if not cfg.enabled:
                continue

            print(f"\n[{cfg.camera_id}] 카메라 초기화...")

            try:
                pipeline = RoadCopPipeline(config_path=self.config_path)
                proc = CameraProcessor(
                    config=cfg,
                    pipeline=pipeline,
                    mqtt_client=self.mqtt_client,
                    backend_client=self.backend_client,
                    s3_uploader=self.s3_uploader,
                    enable_s3_upload=self.enable_s3_upload,
                    frame_skip_n=14,
                    max_queue_size=5,
                    target_width=640,
                    target_height=360,
                )
                proc.initialize()

                self.pipelines[cfg.camera_id] = pipeline
                self.processors[cfg.camera_id] = proc

                print(f"[{cfg.camera_id}] ✓ 초기화 완료")

            except Exception as e:
                print(f"[{cfg.camera_id}] ❌ 초기화 실패 -> {e}")

        if not self.processors:
            raise RuntimeError("초기화된 카메라 없음")

    # ------------------------------------------------------------
    def run(self):
        print("\n▶️ 서비스 시작")

        # 카메라 스레드
        for cam_id, proc in self.processors.items():
            cap_t, inf_t = proc.run()
            self.threads.extend([cap_t, inf_t])

        # 통계 스레드 시작
        stats_thread = threading.Thread(target=self._stats_loop, daemon=True)
        stats_thread.start()
        self.threads.append(stats_thread)

        try:
            while not self.stop_flag.is_set():
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⚠️ Ctrl+C 종료")
        finally:
            self.shutdown()

    # ------------------------------------------------------------
    def _stats_loop(self):
        """10초마다 통계 출력"""
        while not self.stop_flag.is_set():
            time.sleep(10)

            print("\n" + "=" * 70)
            print("📊 실시간 통계")
            print("=" * 70)

            for cam_id, proc in self.processors.items():
                st = proc.stats
                elapsed = max(1e-6, time.time() - st["start_time"])

                fps = st["processed_frames"] / elapsed
                effective_fps = st["total_frames"] / elapsed
                drop_total = (
                    st["dropped_decimation"]
                    + st["dropped_queue_overflow"]
                    + st["dropped_fps_limit"]
                )

                print(f"\n[{cam_id}]")
                print(f"  총 입력 프레임: {st['total_frames']}")
                print(f"  처리 프레임: {st['processed_frames']}")
                print(f"  처리 FPS: {fps:.2f}")
                print(f"  입력 FPS: {effective_fps:.2f}")

                print("  드롭")
                print(f"    - 큐 오버플로우: {st['dropped_queue_overflow']}")
                print(f"    - FPS 제한: {st['dropped_fps_limit']}")
                print(f"    - 총 드롭: {drop_total}")

                print("  추론 성능")
                print(f"    - 평균 추론시간: {st['avg_inference_ms']:.1f}ms")
                print(f"    - 최대 추론시간: {st['max_inference_ms']:.1f}ms")

                print("  업로드")
                print(f"    - 성공: {st['uploads_success']}")
                print(f"    - 실패: {st['uploads_failed']}")

                print(f"  위반 감지: {st['violations']}건")

            print("=" * 70 + "\n")

    # ------------------------------------------------------------
    def shutdown(self):
        print("\n🛑 서비스 종료 중...")

        self.stop_flag.set()

        for proc in self.processors.values():
            proc.stop()

        if self.mqtt_client:
            try:
                self.mqtt_client.disconnect()
            except:
                pass

        print("✅ 서비스 종료 완료")



# --------------------------------------------------------------------
# 실행 금지
# --------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 70)
    print("⚠️ 직접 실행 X")
    print("python -m emb.ai.v3.run_integrated_service 로 실행하세요")
    print("=" * 70)
