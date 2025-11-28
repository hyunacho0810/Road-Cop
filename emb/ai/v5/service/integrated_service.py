#!/usr/bin/env python3
"""
Road-Cop v5 통합 서비스
- 여러 영상 소스(CSI, HLS, MP4) 동시 처리
"""

from __future__ import annotations
import os
import threading
import queue
import time
import cv2
from typing import Optional, Dict, List
from dataclasses import dataclass
from pathlib import Path

# 🔧 디버그 모드 설정 (환경 변수 ROADCOP_DEBUG=true로 활성화)
DEBUG_MODE = os.getenv("ROADCOP_DEBUG", "false").lower() == "true"

# 캡처 모듈
from emb.src.camera.base_capture import BaseCapture
from emb.src.camera.hls_capture import HlsCapture
from emb.src.camera.mp4_capture import Mp4Capture
from emb.src.camera.usb_capture import UsbCapture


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

# v5 파이프라인
from emb.ai.v5.pipeline.main_pipeline import RoadCopPipeline



# --------------------------------------------------------------------
# 카메라 설정
# --------------------------------------------------------------------
@dataclass
class CameraConfig:
    camera_id: str         # 문자열 카메라 식별자 (예: "hls_test", "camera_1")
    camera_type: str       # csi / hls / mp4 / usb
    source: str
    site_id: str
    cctv_id: int = None    # 백엔드 API용 정수형 CCTV ID (예: 12889)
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
        enable_display: bool = True,  # GUI 디스플레이 활성화 여부
    ):
        self.config = config
        self.pipeline = pipeline
        self.mqtt_client = mqtt_client
        self.backend_client = backend_client
        self.s3_uploader = s3_uploader
        self.enable_s3_upload = enable_s3_upload
        self.enable_display = enable_display

        self.frame_skip_n = frame_skip_n
        self.target_enqueue_fps = target_enqueue_fps
        self.target_width = target_width
        self.target_height = target_height

        # 🔑 실시간 스트리밍 모드: 미래 프레임 수집 비활성화
        # ⚠️  False로 변경하여 4초 영상 생성 활성화
        self.realtime_mode = False

        self._frame_idx = 0
        self._last_enqueue_ts = 0.0
        self.stop_flag = threading.Event()

        # 3-Thread 구조: Capture → Inference → Uploader
        self.frame_queue = queue.Queue(maxsize=3)  # 프레임 큐 (최신 유지)
        self.upload_queue = queue.Queue(maxsize=50)  # 업로드 큐 (여유있게)
        self.capture: Optional[BaseCapture] = None

        # 🔑 산출물 경로 공유 딕셔너리 (violation_id -> output_paths)
        self.completed_outputs = {}  # Thread-safe: Inference가 쓰고, Uploader가 읽음

        # 🔑 업로드 중복 방지 (violation_id 추적)
        self.uploaded_violation_ids = set()  # 이미 업로드 큐에 넣은 violation_id 추적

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

        elif self.config.camera_type == "hls":
            self.capture = HlsCapture(
                url=self.config.source,
                buffer_size=1,
                reconnect_attempts=3,
                low_latency=True,
            )
        
        elif self.config.camera_type == "mp4":
            self.capture = Mp4Capture(
                file_path=self.config.source,
                loop=False
            )

        elif self.config.camera_type == "usb":
            device_id = int(self.config.source)
            self.capture = UsbCapture(
                device_id=device_id,
                width=1920,
                height=1080,
                fps=30
            )

        else:
            raise ValueError(f"지원하지 않는 camera_type: {self.config.camera_type}")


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
        
        # 🔍 디버깅용 변수
        frame_count = 0

        while not self.stop_flag.is_set():
            try:
                frame = self.frame_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            # 🔍 프레임 카운트 증가
            frame_count += 1

            # 🔍 디버깅: DEBUG_MODE일 때만 10프레임마다 상세 로그
            debug_detail = DEBUG_MODE and ((frame_count % 10 == 1) or (frame_count <= 3))
            
            # 🔍 디버깅 로그 - 프레임 처리 시작
            if debug_detail:
                print(f"\n{'='*70}")
                print(f"[{self.config.camera_id}] 🎬 프레임 #{frame_count} 처리 시작")
                print(f"{'='*70}")
                print(f"📐 프레임 크기: {frame.shape}")

            # ------------------------------
            #    ⭐ Pipeline 전체 처리 시간 측정
            # ------------------------------
            t0 = time.time()
            result = self.pipeline.process_frame(frame)
            proc_ms = (time.time() - t0) * 1000

            # 🔍 디버깅 로그 - Pipeline 처리 결과
            if debug_detail:
                print(f"⏱️  Pipeline 처리 시간: {proc_ms:.1f}ms")
                
                # YOLO 검출 결과
                vehicles = result.get('vehicles', []) if result else []
                crosswalks = result.get('crosswalks', []) if result else []
                stoplines = result.get('stoplines', []) if result else []
                
                print(f"\n📦 YOLO 검출 결과:")
                print(f"   🚗 차량: {len(vehicles)}대")
                print(f"   🚶 횡단보도: {len(crosswalks)}개")
                print(f"   🛑 정지선: {len(stoplines)}개")
                
                if vehicles:
                    print(f"\n   차량 상세:")
                    for i, v in enumerate(vehicles[:3]):
                        bbox = v['bbox']
                        conf = v['conf']
                        vclass = v['class']
                        print(f"     [{i+1}] {vclass} | Conf: {conf:.3f} | BBox: [{bbox[0]:.0f}, {bbox[1]:.0f}, {bbox[2]:.0f}, {bbox[3]:.0f}]")
                    if len(vehicles) > 3:
                        print(f"     ... 외 {len(vehicles) - 3}대")
                else:
                    print(f"   ⚠️  검출된 차량 없음!")
                
                # Tracker 추적 결과
                tracks = result.get('tracks', []) if result else []
                print(f"\n🎯 Tracker 추적 결과:")
                print(f"   추적 중인 차량: {len(tracks)}대")
                
                if tracks:
                    print(f"\n   추적 차량 상세:")
                    for i, t in enumerate(tracks[:3]):
                        if isinstance(t, dict):
                            track_id = t.get('track_id')
                            bbox = t.get('bbox')
                        else:
                            track_id = getattr(t, 'track_id', None)
                            bbox = getattr(t, 'bbox', None)
                        
                        if bbox:
                            print(f"     [Track ID: {track_id}] BBox: [{bbox[0]:.0f}, {bbox[1]:.0f}, {bbox[2]:.0f}, {bbox[3]:.0f}]")
                    if len(tracks) > 3:
                        print(f"     ... 외 {len(tracks) - 3}대")
                else:
                    print(f"   ⚠️  추적 중인 차량 없음!")
                    if hasattr(self.pipeline, "tracker"):
                        print(f"   💡 힌트: min_hits={self.pipeline.tracker.min_hits} 프레임 이상 검출되어야 추적 시작")
                    if vehicles:
                        print(f"   💡 YOLO는 {len(vehicles)}대 검출했지만 아직 min_hits 조건 미달")
                
                # 차선 검출 결과
                lanes = result.get('lanes', []) if result else []
                scene_type = result.get('scene_type', 'unknown') if result else 'unknown'
                
                print(f"\n🛣️  차선 검출 결과:")
                print(f"   씬 타입: {scene_type}")
                print(f"   검출된 차선: {len(lanes)}개")
                
                if lanes:
                    print(f"\n   차선 상세:")
                    for i, lane in enumerate(lanes[:3]):
                        lane_id = lane.get('lane_id', i)
                        lane_type = lane.get('lane_type', 'unknown')
                        points_count = len(lane.get('points', []))
                        print(f"     [Lane {lane_id}] Type: {lane_type} | Points: {points_count}개")
                    if len(lanes) > 3:
                        print(f"     ... 외 {len(lanes) - 3}개")

            # ------------------------------
            #    ⭐⭐  시각화 + 디버그 저장 비용 측정  ⭐⭐
            # ------------------------------
            vis = result.get("visualization") if result else None
            
            if debug_detail:
                print(f"\n🎨 시각화 결과:")
                if vis is not None:
                    print(f"   ✅ 시각화 프레임 생성됨")
                    print(f"   📐 크기: {vis.shape}")
                    print(f"   🎨 타입: {vis.dtype}")
                    
                    # 픽셀 값 샘플링 (바운딩박스 색상 확인)
                    green_pixels = ((vis[:, :, 0] == 0) & 
                                    (vis[:, :, 1] == 255) & 
                                    (vis[:, :, 2] == 0)).sum()
                    
                    red_pixels = ((vis[:, :, 0] == 0) & 
                                (vis[:, :, 1] == 0) & 
                                (vis[:, :, 2] == 255)).sum()
                    
                    blue_pixels = ((vis[:, :, 0] == 255) & 
                                (vis[:, :, 1] == 0) & 
                                (vis[:, :, 2] == 0)).sum()
                    
                    print(f"   🟢 초록색 픽셀 (차량 bbox): {green_pixels}개")
                    print(f"   🔴 빨간색 픽셀 (위반 bbox): {red_pixels}개")
                    print(f"   🔵 파란색 픽셀 (횡단보도): {blue_pixels}개")
                    
                    tracks = result.get('tracks', []) if result else []
                    if green_pixels == 0 and len(tracks) > 0:
                        print(f"   ⚠️  경고: 추적 차량 {len(tracks)}대 있는데 초록색 바운딩박스가 안 그려짐!")
                        print(f"   🔍 원인 분석:")
                        print(f"      - tracks 데이터 구조 문제 가능성")
                        print(f"      - _visualize_realtime() 함수 버그 가능성")
                        
                        if tracks:
                            first_track = tracks[0]
                            print(f"      - First track type: {type(first_track)}")
                            if isinstance(first_track, dict):
                                print(f"      - First track keys: {first_track.keys()}")
                            else:
                                print(f"      - First track attrs: {[attr for attr in dir(first_track) if not attr.startswith('_')]}")
                    
                    # 디버그용 프레임 저장 (DEBUG_MODE일 때만, 처음 5프레임만)
                    if DEBUG_MODE and frame_count <= 5:
                        debug_path = f"/tmp/debug_{self.config.camera_id}_frame_{frame_count:04d}.jpg"
                        t_dbg = time.time()
                        cv2.imwrite(debug_path, vis)
                        dbg_ms = (time.time() - t_dbg) * 1000
                        print(f"   💾 디버그 프레임 저장: {debug_path} ({dbg_ms:.1f}ms)")
                        print(f"      (이 파일을 열어서 바운딩박스 확인 가능)")
                else:
                    print(f"   ❌ 시각화 프레임이 None!")
                    if hasattr(self.pipeline, "enable_visualization"):
                        print(f"   💡 enable_visualization 설정: {self.pipeline.enable_visualization}")

            # 실제 모니터 출력 + 비용 측정 (enable_display=True일 때만)
            if self.enable_display and vis is not None and os.getenv('DISPLAY'):
                t_visio = time.time()
                try:
                    cv2.imshow(self.config.camera_id, vis)
                    cv2.waitKey(1)
                    visio_ms = (time.time() - t_visio) * 1000
                    if debug_detail:
                        print(f"   👁️ imshow + waitKey 비용: {visio_ms:.1f}ms")
                except Exception as e:
                    # GUI 사용 불가 시 무시
                    if debug_detail:
                        print(f"   ⚠️ GUI 사용 불가 (SSH 환경): {e}")

            # 🔍 디버깅 로그 - 설정 정보 (첫 프레임만)
            if frame_count == 1:
                print(f"\n⚙️  현재 Pipeline 설정:")
                if hasattr(self.pipeline, "yolo"):
                    print(f"   YOLO conf_threshold: {getattr(self.pipeline.yolo, 'conf_threshold', 'N/A')}")
                elif hasattr(self.pipeline, "yolo_detector"):
                    print(f"   YOLO conf_threshold: {getattr(self.pipeline.yolo_detector, 'conf_threshold', 'N/A')}")
                if hasattr(self.pipeline, "tracker"):
                    print(f"   Tracker min_hits: {self.pipeline.tracker.min_hits}")
                    print(f"   Tracker max_age: {self.pipeline.tracker.max_age}")
                    print(f"   Tracker iou_threshold: {self.pipeline.tracker.iou_threshold}")
                if hasattr(self.pipeline, "min_violation_confidence"):
                    print(f"   Violation min_confidence: {self.pipeline.min_violation_confidence}")
                if hasattr(self.pipeline, "enable_visualization"):
                    print(f"   Enable visualization: {self.pipeline.enable_visualization}")
            
            if debug_detail:
                print(f"{'='*70}\n")
            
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

            # 🔑 완성된 산출물 처리 (Pipeline에서 2초 후 생성 완료)
            completed_outputs = result.get("completed_outputs", {})
            if completed_outputs:
                for violation_id, output_paths in completed_outputs.items():
                    print(f"\n[{self.config.camera_id}] 📦 5가지 산출물 완성 (Violation ID: {violation_id})")
                    print(f"  - 위반 이미지: {Path(output_paths.get('violation_image', '')).name if output_paths.get('violation_image') else 'N/A'}")
                    print(f"  - 4초 영상: {Path(output_paths.get('video_clip', '')).name if output_paths.get('video_clip') else 'N/A'}")
                    print(f"  - 차량 크롭: {Path(output_paths.get('vehicle_crop', '')).name if output_paths.get('vehicle_crop') else 'N/A'}")
                    print(f"  - 번호판 크롭: {Path(output_paths.get('plate_crop', '')).name if output_paths.get('plate_crop') else 'N/A'}")
                    print(f"  - JSON: {Path(output_paths.get('json', '')).name if output_paths.get('json') else 'N/A'}")

                    # 🔑 공유 딕셔너리에 저장 (Uploader 스레드가 사용)
                    self.completed_outputs[violation_id] = output_paths

            # 위반 처리 - 업로드 큐에 넣기 (비동기)
            violations = result.get("violations", []) if result else []
            for v in violations:
                self.stats["violations"] += 1

                violation_id = v.get('violation_id')
                print(
                    f"\n[{self.config.camera_id}] 🚨 위반 감지 - Type {v['violation_type']} | Track {v['track_id']} | Violation ID: {violation_id}"
                )
                print(f"  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)")

                # 🔑 중복 업로드 방지: violation_id 체크
                if violation_id is None:
                    print(f"[{self.config.camera_id}] ⚠️ violation_id가 None → 중복 방지 적용 안 함")
                else:
                    if violation_id in self.uploaded_violation_ids:
                        print(f"[{self.config.camera_id}] ⚠️  중복 업로드 방지: violation_id={violation_id} 이미 큐에 존재")
                        continue
                    self.uploaded_violation_ids.add(violation_id)

                # 업로드 큐에 넣기 (Thread 3에서 처리)
                self.upload_queue.put({
                    'violation': v,
                    'frame': frame.copy(),  # 프레임 복사
                    'result': result,
                    'violation_id': violation_id
                })

        print(f"[{self.config.camera_id}] Inference 스레드 종료")

    # ------------------------------------------------------------
    def _generate_realtime_outputs(self, violation: Dict, frame: np.ndarray, result: Dict) -> Dict:
        """
        실시간 모드: 즉시 산출물 생성 (미래 프레임 수집 없이)

        Args:
            violation: 위반 정보
            frame: 현재 프레임
            result: Pipeline 결과

        Returns:
            output_paths: 생성된 파일 경로
        """
        from datetime import datetime
        import cv2

        track_id = violation['track_id']
        violation_type = violation['violation_type']
        bbox = violation['bbox']

        # 파일명 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = f"violation_{track_id}_{violation_type}_{timestamp}"

        output_paths = {}
        base_dir = Path("outputs/violations")

        try:
            # 1. 위반 순간 이미지 (시각화 포함)
            vis_frame = result.get('visualization', frame)
            img_path = base_dir / "images" / f"{prefix}_violation.jpg"
            cv2.imwrite(str(img_path), vis_frame)
            output_paths['violation_image'] = str(img_path)

            # 2. 차량 확대 이미지
            x1, y1, x2, y2 = [int(v) for v in bbox]
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2)

            vehicle_crop = frame[y1:y2, x1:x2]
            if vehicle_crop.size > 0:
                crop_path = base_dir / "crops" / f"{prefix}_vehicle.jpg"
                cv2.imwrite(str(crop_path), vehicle_crop)
                output_paths['vehicle_crop'] = str(crop_path)

            # 3. 번호판 확대 (간단 버전: 차량 하단 1/3)
            if vehicle_crop.size > 0:
                h = vehicle_crop.shape[0]
                plate_crop = vehicle_crop[int(h * 0.6):, :]
                if plate_crop.size > 0:
                    plate_path = base_dir / "crops" / f"{prefix}_plate.jpg"
                    cv2.imwrite(str(plate_path), plate_crop)
                    output_paths['plate_crop'] = str(plate_path)

            # 4. JSON 메타데이터
            import json
            metadata = {
                'track_id': track_id,
                'violation_type': int(violation_type),
                'confidence': violation['confidence'],
                'frame_idx': violation['frame_idx'],
                'bbox': bbox,
                'timestamp': timestamp,
                'metadata': violation.get('metadata', {}),
                'mode': 'realtime'
            }
            json_path = base_dir / "json" / f"{prefix}_metadata.json"
            with open(json_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            output_paths['json'] = str(json_path)

            print(f"[{self.config.camera_id}] 📦 실시간 산출물 생성 완료 (Track {track_id})")
            print(f"  - 이미지: {img_path.name}")
            print(f"  - 차량 크롭: {crop_path.name if 'vehicle_crop' in output_paths else 'N/A'}")

        except Exception as e:
            print(f"[{self.config.camera_id}] ❌ 실시간 산출물 생성 실패: {e}")
            import traceback
            traceback.print_exc()

        return output_paths

    # ------------------------------------------------------------
    def uploader_loop(self):
        """Thread 3: 업로드 전담 스레드 (S3 + MQTT)"""
        print(f"[{self.config.camera_id}] Uploader 스레드 시작")

        while not self.stop_flag.is_set():
            try:
                upload_data = self.upload_queue.get(timeout=1.0)
            except queue.Empty:
                continue

            v = upload_data['violation']
            frame = upload_data['frame']
            violation_id = upload_data.get('violation_id')

            # ⏳ 산출물 생성 대기 (2초간)
            max_wait_seconds = 5.0
            check_interval = 0.5
            elapsed = 0.0

            print(f"⏳ 위반 ID {violation_id} 산출물 생성 대기 중...")

            while elapsed < max_wait_seconds:
                if violation_id is not None and violation_id in self.completed_outputs:
                    v['output_paths'] = self.completed_outputs[violation_id]
                    print(f"✅ 5가지 산출물 확인 완료 ({elapsed:.1f}초)")
                    del self.completed_outputs[violation_id]
                    break
                time.sleep(check_interval)
                elapsed += check_interval
            else:
                print(f"⚠️ 산출물 미완성 - Fallback 사용")

            # S3 업로드 + MQTT 발행
            try:
                self._handle_violation_upload(v, frame, violation_id)
            except Exception as e:
                print(f"[{self.config.camera_id}] ❌ 업로드 실패: {e}")
                self.stats["uploads_failed"] += 1
                # 🔑 실패 시에도 중복 방지 set에서 제거
                if violation_id is not None and violation_id in self.uploaded_violation_ids:
                    self.uploaded_violation_ids.discard(violation_id)
            finally:
                self.upload_queue.task_done()

        print(f"[{self.config.camera_id}] Uploader 스레드 종료")

    # ------------------------------------------------------------
    def _handle_violation_upload(self, v: Dict, frame, violation_id: int = None):
        """업로드 처리 (기존 _handle_violation 로직)"""
        try:
            # MQTT 위반 감지 알림
            if self.mqtt_client:
                print(f"[{self.config.camera_id}] 📤 MQTT 위반 감지 메시지 발행 중...")
                self.mqtt_client.publish_detected({
                    "site_id": self.config.site_id,
                    "camera_id": self.config.camera_id,
                    "violation_type": str(v["violation_type"]),
                    "track_id": v["track_id"],
                    "confidence": v["confidence"],
                })
            else:
                print(f"[{self.config.camera_id}] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가")

            # S3 업로드
            if self.enable_s3_upload:
                self._upload_to_s3(v, violation_id)

        except Exception as e:
            print(f"[{self.config.camera_id}] ERROR handle violation upload: {e}")
            raise

    # ------------------------------------------------------------
    def _map_violation_type_to_code(self, violation_type: int) -> str:
        """
        위반 타입 번호를 백엔드 API 코드로 변환

        백엔드 매핑:
        1: "실선구간 차선변경"   -> SOLID_LINE_CHANGE
        2: "동시 차로변경"       -> SIMULTANEOUS_LANE_CHANGE
        3: "차선 물기"          -> LANE_CROSSING
        4: "2개 차로 연속 변경"  -> DOUBLE_LANE_CHANGE
        5: "중앙선 침범"        -> CENTER_LINE
        6: "정지선 침범"        -> STOP_LINE
        7: "꼬리물기"           -> TAILGATING
        """
        mapping = {
            1: "SOLID_LINE_CHANGE",
            2: "SIMULTANEOUS_LANE_CHANGE",
            3: "LANE_CROSSING",
            4: "DOUBLE_LANE_CHANGE",
            5: "CENTER_LINE",
            6: "STOP_LINE",
            7: "TAILGATING",
        }
        return mapping.get(int(violation_type), "SOLID_LINE_CHANGE")  # 기본값

    # ------------------------------------------------------------
    def _upload_to_s3(self, v: Dict, violation_id: int = None):
        """S3 업로드 처리

        Args:
            v: 위반 정보 딕셔너리
            violation_id: 위반 고유 ID (중복 방지용)
        """
        try:
            from datetime import datetime, timezone

            # 🔑 Pipeline이 생성한 산출물 경로 확인
            output_paths = v.get("output_paths")

            if not output_paths:
                print(f"[{self.config.camera_id}] ⚠️  산출물이 아직 생성되지 않음 (Track {v['track_id']})")
                # Fallback: glob으로 최신 파일 검색
                output_paths = self._find_latest_outputs(v)

            if not output_paths:
                print(f"[{self.config.camera_id}] ❌ 산출물을 찾을 수 없음 (Track {v['track_id']})")
                self.stats["uploads_failed"] += 1
                return

            # 🔑 OCR로 인식한 번호판 번호 (output_paths에서 추출)
            # None이면 backend_client에서 환경변수 TEST_PLATE_NUMBER를 fallback으로 사용
            license_plate = output_paths.get("plate_number")

            # 🔑 Pipeline의 output_paths를 백엔드 요구사항에 매핑
            file_paths = {
                "video": output_paths.get("video_clip"),
                "sceneImage": output_paths.get("violation_image"),
                "licensePlateImage": output_paths.get("plate_crop"),  # 백엔드 API 요청용
                "plateImage": output_paths.get("plate_crop"),          # 백엔드 응답(uploads)용
                "carImage": output_paths.get("vehicle_crop"),
            }

            # 🔑 위반 타입 코드 변환
            violation_type_code = self._map_violation_type_to_code(v["violation_type"])

            # 🔑 탐지 시각 (ISO 8601 형식 - 백엔드 요구사항: "2025-11-14T10:30:00Z")
            detected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

            # 🔍 디버그 로그: 백엔드 요청 정보
            print(f"\n[{self.config.camera_id}] 🌐 백엔드 API 요청 시작")
            print(f"  - 엔드포인트: {self.backend_client.api_url}/violations")
            print(f"  - CCTV ID: {self.config.cctv_id} (Camera: {self.config.camera_id})")
            print(f"  - 위반 타입: {violation_type_code} (Type {v['violation_type']})")
            print(f"  - 번호판 (OCR): {license_plate or 'N/A'}")
            print(f"  - 탐지 시각: {detected_at}")
            print(f"  - 파일 경로:")
            for ft, fp in file_paths.items():
                if fp:
                    exists = "✅" if Path(fp).exists() else "❌"
                    size = Path(fp).stat().st_size if Path(fp).exists() else 0
                    print(f"    {exists} {ft}: {Path(fp).name} ({size:,} bytes)")

            # 백엔드 API 호출: 위반 이벤트 생성 + Presigned URL 받기
            response = self.backend_client.create_violation(
                cctv_id=self.config.cctv_id,
                violation_type_code=violation_type_code,
                license_plate=license_plate,
                detected_at=detected_at,
                file_paths=file_paths,
                metadata={
                    "track_id": v["track_id"],
                    "confidence": v["confidence"],
                    "frame_idx": v.get("frame_idx", 0),
                }
            )

            if not response or "uploads" not in response:
                print(f"[{self.config.camera_id}] ❌ 백엔드 응답 오류")
                self.stats["uploads_failed"] += 1
                return

            event_id = response.get("eventId")
            uploads = response["uploads"]
            if event_id:
                self.uploaded_violation_ids.add(event_id)
            upload_results = {}

            print(f"[{self.config.camera_id}] 📤 S3 업로드 시작 (Event ID: {event_id})")

            # 🔑 각 파일 타입별 업로드
            for file_type, upload_info in uploads.items():
                file_path = file_paths.get(file_type)

                if not file_path or not Path(file_path).exists():
                    print(f"[{self.config.camera_id}] ⚠️  {file_type} 파일 없음: {file_path}")
                    upload_results[file_type] = False
                    continue

                # 🔑 Presigned URL 추출 (응답 키: "uploadUrl")
                presigned_url = upload_info.get("uploadUrl")
                if not presigned_url:
                    print(f"[{self.config.camera_id}] ⚠️  {file_type} Presigned URL 없음")
                    upload_results[file_type] = False
                    continue

                # S3 업로드
                result = self.s3_uploader.upload_file(
                    file_path=str(file_path),
                    presigned_url=presigned_url,
                )
                ok = result.get('success', False)
                upload_results[file_type] = ok

                if ok:
                    self.stats["uploads_success"] += 1
                    print(f"[{self.config.camera_id}] ✅ {file_type} 업로드 성공: {Path(file_path).name}")
                else:
                    self.stats["uploads_failed"] += 1
                    error_msg = result.get('error', 'Unknown error')
                    print(f"[{self.config.camera_id}] ❌ {file_type} 업로드 실패: {Path(file_path).name} - {error_msg}")

            # 백엔드 API: 업로드 완료 상태 변경 (MQTT 대체)
            if self.backend_client and event_id:
                try:
                    print(f"[{self.config.camera_id}] 📤 백엔드 API: 업로드 완료 상태 변경 중...")
                    self.backend_client.complete_violation_upload(violation_id=event_id)
                except Exception as e:
                    print(f"[{self.config.camera_id}] ⚠️  업로드 완료 상태 변경 실패: {e}")
            else:
                print(f"[{self.config.camera_id}] ⚠️ 백엔드 클라이언트 없음 또는 event_id 없음 - 상태 변경 불가")

            print(f"[{self.config.camera_id}] 🎉 업로드 완료 (성공: {sum(upload_results.values())}/{len(upload_results)})")

        except Exception as e:
            self.stats["uploads_failed"] += 1
            print(f"[{self.config.camera_id}] ❌ 업로드 오류: {e}")
            import traceback
            traceback.print_exc()

        finally:
            # 🔑 업로드 처리 완료 후 중복 방지 set에서 제거
            if violation_id is not None and violation_id in self.uploaded_violation_ids:
                self.uploaded_violation_ids.discard(violation_id)

    # ------------------------------------------------------------
    def _find_latest_outputs(self, v: Dict):
        """
        Fallback: glob으로 최신 산출물 검색
        Pipeline이 생성한 파일명 형식: violation_{track_id}_{violation_type}_{timestamp}_*
        """
        base = Path("outputs/violations")
        track_id = v['track_id']
        vtype = v['violation_type']

        # 해당 track_id + violation_type으로 시작하는 파일들 검색
        pattern_prefix = f"violation_{track_id}_{vtype}_"

        try:
            # 각 디렉토리에서 최신 파일 찾기
            images = sorted((base / "images").glob(f"{pattern_prefix}*_violation.jpg"), key=lambda p: p.stat().st_mtime, reverse=True)
            videos = sorted((base / "videos").glob(f"{pattern_prefix}*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
            vehicle_crops = sorted((base / "crops").glob(f"{pattern_prefix}*_vehicle.jpg"), key=lambda p: p.stat().st_mtime, reverse=True)
            plate_crops = sorted((base / "crops").glob(f"{pattern_prefix}*_plate.jpg"), key=lambda p: p.stat().st_mtime, reverse=True)

            if not images and not videos:
                return None

            output_paths = {
                "violation_image": str(images[0]) if images else None,
                "video_clip": str(videos[0]) if videos else None,
                "vehicle_crop": str(vehicle_crops[0]) if vehicle_crops else None,
                "plate_crop": str(plate_crops[0]) if plate_crops else None,
            }

            print(f"[{self.config.camera_id}] 🔍 Fallback으로 산출물 검색 성공 (Track {track_id})")
            return output_paths

        except Exception as e:
            print(f"[{self.config.camera_id}] ❌ Fallback 검색 실패: {e}")
            return None

    # ------------------------------------------------------------
    def _get_output_path(self, base: Path, v: Dict, t: str):
        """Legacy 함수 (사용하지 않음)"""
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
        """3-Thread 병렬 구조 시작"""
        self.stats["start_time"] = time.time()

        # Thread 1: 영상 캡처
        capture_thread = threading.Thread(target=self.capture_loop, daemon=True, name=f"Capture-{self.config.camera_id}")

        # Thread 2: 추론 (YOLO + Lane 순차)
        inference_thread = threading.Thread(target=self.inference_loop, daemon=True, name=f"Inference-{self.config.camera_id}")

        # Thread 3: 업로드 (S3 + MQTT)
        uploader_thread = threading.Thread(target=self.uploader_loop, daemon=True, name=f"Uploader-{self.config.camera_id}")

        capture_thread.start()
        inference_thread.start()
        uploader_thread.start()

        return [capture_thread, inference_thread, uploader_thread]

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
                connected = self.mqtt_client.connect()
                if connected:
                    print("✓ MQTT 연결 성공")
                else:
                    print("⚠️ MQTT 연결 실패 - 브로커에 접근할 수 없습니다")
                    self.mqtt_client = None
            except Exception as e:
                print(f"⚠️ MQTT 연결 실패: {e}")
                self.mqtt_client = None

        # S3
        if self.enable_s3_upload:
            try:
                print("🔧 BackendClient 초기화 중...")
                self.backend_client = BackendClient()
                print("🔧 S3Uploader 초기화 중...")
                self.s3_uploader = S3Uploader()
                print("✓ S3 업로드 초기화 완료")
            except Exception as e:
                print(f"⚠️ S3 초기화 실패: {e}")
                import traceback
                traceback.print_exc()
                self.backend_client = None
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
                    frame_skip_n=1,  # ⭐ MUST: future collector가 30프레임 모을 수 있도록
                    max_queue_size=5,
                    target_width=1280,
                    target_height=720,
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
        print("\n▶️ 서비스 시작 (3-Thread 병렬 구조)")

        # 카메라별 3개 스레드 시작
        for cam_id, proc in self.processors.items():
            threads = proc.run()  # [capture, inference, uploader]
            self.threads.extend(threads)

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

            # 종료 신호 체크 (sleep 후 바로)
            if self.stop_flag.is_set():
                break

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

                print("  큐 상태")
                print(f"    - frame_queue: {proc.frame_queue.qsize()}/3")
                print(f"    - upload_queue: {proc.upload_queue.qsize()}/50")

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
