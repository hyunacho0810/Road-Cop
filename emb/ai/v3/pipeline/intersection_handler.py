"""
교차로 핸들러: 꼬리물기 위반 탐지 (Type 7)

조건:
1. 교차로 (횡단보도 4개 클러스터링)
2. 횡단보도 4개 영역 내부에서
3. 5초 이상 체류 (속도 무관)
"""
import numpy as np
from typing import List, Dict, Optional
from emb.ai.v3.models.tracker import Track
from emb.ai.v3.pipeline.violation_types import ViolationType
from emb.ai.v3.utils.geometry import compute_overlap_ratio, compute_bbox_bottom_center


class IntersectionHandler:
    """
    교차로 모드: 꼬리물기 위반 탐지
    """
    
    def __init__(self,
                 fps: float = 15.0,
                 dwell_time_threshold: float = 8.0,
                 overlap_ratio_threshold: float = 0.3):
        """
        Args:
            fps: 프레임 레이트
            dwell_time_threshold: 체류 시간 임계값 (초)
            overlap_ratio_threshold: 최소 겹침 비율
        """
        self.fps = fps
        self.dwell_time_threshold = dwell_time_threshold
        self.overlap_ratio_threshold = overlap_ratio_threshold
        
        # 차량별 교차로 진입 기록
        self.vehicle_entry: Dict[int, Dict] = {}  # track_id -> 진입 정보
        self.violation_history: Dict[int, List[int]] = {}  # track_id -> [frame_idx, ...]
        
        print(f"🚦 IntersectionHandler 초기화")
        print(f"  - Dwell time: {dwell_time_threshold}초")
        print(f"  - Overlap threshold: {overlap_ratio_threshold}")
    
    def process_frame(self,
                     tracks: List[Track],
                     intersection_zone: List[float],
                     frame_idx: int) -> List[Dict]:
        """
        프레임 처리: 꼬리물기 위반 체크
        
        Args:
            tracks: 활성 추적 리스트
            intersection_zone: 교차로 영역 [x1, y1, x2, y2]
            frame_idx: 현재 프레임 인덱스
        
        Returns:
            violations: 위반 리스트
                [{'track_id': 1, 'type': 8, 'frame_idx': 120, ...}, ...]
        """
        violations = []
        current_time = frame_idx / self.fps
        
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

                # 위반 판단 (8초 이상 체류, 중복 위반 가능)
                if dwell_time >= self.dwell_time_threshold:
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
    
    def reset(self):
        """상태 초기화"""
        self.vehicle_entry.clear()
    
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


