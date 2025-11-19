"""
교차로 핸들러: 정지선 침범 + 꼬리물기 위반 탐지 (Type 6, 7)

Type 6: 정지선 침범 (횡단보도 1개 이상일 때)
Type 7: 꼬리물기 (횡단보도 4개 이상, 교차로일 때)
"""
import numpy as np
from typing import List, Dict, Optional
from models.tracker import Track
from pipeline.violation_types import ViolationType
from utils.geometry import compute_overlap_ratio, compute_bbox_bottom_center


def bbox_overlap_ratio(bbox1: List[float], bbox2: List[float]) -> float:
    """두 bbox의 overlap 비율 계산 (bbox1 기준)"""
    x1_1, y1_1, x2_1, y2_1 = bbox1
    x1_2, y1_2, x2_2, y2_2 = bbox2

    # 겹치는 영역 계산
    x1_i = max(x1_1, x1_2)
    y1_i = max(y1_1, y1_2)
    x2_i = min(x2_1, x2_2)
    y2_i = min(y2_1, y2_2)

    if x2_i < x1_i or y2_i < y1_i:
        return 0.0

    intersection = (x2_i - x1_i) * (y2_i - y1_i)
    area1 = (x2_1 - x1_1) * (y2_1 - y1_1)

    if area1 == 0:
        return 0.0

    return intersection / area1


class IntersectionHandler:
    """
    교차로 모드: 정지선 침범 + 꼬리물기 위반 탐지
    """

    def __init__(self,
                 fps: float = 15.0,
                 dwell_time_threshold: float = 8.0,
                 overlap_ratio_threshold: float = 0.3,
                 stopline_overlap_threshold: float = 0.1,
                 stopline_dwell_time: float = 3.0):
        """
        Args:
            fps: 프레임 레이트
            dwell_time_threshold: 체류 시간 임계값 (초)
            overlap_ratio_threshold: 최소 겹침 비율 (교차로 영역)
            stopline_overlap_threshold: 정지선 침범 판단 overlap 비율
            stopline_dwell_time: 정지선 위에서의 체류 시간 임계값 (초)
        """
        self.fps = fps
        self.dwell_time_threshold = dwell_time_threshold
        self.overlap_ratio_threshold = overlap_ratio_threshold
        self.stopline_overlap_threshold = stopline_overlap_threshold
        self.stopline_dwell_time = stopline_dwell_time

        # 차량별 교차로 진입 기록
        self.vehicle_entry: Dict[int, Dict] = {}  # track_id -> 진입 정보
        self.violation_history: Dict[int, List[int]] = {}  # track_id -> [frame_idx, ...]

        # 차량별 정지선 위 체류 기록
        self.stopline_dwell: Dict[int, Dict] = {}  # track_id -> {'start_frame': int, 'stopline_bbox': []}

        # 🚀 최적화: 중복 위반 방지 (같은 track_id는 5초 내 1회만)
        self.recent_tailgating_violations: Dict[int, float] = {}  # track_id -> last_violation_time
        self.recent_stopline_violations: Dict[int, float] = {}  # track_id -> last_violation_time
        self.violation_cooldown = 5.0  # 초

        print(f"🚦 IntersectionHandler 초기화")
        print(f"  - Dwell time: {dwell_time_threshold}초")
        print(f"  - Overlap threshold: {overlap_ratio_threshold}")
        print(f"  - Stopline overlap threshold: {stopline_overlap_threshold}")
        print(f"  - Stopline dwell time: {stopline_dwell_time}초")
        print(f"  - 위반 중복 방지 쿨다운: {self.violation_cooldown}초")
    
    def process_frame(self,
                     tracks: List[Track],
                     intersection_zone: Optional[List[float]],
                     frame_idx: int,
                     stoplines: List[Dict] = None) -> List[Dict]:
        """
        프레임 처리: 정지선 침범 + 꼬리물기 위반 체크

        Args:
            tracks: 활성 추적 리스트
            intersection_zone: 교차로 영역 [x1, y1, x2, y2] (교차로일 때만)
            frame_idx: 현재 프레임 인덱스
            stoplines: 검출된 정지선 리스트 (optional)

        Returns:
            violations: 위반 리스트
                [{'track_id': 1, 'type': 6 or 7, 'frame_idx': 120, ...}, ...]
        """
        violations = []
        current_time = frame_idx / self.fps

        if stoplines is None:
            stoplines = []

        # [1] 정지선 침범 체크 (Type 6) - 항상 체크
        stopline_viols = self._check_stopline_violation(tracks, stoplines, frame_idx)
        violations.extend(stopline_viols)

        # [2] 꼬리물기 체크 (Type 7) - 교차로일 때만
        if intersection_zone is not None:
            tailgating_viols = self._check_tailgating(tracks, intersection_zone, frame_idx, current_time)
            violations.extend(tailgating_viols)

        return violations

    def _check_tailgating(self,
                         tracks: List[Track],
                         intersection_zone: List[float],
                         frame_idx: int,
                         current_time: float) -> List[Dict]:
        """꼬리물기 체크 (Type 7)"""
        violations = []

        for track in tracks:
            track_id = track.track_id
            bbox = track.bbox
            
            # 교차로 영역과 겹침 비율 계산
            overlap_ratio = compute_overlap_ratio(bbox, intersection_zone)

            # 교차로 내부에 있는지 확인
            if overlap_ratio >= self.overlap_ratio_threshold:
                # 진입 기록
                if track_id not in self.vehicle_entry:
                    self.vehicle_entry[track_id] = {
                        'entry_frame': frame_idx,
                        'entry_time': current_time,
                        'last_seen_frame': frame_idx
                    }
                else:
                    # 업데이트
                    self.vehicle_entry[track_id]['last_seen_frame'] = frame_idx

                # 체류 시간 계산
                entry_time = self.vehicle_entry[track_id]['entry_time']
                dwell_time = current_time - entry_time

                # 위반 판단 (5초 이상 체류)
                if dwell_time >= self.dwell_time_threshold:
                    # 🚀 중복 방지: 이미 5초 이내에 위반 보고했는지 확인
                    should_report = False

                    if track_id not in self.recent_tailgating_violations:
                        # 첫 위반 - 보고!
                        should_report = True
                    else:
                        # 이미 위반 보고한 적 있음 - 쿨다운 시간 확인
                        last_violation_time = self.recent_tailgating_violations[track_id]
                        if current_time - last_violation_time >= self.violation_cooldown:
                            # 쿨다운 지남 - 다시 보고!
                            should_report = True

                    if should_report:
                        violations.append({
                            'track_id': track_id,
                            'violation_type': ViolationType.TAILGATING,
                            'frame_idx': frame_idx,
                            'bbox': bbox,
                            'confidence': 0.95,
                            'metadata': {
                                'dwell_time': dwell_time,
                                'entry_frame': self.vehicle_entry[track_id]['entry_frame'],
                                'intersection_zone': intersection_zone
                            }
                        })

                        # 위반 시간 기록
                        self.recent_tailgating_violations[track_id] = current_time

                        # 위반 기록
                        if track_id not in self.violation_history:
                            self.violation_history[track_id] = []
                        self.violation_history[track_id].append(frame_idx)

                        print(f"🚨 꼬리물기 위반 감지!")
                        print(f"  - Track ID: {track_id}")
                        print(f"  - Frame: {frame_idx}")
                        print(f"  - Dwell time: {dwell_time:.1f}초")
            
            else:
                # 교차로 밖으로 나감
                if track_id in self.vehicle_entry:
                    del self.vehicle_entry[track_id]

        return violations

    def _check_stopline_violation(self,
                                  tracks: List[Track],
                                  stoplines: List[Dict],
                                  frame_idx: int) -> List[Dict]:
        """
        정지선 침범 체크 (Type 6)
        정지선 위에서 3초 이상 체류 시 위반

        Args:
            tracks: 활성 추적 리스트
            stoplines: 검출된 정지선 리스트
            frame_idx: 현재 프레임

        Returns:
            violations: 위반 리스트
        """
        violations = []

        if len(stoplines) == 0:
            # 정지선이 없으면 체류 기록 초기화
            self.stopline_dwell.clear()
            return violations

        # 현재 프레임에서 정지선 위에 있는 차량 추적
        on_stopline_tracks = set()

        for track in tracks:
            track_id = track.track_id
            bbox = track.bbox

            # 정지선과의 overlap 확인
            for stopline in stoplines:
                stopline_bbox = stopline['bbox']
                overlap = bbox_overlap_ratio(bbox, stopline_bbox)

                if overlap >= self.stopline_overlap_threshold:
                    # 정지선 위에 있음
                    on_stopline_tracks.add(track_id)

                    if track_id not in self.stopline_dwell:
                        # 정지선 위에 처음 진입
                        self.stopline_dwell[track_id] = {
                            'start_frame': frame_idx,
                            'stopline_bbox': stopline_bbox
                        }
                    else:
                        # 이미 정지선 위에 있었음 - 체류 시간 계산
                        start_frame = self.stopline_dwell[track_id]['start_frame']
                        dwell_frames = frame_idx - start_frame
                        dwell_time = dwell_frames / self.fps
                        current_time = frame_idx / self.fps

                        if dwell_time >= self.stopline_dwell_time:
                            # 🚀 중복 방지: 이미 5초 이내에 위반 보고했는지 확인
                            should_report = False

                            if track_id not in self.recent_stopline_violations:
                                # 첫 위반 - 보고!
                                should_report = True
                            else:
                                # 이미 위반 보고한 적 있음 - 쿨다운 시간 확인
                                last_violation_time = self.recent_stopline_violations[track_id]
                                if current_time - last_violation_time >= self.violation_cooldown:
                                    # 쿨다운 지남 - 다시 보고!
                                    should_report = True

                            if should_report:
                                # 3초 이상 체류 - 위반!
                                violation = {
                                    'track_id': track_id,
                                    'violation_type': ViolationType.STOP_LINE_VIOLATION,
                                    'frame_idx': frame_idx,
                                    'bbox': bbox,
                                    'confidence': 0.95,
                                    'metadata': {
                                        'stopline_bbox': stopline_bbox,
                                        'overlap_ratio': overlap,
                                        'dwell_time': dwell_time,
                                        'start_frame': start_frame
                                    }
                                }
                                violations.append(violation)

                                # 위반 시간 기록
                                self.recent_stopline_violations[track_id] = current_time

                                print(f"🚨 정지선 침범 위반!")
                                print(f"  - Track ID: {track_id}")
                                print(f"  - Frame: {frame_idx}")
                                print(f"  - Dwell time: {dwell_time:.1f}초")
                                print(f"  - Overlap: {overlap:.2%}")

                    break  # 하나의 정지선만 체크

        # 정지선에서 벗어난 차량 기록 삭제
        to_remove = []
        for track_id in self.stopline_dwell:
            if track_id not in on_stopline_tracks:
                to_remove.append(track_id)

        for track_id in to_remove:
            del self.stopline_dwell[track_id]

        return violations
    
    def reset(self):
        """상태 초기화"""
        self.vehicle_entry.clear()
        self.stopline_dwell.clear()
    
    def cleanup_old_entries(self, current_frame: int, max_age: int = 300):
        """오래된 진입 기록 정리"""
        to_remove = []
        
        for track_id, entry in self.vehicle_entry.items():
            if current_frame - entry['last_seen_frame'] > max_age:
                to_remove.append(track_id)
        
        for track_id in to_remove:
            del self.vehicle_entry[track_id]
    
    def get_status(self) -> Dict:
        """현재 상태 반환"""
        return {
            'active_vehicles': len(self.vehicle_entry),
            'entries': {
                track_id: {
                    'entry_frame': info['entry_frame'],
                    'dwell_frames': info['last_seen_frame'] - info['entry_frame'],
                    'violation_count': len(self.violation_history.get(track_id, []))
                }
                for track_id, info in self.vehicle_entry.items()
            }
        }


