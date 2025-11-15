"""
Road-Cop 메인 파이프라인 (U-Net Segmentation 버전)

전체 흐름:
[1] YOLO → 차량 + 횡단보도 + 정지선 검출
[2] ByteTrack → 차량 추적
[3] 씬 분류 → 교차로 vs 일반도로
[3-A] 교차로 → 꼬리물기 (Type 7)
[3-B] 일반도로 → 차선 검출 + 위반 (Type 1~6)
[4] 위반 시 → 번호판 인식 + 산출물 생성
"""
import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Optional
import yaml
from tqdm import tqdm

from emb.ai.v3.models import YOLODetector, LaneDetector, SimpleTracker
from emb.ai.v3.models.lane_detector_trt import LaneDetectorTRT
from emb.ai.v3.pipeline.scene_classifier import SceneClassifier
from emb.ai.v3.pipeline.intersection_handler import IntersectionHandler
from emb.ai.v3.pipeline.normal_road_handler import NormalRoadHandler, LaneInfo
from emb.ai.v3.pipeline.violation_types import ViolationTracker, ViolationType
from emb.ai.v3.pipeline.frame_buffer import FrameBuffer, FutureFrameCollector
from emb.ai.v3.pipeline.output_generator import OutputGenerator


class RoadCopPipeline:
    """
    Road-Cop 메인 파이프라인
    """
    
    def __init__(self, config_path: str = "config/model_config.yaml"):
        """
        Args:
            config_path: 설정 파일 경로
        """
        print("\n" + "=" * 70)
        print("🚗 Road-Cop Pipeline 초기화")
        print("=" * 70)
        
        # Config 로드
        with open(config_path) as f:
            self.config = yaml.safe_load(f)
        
        # FPS
        self.fps = 15.0
        
        # 1. YOLO 검출기 (듀얼 모델)
        print("\n[1/8] YOLO 검출기 초기화...")
        self.yolo = YOLODetector(
            vehicle_model_path=self.config['yolo']['vehicle_model_path'],
            crosswalk_model_path=self.config['yolo']['crosswalk_model_path'],
            device=self.config['yolo']['device'],
            conf_threshold=self.config['yolo']['conf_threshold']
        )
        
        # 2. 차량 추적기
        print("\n[2/8] ByteTrack 추적기 초기화...")
        self.tracker = SimpleTracker(
            iou_threshold=self.config['tracker']['iou_threshold'],
            max_age=self.config['tracker']['max_age'],
            min_hits=self.config['tracker']['min_hits']
        )
        
        # 3. 차선 검출기 (U-Net Segmentation)
        print("\n[3/8] U-Net Segmentation 검출기 초기화...")

        # TensorRT 또는 PyTorch 선택
        model_type = self.config['lane'].get('model_type', 'pytorch')
        if model_type == 'tensorrt':
            self.lane_detector = LaneDetectorTRT(
                engine_path=self.config['lane']['model_path']
            )
        else:
            self.lane_detector = LaneDetector(
                model_path=self.config['lane']['model_path'],
                device=self.config['lane']['device'],
                confidence_threshold=self.config['lane']['confidence_threshold']
            )
        
        # U-Net lane_type은 그대로 사용 (더 이상 한글 매핑 불필요)
        # LaneInfo가 내부적으로 하위 호환성을 위한 line_type, line_color를 제공함
        
        # 4. 씬 분류기
        print("\n[4/8] 씬 분류기 초기화...")
        self.scene_classifier = SceneClassifier(
            min_crosswalks=4,
            parallel_threshold=15.0,
            perpendicular_threshold=(80, 100)
        )
        
        # 5. 핸들러
        print("\n[5/8] 위반 핸들러 초기화...")
        self.intersection_handler = IntersectionHandler(
            fps=self.fps,
            dwell_time_threshold=5.0,
            overlap_ratio_threshold=0.3
        )

        self.normal_road_handler = NormalRoadHandler(
            fps=self.fps,
            lane_distance_threshold=30.0,
            straddle_time_threshold=3.0,
            lane_change_window=3.0,
            simultaneous_window=4.0,
            stopline_overlap_threshold=0.1
        )
        
        # 6. 위반 추적기
        print("\n[6/8] 위반 추적기 초기화...")
        self.violation_tracker = ViolationTracker(fps=self.fps)
        
        # 7. 프레임 버퍼 & 산출물 생성기
        print("\n[7/8] 프레임 버퍼 & 산출물 생성기 초기화...")
        self.frame_buffer = FrameBuffer(buffer_seconds=5.0, fps=self.fps)
        self.future_collector = FutureFrameCollector(fps=self.fps, collect_seconds=5.0)
        self.output_generator = OutputGenerator(
            output_dir="outputs/violations",
            fps=self.fps
        )
        
        # 상태
        self.frame_idx = 0
        self.pending_outputs = {}  # violation_id -> 정보

        # 위반 설정
        self.min_violation_confidence = self.config['violation'].get('min_confidence', 0.8)
        self.enable_visualization = self.config['violation'].get('enable_visualization', True)
        self.save_violation_frames = self.config['violation'].get('save_violation_frames', True)

        print(f"\n[8/8] 위반 감지 설정:")
        print(f"  - 최소 신뢰도: {self.min_violation_confidence}")
        print(f"  - 시각화: {'활성화' if self.enable_visualization else '비활성화'}")

        print("\n" + "=" * 70)
        print("✅ 초기화 완료!")
        print("=" * 70)
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        단일 프레임 처리
        
        Args:
            frame: BGR 이미지
        
        Returns:
            result: 처리 결과
        """
        result = {
            'frame_idx': self.frame_idx,
            'vehicles': [],
            'crosswalks': [],
            'stoplines': [],
            'tracks': [],
            'lanes': [],
            'scene_type': 'normal_road',
            'violations': []
        }
        
        # 프레임 버퍼에 추가
        self.frame_buffer.add_frame(frame, self.frame_idx)
        
        # [1] YOLO 검출
        vehicles, crosswalks, stoplines = self.yolo.detect(frame)
        result['vehicles'] = vehicles
        result['crosswalks'] = crosswalks
        result['stoplines'] = stoplines
        
        # [2] ByteTrack 추적
        tracks = self.tracker.update(vehicles)
        result['tracks'] = [t.to_dict() for t in tracks]
        
        # [3] 씬 분류
        scene_type = self.scene_classifier.classify(crosswalks)
        result['scene_type'] = scene_type
        
        violations = []

        if scene_type == "intersection":
            # [3-A] 교차로 모드: 꼬리물기만
            intersection_zone = self.scene_classifier.intersection_zone

            # Type 7: 꼬리물기
            viols = self.intersection_handler.process_frame(
                tracks, intersection_zone, self.frame_idx
            )
            violations.extend(viols)

        else:
            # [3-B] 일반 도로 모드: 차선 위반 + 정지선 침범
            # 차선 검출 (U-Net Segmentation)
            lane_lines = self.lane_detector.detect(frame)

            # LaneInfo 객체로 변환 (lane_type을 그대로 전달)
            lanes = []
            for i, lane_data in enumerate(lane_lines):
                lane = LaneInfo(
                    lane_id=i,
                    points=lane_data['points'],
                    lane_type=lane_data['lane_type']  # 'white_solid', 'yellow_dotted' 등
                )
                lanes.append(lane)

            result['lanes'] = [
                {
                    'lane_id': l.lane_id,
                    'points': l.points,
                    'lane_type': l.lane_type,  # 'white_solid', 'yellow_dotted' 등
                    'line_type': l.line_type,  # 하위 호환: '실선', '점선'
                    'line_color': l.line_color  # 하위 호환: '백색', '황색'
                }
                for l in lanes
            ]

            # Type 1~6: 차선 위반 + 정지선 침범
            viols = self.normal_road_handler.process_frame(
                tracks, lanes, self.frame_idx, stoplines
            )
            violations.extend(viols)
        
        # 위반 처리 (신뢰도 필터링)
        filtered_violations = []
        for viol in violations:
            # 신뢰도 체크
            if viol['confidence'] < self.min_violation_confidence:
                print(f"⚠️  낮은 신뢰도 위반 필터링: Track {viol['track_id']}, "
                      f"Type {viol['violation_type']}, Conf {viol['confidence']:.2f}")
                continue

            filtered_violations.append(viol)

            # 위반 추가
            added = self.violation_tracker.add_violation(
                track_id=viol['track_id'],
                violation_type=viol['violation_type'],
                frame_idx=self.frame_idx,
                bbox=viol['bbox'],
                confidence=viol['confidence'],
                metadata=viol.get('metadata', {})
            )

            if added:
                # 시각화 프레임 생성
                vis_frame = self._visualize_violation(frame.copy(), viol, tracks, lanes if 'lanes' in locals() else [])

                # 미래 프레임 수집 시작
                violation_id = self.future_collector.start_collection(self.frame_idx)

                # 🔑 violation_id를 violation 정보에 추가 (integrated_service에서 사용)
                viol['violation_id'] = violation_id

                # 대기 중인 산출물 기록
                self.pending_outputs[violation_id] = {
                    'violation': viol,
                    'violation_frame': vis_frame if self.enable_visualization else frame.copy()
                }

                # 콘솔 출력
                self._print_violation_detected(viol, violation_id)

                # 시각화 프레임 저장 (옵션)
                if self.save_violation_frames and self.enable_visualization:
                    self._save_visualization_frame(vis_frame, violation_id, viol)
        
        result['violations'] = violations

        # 실시간 모니터링용 시각화 프레임 생성
        if self.enable_visualization:
            vis_frame = self._visualize_realtime(
                frame.copy(),
                crosswalks,
                stoplines,
                tracks,
                lanes if scene_type == "normal_road" and 'lanes' in locals() else [],
                filtered_violations
            )
            result['visualization'] = vis_frame

        # 미래 프레임 수집
        self.future_collector.add_frame(frame, self.frame_idx)

        # 완료된 산출물 생성
        completed_outputs = self._generate_completed_outputs()

        # 🔑 완성된 산출물 정보를 result에 추가
        if completed_outputs:
            result['completed_outputs'] = completed_outputs

        # 프레임 인덱스 증가
        self.frame_idx += 1

        return result
    
    def _generate_completed_outputs(self):
        """완료된 위반의 산출물 생성"""
        completed_ids = []
        completed_outputs = {}  # violation_id -> output_paths 매핑

        for violation_id, info in self.pending_outputs.items():
            if self.future_collector.is_complete(violation_id):
                # 미래 프레임 가져오기
                future_frames = self.future_collector.get_collection(violation_id)

                # 클립 생성 (앞 5초 + 뒤 5초)
                violation_frame_idx = info['violation']['frame_idx']
                clip_frames = self.frame_buffer.get_violation_clip(
                    violation_frame_idx,
                    future_frames
                )

                # 산출물 생성 (위반 차량 ID 전달)
                output_paths = self.output_generator.generate_all_outputs(
                    violation_event=info['violation'],
                    violation_frame=info['violation_frame'],
                    clip_frames=clip_frames,
                    violation_track_id=info['violation']['track_id']
                )

                print(f"\n📦 산출물 생성 완료 (Violation ID: {violation_id})")
                print(f"  - 이미지: {output_paths.get('violation_image')}")
                print(f"  - 영상: {output_paths.get('video_clip')}")
                print(f"  - JSON: {output_paths.get('json')}")

                # 🔑 생성된 파일 경로를 위반 정보에 저장
                info['violation']['output_paths'] = output_paths

                completed_ids.append(violation_id)
                completed_outputs[violation_id] = output_paths

        # 완료된 것 제거
        for vid in completed_ids:
            del self.pending_outputs[vid]

            # 🔑 FutureFrameCollector의 completed_collections에서도 제거 (메모리 절약)
            if hasattr(self.future_collector, 'completed_collections') and vid in self.future_collector.completed_collections:
                del self.future_collector.completed_collections[vid]

        return completed_outputs
    
    def process_images(self, image_dir: str) -> Dict:
        """이미지 시퀀스 처리 (test_data용)"""
        image_dir = Path(image_dir)
        
        # 이미지 파일 찾기
        image_files = sorted(list(image_dir.glob("*.jpg")) + 
                           list(image_dir.glob("*.png")))
        
        if len(image_files) == 0:
            print(f"❌ 이미지를 찾을 수 없습니다: {image_dir}")
            return {}
        
        print(f"\n📁 이미지 로드: {len(image_files)}개")
        print(f"   경로: {image_dir}")
        
        # 초기화
        self.reset()
        
        # 프레임 처리
        all_violations = []
        
        for img_path in tqdm(image_files, desc="프레임 처리"):
            frame = cv2.imread(str(img_path))
            
            if frame is None:
                print(f"⚠️  이미지 로드 실패: {img_path}")
                continue
            
            result = self.process_frame(frame)
            
            if result['violations']:
                all_violations.extend(result['violations'])
        
        # 대기 중인 산출물 강제 생성
        print("\n⏳ 남은 산출물 생성 중...")
        self._force_generate_pending_outputs()
        
        # 요약
        summary = {
            'total_frames': len(image_files),
            'total_violations': len(all_violations),
            'violations_by_type': self._count_violations_by_type(all_violations)
        }
        
        return summary
    
    def _force_generate_pending_outputs(self):
        """대기 중인 산출물 강제 생성"""
        for violation_id, info in self.pending_outputs.items():
            future_frames = self.future_collector.get_collection(violation_id)
            
            if future_frames is None:
                future_frames = []
            
            violation_frame_idx = info['violation']['frame_idx']
            clip_frames = self.frame_buffer.get_violation_clip(
                violation_frame_idx,
                future_frames
            )
            
            output_paths = self.output_generator.generate_all_outputs(
                violation_event=info['violation'],
                violation_frame=info['violation_frame'],
                clip_frames=clip_frames,
                violation_track_id=info['violation']['track_id']
            )
            
            print(f"\n📦 산출물 생성 (강제): Violation ID {violation_id}")
        
        self.pending_outputs.clear()
    
    def _count_violations_by_type(self, violations: List[Dict]) -> Dict:
        """위반 타입별 카운트"""
        counts = {}
        
        for viol in violations:
            vtype = int(viol['violation_type'])
            counts[vtype] = counts.get(vtype, 0) + 1
        
        return counts
    
    def reset(self):
        """상태 초기화"""
        self.frame_idx = 0
        self.tracker.reset()
        self.intersection_handler.reset()
        self.normal_road_handler.reset()
        self.frame_buffer.clear()
        self.pending_outputs.clear()
    
    def get_statistics(self) -> Dict:
        """통계 반환"""
        violations = self.violation_tracker.get_violations()

        return {
            'total_violations': len(violations),
            'by_type': self._count_violations_by_type(
                [{'violation_type': v.violation_type} for v in violations]
            ),
            'pending_outputs': len(self.pending_outputs)
        }

    def _visualize_realtime(self,
                            frame: np.ndarray,
                            crosswalks: List[Dict],
                            stoplines: List[Dict],
                            tracks: List,
                            lanes: List,
                            violations: List[Dict]) -> np.ndarray:
        """
        실시간 모니터링용 시각화 (매 프레임)
        - 차량: 초록색 bbox (일반) / 빨간색 bbox (위반)
        - 횡단보도: 파란색 bbox
        - 정지선: 노란색 bbox
        - 차선: polyline (황색선=노란색, 백색선=하늘색)
        - 위반 시: 차량 위에 한국어 위반 사항 표시
        """
        vis_frame = frame.copy()

        # 위반 차량 track_id 추출
        violation_track_ids = {v['track_id']: v for v in violations}

        # 1. 횡단보도 그리기 (파란색)
        for cw in crosswalks:
            x1, y1, x2, y2 = [int(v) for v in cw['bbox']]
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
            cv2.putText(vis_frame, "Crosswalk", (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

        # 2. 정지선 그리기 (노란색)
        for sl in stoplines:
            x1, y1, x2, y2 = [int(v) for v in sl['bbox']]
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
            cv2.putText(vis_frame, "Stopline", (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

        # 3. 차선 그리기 (polyline)
        for lane in lanes:
            if isinstance(lane, dict):
                points = lane['points']
                line_color = lane.get('line_color', '백색')
                line_type = lane.get('line_type', '실선')
            else:  # LaneInfo 객체
                points = lane.points
                line_color = lane.line_color
                line_type = lane.line_type

            if len(points) < 2:
                continue

            pts = np.array([(int(x), int(y)) for x, y in points], dtype=np.int32)

            # 색상: 황색=노란색, 백색=하늘색
            if line_color == "황색":
                color = (0, 255, 255)  # 노란색 (BGR)
            else:
                color = (255, 255, 0)  # 하늘색 (BGR)

            # 두께: 실선=3, 점선=2
            thickness = 3 if line_type == "실선" else 2

            cv2.polylines(vis_frame, [pts], False, color, thickness)

        # 4. 차량 그리기
        for track in tracks:
            track_id = track.track_id if hasattr(track, 'track_id') else track['track_id']
            bbox = track.bbox if hasattr(track, 'bbox') else track['bbox']

            x1, y1, x2, y2 = [int(v) for v in bbox]

            # 위반 차량인지 확인
            if track_id in violation_track_ids:
                # 빨간색 bbox
                color = (0, 0, 255)
                thickness = 3

                cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, thickness)

                # 위반 사항 한국어 표시
                violation = violation_track_ids[track_id]
                vtype = int(violation['violation_type'])

                # 위반 이름 매핑 (Type 번호 제거)
                violation_names = {
                    1: "실선구간 차선변경",
                    2: "동시 차로변경",
                    3: "차선 물기",
                    4: "2개 차로 연속변경",
                    5: "중앙선 침범",
                    6: "정지선 침범",
                    7: "꼬리물기"
                }
                vname = violation_names.get(vtype, f"위반 Type {vtype}")

                # 텍스트 배경 및 표시
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.7
                text_thickness = 2

                (text_w, text_h), _ = cv2.getTextSize(vname, font, font_scale, text_thickness)

                # 빨간 배경
                cv2.rectangle(vis_frame, (x1, y1 - text_h - 10),
                            (x1 + text_w + 10, y1), (0, 0, 255), -1)

                # 흰색 텍스트
                cv2.putText(vis_frame, vname, (x1 + 5, y1 - 5),
                           font, font_scale, (255, 255, 255), text_thickness)

            else:
                # 일반 차량: 초록색 bbox
                color = (0, 255, 0)
                thickness = 2

                cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, thickness)

                # Track ID 표시
                cv2.putText(vis_frame, f"ID:{track_id}", (x1, y1 - 5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        return vis_frame

    def _visualize_violation(self, frame: np.ndarray, violation: Dict, tracks: List, lanes: List) -> np.ndarray:
        """위반 시각화"""
        vis_frame = frame.copy()

        # 위반 타입 이름
        violation_names = {
            1: "Type 1: 실선구간 차선변경",
            2: "Type 2: 동시 차로변경",
            3: "Type 3: 차선 물기",
            4: "Type 4: 2개 차로 연속변경",
            5: "Type 5: 중앙선 침범",
            6: "Type 6: 정지선 침범",
            7: "Type 7: 꼬리물기"
        }

        vtype = int(violation['violation_type'])
        vname = violation_names.get(vtype, f"Type {vtype}")

        # 위반 차량 bbox 그리기 (빨간색)
        bbox = violation['bbox']
        x1, y1, x2, y2 = [int(v) for v in bbox]
        cv2.rectangle(vis_frame, (x1, y1), (x2, y2), (0, 0, 255), 3)

        # 위반 정보 텍스트
        conf = violation['confidence']
        label = f"VIOLATION: {vname}"
        conf_text = f"Confidence: {conf:.2f}"

        # 텍스트 배경
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        thickness = 2

        (label_w, label_h), _ = cv2.getTextSize(label, font, font_scale, thickness)
        (conf_w, conf_h), _ = cv2.getTextSize(conf_text, font, font_scale, thickness)

        # 상단에 빨간 배경 박스
        cv2.rectangle(vis_frame, (x1, y1 - label_h - conf_h - 20),
                     (x1 + max(label_w, conf_w) + 10, y1), (0, 0, 255), -1)

        # 텍스트 그리기
        cv2.putText(vis_frame, label, (x1 + 5, y1 - conf_h - 12),
                   font, font_scale, (255, 255, 255), thickness)
        cv2.putText(vis_frame, conf_text, (x1 + 5, y1 - 5),
                   font, font_scale, (255, 255, 255), thickness)

        # 다른 차량들 그리기 (초록색)
        for track in tracks:
            if track.track_id == violation['track_id']:
                continue
            tx1, ty1, tx2, ty2 = [int(v) for v in track.bbox]
            cv2.rectangle(vis_frame, (tx1, ty1), (tx2, ty2), (0, 255, 0), 2)
            cv2.putText(vis_frame, f"ID:{track.track_id}", (tx1, ty1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 차선 그리기 (파란색)
        for lane in lanes:
            points = np.array(lane.points, dtype=np.int32)
            if len(points) > 1:
                # 차선 색상 선택 (황색은 노란색, 백색은 파란색)
                if lane.line_color == "황색":
                    color = (0, 255, 255)  # 노란색
                else:
                    color = (255, 0, 0)  # 파란색
                
                # 실선은 굵게, 점선은 얇게
                thickness = 3 if lane.line_type == "실선" else 2
                cv2.polylines(vis_frame, [points], False, color, thickness)

        # 프레임 정보
        info_text = f"Frame: {self.frame_idx} | Track ID: {violation['track_id']}"
        cv2.putText(vis_frame, info_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        return vis_frame

    def _print_violation_detected(self, violation: Dict, violation_id: int):
        """위반 감지 콘솔 출력"""
        violation_names = {
            1: "실선구간 차선변경 (Type 1)",
            2: "동시 차로변경 (Type 2)",
            3: "차선 물기 (Type 3)",
            4: "2개 차로 연속변경 (Type 4)",
            5: "중앙선 침범 (Type 5)",
            6: "정지선 침범 (Type 6)",
            7: "꼬리물기 (Type 7)"
        }

        vtype = int(violation['violation_type'])
        vname = violation_names.get(vtype, f"Unknown Type {vtype}")

        print("\n" + "="*70)
        print(f"🚨 위반 감지! (Violation ID: {violation_id})")
        print("="*70)
        print(f"📍 위반 유형: {vname}")
        print(f"🚗 차량 Track ID: {violation['track_id']}")
        print(f"🎯 신뢰도: {violation['confidence']:.2%}")
        print(f"📊 프레임: {violation['frame_idx']}")
        print(f"📦 BBox: [{violation['bbox'][0]:.0f}, {violation['bbox'][1]:.0f}, "
              f"{violation['bbox'][2]:.0f}, {violation['bbox'][3]:.0f}]")

        # 메타데이터 출력
        if 'metadata' in violation and violation['metadata']:
            print("\n📋 추가 정보:")
            for key, value in violation['metadata'].items():
                if isinstance(value, float):
                    print(f"  - {key}: {value:.2f}")
                else:
                    print(f"  - {key}: {value}")

        print("="*70 + "\n")

    def _save_visualization_frame(self, frame: np.ndarray, violation_id: int, violation: Dict):
        """시각화 프레임 저장"""
        output_dir = Path(self.output_generator.output_dir) / "visualizations"
        output_dir.mkdir(parents=True, exist_ok=True)

        vtype = int(violation['violation_type'])
        track_id = violation['track_id']
        frame_idx = violation['frame_idx']

        filename = f"violation_{violation_id}_type{vtype}_track{track_id}_frame{frame_idx}.jpg"
        filepath = output_dir / filename

        cv2.imwrite(str(filepath), frame)
        print(f"💾 시각화 프레임 저장: {filepath}")