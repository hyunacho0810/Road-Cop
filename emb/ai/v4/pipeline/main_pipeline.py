"""
Road-Cop 메인 파이프라인 (멀티스레드 최적화 + U-Net Segmentation)
- YOLO 검출 스레드 분리
- I/O 비동기 업로드 처리
- 디버그 저장 최소화 (I/O 병목 제거)
- CPU/GPU 병렬 실행 구조

전체 흐름:
[1] YOLO 스레드 → 차량, 횡단보도, 정지선 검출
[2] 메인 스레드 → 추적, 차선 검출, 위반 판별
[3] 실시간 위반 시각화 + 산출물 생성
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict
import yaml
import threading
import queue
from tqdm import tqdm

from models import YOLODetector, LaneDetector, SimpleTracker
from pipeline.scene_classifier import SceneClassifier
from pipeline.intersection_handler import IntersectionHandler
from pipeline.normal_road_handler import NormalRoadHandler, LaneInfo
from pipeline.violation_types import ViolationTracker
from pipeline.frame_buffer import FrameBuffer, FutureFrameCollector
from pipeline.output_generator import OutputGenerator


class RoadCopPipeline:
    """Road-Cop 메인 파이프라인"""

    def __init__(self, config_path: str = "config/model_config.yaml"):
        print("\n" + "=" * 70)
        print("🚗 Road-Cop Pipeline 초기화 (멀티스레드 최적화 버전)")
        print("=" * 70)

        with open(config_path) as f:
            self.config = yaml.safe_load(f)

        self.fps = 15.0
        self.frame_idx = 0
        self.pending_outputs = {}
        self.stop_event = threading.Event()

        # YOLO (GPU)
        print("[1/8] YOLO 초기화")
        self.yolo = YOLODetector(
            vehicle_model_path=self.config['yolo']['vehicle_model_path'],
            crosswalk_model_path=self.config['yolo']['crosswalk_model_path'],
            device=self.config['yolo']['device'],
            conf_threshold=self.config['yolo']['conf_threshold']
        )

        # ByteTrack
        print("[2/8] 추적기 초기화")
        self.tracker = SimpleTracker(
            iou_threshold=self.config['tracker']['iou_threshold'],
            max_age=self.config['tracker']['max_age'],
            min_hits=self.config['tracker']['min_hits']
        )

        # LaneDetector
        print("[3/8] U-Net 차선 검출기 초기화")
        self.lane_detector = LaneDetector(
            model_path=self.config['lane']['model_path'],
            device=self.config['lane']['device'],
            confidence_threshold=self.config['lane']['confidence_threshold'],
            img_w=320, img_h=180  # 해상도 절반으로 FPS 상승
        )

        # SceneClassifier / Handlers
        self.scene_classifier = SceneClassifier(
            min_crosswalks=4, parallel_threshold=15.0, perpendicular_threshold=(80, 100)
        )
        self.intersection_handler = IntersectionHandler(
            fps=self.fps, dwell_time_threshold=5.0,
            overlap_ratio_threshold=0.3, stopline_overlap_threshold=0.1
        )
        self.normal_road_handler = NormalRoadHandler(
            fps=self.fps, lane_distance_threshold=30.0,
            straddle_time_threshold=3.0, lane_change_window=3.0, simultaneous_window=4.0
        )
        self.violation_tracker = ViolationTracker(fps=self.fps)

        # Buffer / Output
        self.frame_buffer = FrameBuffer(buffer_seconds=5.0, fps=self.fps)
        self.future_collector = FutureFrameCollector(fps=self.fps, collect_seconds=5.0)
        self.output_generator = OutputGenerator(
            output_dir="outputs/violations",
            fps=self.fps,
            license_plate_model_path=self.config.get('license_plate', {}).get('model_path'),
            device=self.config.get('license_plate', {}).get('device', 'cuda'),
            plate_conf_threshold=self.config.get('license_plate', {}).get('conf_threshold', 0.25)
        )

        # Violation config
        self.min_violation_confidence = self.config['violation'].get('min_confidence', 0.8)
        self.enable_visualization = self.config['violation'].get('enable_visualization', True)
        self.save_violation_frames = self.config['violation'].get('save_violation_frames', True)

        # YOLO 스레드 큐
        self.frame_queue = queue.Queue(maxsize=3)
        self.yolo_result_queue = queue.Queue(maxsize=3)
        self.yolo_thread = threading.Thread(target=self._run_yolo_thread, daemon=True)
        self.yolo_thread.start()

        print("=" * 70)
        print("✅ 초기화 완료!")
        print("=" * 70)

    # --------------------------
    # YOLO 스레드
    # --------------------------
    def _run_yolo_thread(self):
        while not self.stop_event.is_set():
            try:
                frame_idx, frame = self.frame_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            try:
                vehicles, crosswalks, stoplines = self.yolo.detect(frame)
                self.yolo_result_queue.put((frame_idx, frame, vehicles, crosswalks, stoplines))
            except Exception as e:
                print(f"[YOLO Thread Error] {e}")

    # --------------------------
    # 메인 프레임 처리
    # --------------------------
    def process_frame(self, frame: np.ndarray) -> Dict:
        result = {
            'frame_idx': self.frame_idx,
            'vehicles': [], 'crosswalks': [], 'stoplines': [],
            'tracks': [], 'lanes': [], 'scene_type': 'normal_road',
            'violations': []
        }

        self.frame_buffer.add_frame(frame, self.frame_idx)

        # YOLO 비동기 입력 큐
        if not self.frame_queue.full():
            self.frame_queue.put((self.frame_idx, frame.copy()))

        # YOLO 결과 수신
        if self.yolo_result_queue.empty():
            return result
        frame_idx, frame, vehicles, crosswalks, stoplines = self.yolo_result_queue.get()
        result['vehicles'] = vehicles
        result['crosswalks'] = crosswalks
        result['stoplines'] = stoplines

        # 추적
        tracks = self.tracker.update(vehicles)
        result['tracks'] = [t.to_dict() for t in tracks]

        # 씬 분류
        scene_type = self.scene_classifier.classify(crosswalks)
        result['scene_type'] = scene_type

        violations = []

        if scene_type == "intersection":
            viols = self.intersection_handler.process_frame(tracks, self.scene_classifier.intersection_zone,
                                                            self.frame_idx, stoplines)
            violations.extend(viols)
        else:
            lane_lines = self.lane_detector.detect(frame)
            lanes = [
                LaneInfo(lane_id=i, points=d['points'], lane_type=d['lane_type'])
                for i, d in enumerate(lane_lines)
            ]
            result['lanes'] = [{'lane_id': l.lane_id, 'points': l.points,
                                'lane_type': l.lane_type,
                                'line_type': l.line_type,
                                'line_color': l.line_color} for l in lanes]
            viols = self.normal_road_handler.process_frame(tracks, lanes, self.frame_idx)
            violations.extend(viols)

        # 필터링 및 시각화
        filtered_violations = [v for v in violations if v['confidence'] >= self.min_violation_confidence]
        for v in filtered_violations:
            added = self.violation_tracker.add_violation(
                track_id=v['track_id'],
                violation_type=v['violation_type'],
                frame_idx=self.frame_idx,
                bbox=v['bbox'],
                confidence=v['confidence'],
                metadata=v.get('metadata', {})
            )
            if added:
                self._print_violation_detected(v)
        result['violations'] = filtered_violations

        # 시각화 최소화
        if self.enable_visualization and self.frame_idx % 5 == 0:
            vis = self._visualize_realtime(frame.copy(), crosswalks, stoplines, tracks, lanes, filtered_violations)
            result['visualization'] = vis

        self.frame_idx += 1
        return result

    # --------------------------
    # 헬퍼 함수들
    # --------------------------
    def _visualize_realtime(self, frame, crosswalks, stoplines, tracks, lanes, violations):
        vis = frame.copy()
        for cw in crosswalks:
            x1, y1, x2, y2 = map(int, cw['bbox'])
            cv2.rectangle(vis, (x1, y1), (x2, y2), (255, 0, 0), 2)
        for l in lanes:
            pts = np.array([(int(x), int(y)) for x, y in l.points], np.int32)
            color = (255, 255, 0) if l.line_color == "백색" else (0, 255, 255)
            cv2.polylines(vis, [pts], False, color, 2)
        for t in tracks:
            x1, y1, x2, y2 = map(int, t.bbox)
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 255, 0), 2)
        for v in violations:
            x1, y1, x2, y2 = map(int, v['bbox'])
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 0, 255), 3)
        return vis

    def _print_violation_detected(self, v):
        print(f"🚨 위반 감지: Track {v['track_id']} | Type {v['violation_type']} | Conf {v['confidence']:.2f}")

    def stop(self):
        self.stop_event.set()
        self.yolo_thread.join(timeout=1.0)
        print("🛑 YOLO 스레드 종료 완료")
