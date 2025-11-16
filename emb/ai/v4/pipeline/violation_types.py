"""
위반 타입 정의 및 상태 관리
"""
from enum import IntEnum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime


class ViolationType(IntEnum):
    """
    위반 타입 (재정렬된 번호 체계)

    Type 1: 실선구간 차선변경
    Type 2: 동시 차로변경
    Type 3: 차선 물기
    Type 4: 2개 차로 연속변경
    Type 5: 중앙선 침범 ⭐ NEW
    Type 6: 정지선 침범 (미구현)
    Type 7: 꼬리물기
    """
    NORMAL = 0  # 정상
    SOLID_LINE_CROSSING = 1  # Type 1: 실선구간 차선변경
    SIMULTANEOUS_LANE_CHANGE = 2  # Type 2: 동시 차로변경
    LANE_STRADDLING = 3  # Type 3: 차선 물기
    DOUBLE_LANE_CHANGE = 4  # Type 4: 2개 차로 연속변경
    CENTER_LINE_VIOLATION = 5  # Type 5: 중앙선 침범 ⭐ NEW
    STOP_LINE_VIOLATION = 6  # Type 6: 정지선 침범 (미구현)
    TAILGATING = 7  # Type 7: 꼬리물기 (횡단보도 내 5초 체류)


@dataclass
class ViolationEvent:
    """위반 이벤트"""
    track_id: int  # 추적 ID
    violation_type: ViolationType  # 위반 타입
    frame_idx: int  # 위반 발생 프레임
    timestamp: float  # 위반 발생 시간 (초)
    bbox: List[float]  # 차량 bbox [x1, y1, x2, y2]
    confidence: float  # 위반 판단 신뢰도
    
    # 추가 정보
    plate_number: Optional[str] = None  # 번호판 번호
    evidence_frames: List[int] = field(default_factory=list)  # 증거 프레임 인덱스
    metadata: Dict = field(default_factory=dict)  # 추가 메타데이터
    
    # 산출물 경로
    violation_image_path: Optional[str] = None  # 위반 순간 이미지
    video_clip_path: Optional[str] = None  # 10초 영상
    vehicle_crop_path: Optional[str] = None  # 차량 확대 이미지
    plate_crop_path: Optional[str] = None  # 번호판 확대 이미지
    json_path: Optional[str] = None  # JSON 메타데이터
    
    def to_dict(self) -> Dict:
        """딕셔너리로 변환"""
        return {
            'track_id': self.track_id,
            'violation_type': int(self.violation_type),
            'violation_name': self.violation_type.name,
            'frame_idx': self.frame_idx,
            'timestamp': self.timestamp,
            'bbox': self.bbox,
            'confidence': self.confidence,
            'plate_number': self.plate_number,
            'evidence_frames': self.evidence_frames,
            'metadata': self.metadata,
            'outputs': {
                'violation_image': self.violation_image_path,
                'video_clip': self.video_clip_path,
                'vehicle_crop': self.vehicle_crop_path,
                'plate_crop': self.plate_crop_path,
                'json': self.json_path
            }
        }


class ViolationTracker:
    """
    차량별 위반 상태 추적
    """
    
    def __init__(self, fps: float = 15.0):
        """
        Args:
            fps: 프레임 레이트
        """
        self.fps = fps
        
        # 차량별 상태
        self.vehicle_states: Dict[int, Dict] = {}
        
        # 확정된 위반 이벤트
        self.violations: List[ViolationEvent] = []
        
        # 중복 방지 (같은 차량, 같은 위반은 5초 이내 중복 무시)
        self.recent_violations: Dict[Tuple[int, int], float] = {}  # (track_id, type) -> timestamp
        self.dedup_window = 5.0  # 초
    
    def get_or_create_state(self, track_id: int) -> Dict:
        """
        차량 상태 가져오기 또는 생성
        
        Returns:
            state: {
                'lane_change_history': [],  # 차선 변경 기록
                'lane_straddle_start': None,  # 차선 물기 시작 프레임
                'intersection_entry': None,  # 교차로 진입 프레임
                'current_lane_id': None,  # 현재 차로 ID
                ...
            }
        """
        if track_id not in self.vehicle_states:
            self.vehicle_states[track_id] = {
                'lane_change_history': [],  # [(frame, from_lane, to_lane), ...]
                'lane_straddle_start': None,
                'intersection_entry_frame': None,
                'current_lane_id': None,
                'last_update_frame': 0
            }
        
        return self.vehicle_states[track_id]
    
    def add_violation(self, 
                     track_id: int,
                     violation_type: ViolationType,
                     frame_idx: int,
                     bbox: List[float],
                     confidence: float = 1.0,
                     metadata: Optional[Dict] = None) -> bool:
        """
        위반 이벤트 추가
        
        Returns:
            added: 추가 성공 여부 (중복이면 False)
        """
        timestamp = frame_idx / self.fps
        
        # 중복 체크
        key = (track_id, int(violation_type))
        if key in self.recent_violations:
            last_time = self.recent_violations[key]
            if timestamp - last_time < self.dedup_window:
                return False  # 중복
        
        # 위반 이벤트 생성
        event = ViolationEvent(
            track_id=track_id,
            violation_type=violation_type,
            frame_idx=frame_idx,
            timestamp=timestamp,
            bbox=bbox,
            confidence=confidence,
            metadata=metadata or {}
        )
        
        self.violations.append(event)
        self.recent_violations[key] = timestamp
        
        return True
    
    def get_violations(self, 
                      track_id: Optional[int] = None,
                      violation_type: Optional[ViolationType] = None) -> List[ViolationEvent]:
        """위반 이벤트 조회"""
        filtered = self.violations
        
        if track_id is not None:
            filtered = [v for v in filtered if v.track_id == track_id]
        
        if violation_type is not None:
            filtered = [v for v in filtered if v.violation_type == violation_type]
        
        return filtered
    
    def clear_old_states(self, current_frame: int, max_age: int = 300):
        """오래된 차량 상태 정리 (메모리 절약)"""
        to_remove = []
        
        for track_id, state in self.vehicle_states.items():
            if current_frame - state['last_update_frame'] > max_age:
                to_remove.append(track_id)
        
        for track_id in to_remove:
            del self.vehicle_states[track_id]


