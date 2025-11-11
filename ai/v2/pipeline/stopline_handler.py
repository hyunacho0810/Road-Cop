"""
정지선 침범 감지 핸들러 (Type 6)

정지선 침범 위반:
- 차량이 정지선을 넘어 정지한 경우
- 차량의 앞부분이 정지선 bbox를 침범하면 위반
"""
from typing import List, Dict, Optional, Tuple
from models.tracker import Track
from pipeline.violation_types import ViolationType
from utils.geometry import bbox_overlap_ratio


class StoplineHandler:
    """
    정지선 침범 감지 핸들러
    """
    
    def __init__(self,
                 fps: float = 15.0,
                 overlap_threshold: float = 0.1,
                 stopped_speed_threshold: float = 5.0):
        """
        Args:
            fps: 프레임 레이트
            overlap_threshold: 침범 판단 overlap 비율 (차량 bbox 기준)
            stopped_speed_threshold: 정지 판단 속도 임계값 (픽셀/초)
        """
        self.fps = fps
        self.overlap_threshold = overlap_threshold
        self.stopped_speed_threshold = stopped_speed_threshold

        # 차량별 상태
        self.vehicle_states: Dict[int, Dict] = {}

        print(f"🚦 StoplineHandler 초기화")
        print(f"  - Overlap threshold: {overlap_threshold}")
        print(f"  - Stopped speed: {stopped_speed_threshold} px/s")
    
    def process_frame(self,
                     tracks: List[Track],
                     stoplines: List[Dict],
                     frame_idx: int) -> List[Dict]:
        """
        프레임 처리: 정지선 침범 체크
        
        Args:
            tracks: 활성 추적 리스트
            stoplines: 검출된 정지선 리스트 [{'bbox': [x1,y1,x2,y2], 'conf': ...}, ...]
            frame_idx: 현재 프레임 인덱스
        
        Returns:
            violations: 위반 리스트
        """
        violations = []

        if len(stoplines) == 0:
            return violations

        current_time = frame_idx / self.fps
        
        for track in tracks:
            track_id = track.track_id
            bbox = track.bbox
            
            # 상태 초기화
            if track_id not in self.vehicle_states:
                self.vehicle_states[track_id] = {
                    'previous_bbox': bbox,
                    'previous_frame': frame_idx,
                    'stopline_violation_detected': False,
                    'violation_frame': None
                }
            
            state = self.vehicle_states[track_id]
            
            # 이미 위반 감지된 차량은 스킵
            if state['stopline_violation_detected']:
                continue
            
            # 차량이 정지 중인지 확인
            is_stopped = self._is_vehicle_stopped(track_id, bbox, frame_idx)
            
            if is_stopped:
                # 정지선과의 overlap 확인
                for stopline in stoplines:
                    stopline_bbox = stopline['bbox']
                    overlap = bbox_overlap_ratio(bbox, stopline_bbox)
                    
                    if overlap >= self.overlap_threshold:
                        # 정지선 침범!
                        violation = {
                            'track_id': track_id,
                            'violation_type': ViolationType.STOP_LINE_VIOLATION,
                            'frame_idx': frame_idx,
                            'bbox': bbox,
                            'confidence': 0.95,
                            'metadata': {
                                'stopline_bbox': stopline_bbox,
                                'overlap_ratio': overlap
                            }
                        }
                        violations.append(violation)
                        
                        # 중복 방지
                        state['stopline_violation_detected'] = True
                        state['violation_frame'] = frame_idx
                        
                        print(f"🚨 정지선 침범 위반!")
                        print(f"  - Track ID: {track_id}")
                        print(f"  - Overlap: {overlap:.2%}")

                        break  # 하나의 정지선만 체크
            
            # 상태 업데이트
            state['previous_bbox'] = bbox
            state['previous_frame'] = frame_idx
        
        return violations
    
    def _is_vehicle_stopped(self, 
                           track_id: int,
                           current_bbox: List[float],
                           current_frame: int) -> bool:
        """
        차량이 정지 중인지 판단
        
        Args:
            track_id: 차량 추적 ID
            current_bbox: 현재 bbox
            current_frame: 현재 프레임
        
        Returns:
            is_stopped: 정지 여부
        """
        state = self.vehicle_states.get(track_id)
        
        if state is None or state['previous_bbox'] is None:
            return False
        
        prev_bbox = state['previous_bbox']
        prev_frame = state['previous_frame']
        
        # bbox 중심점 이동 거리 계산
        cx1 = (current_bbox[0] + current_bbox[2]) / 2
        cy1 = (current_bbox[1] + current_bbox[3]) / 2
        
        cx2 = (prev_bbox[0] + prev_bbox[2]) / 2
        cy2 = (prev_bbox[1] + prev_bbox[3]) / 2
        
        distance = ((cx1 - cx2)**2 + (cy1 - cy2)**2)**0.5
        
        # 시간 차이
        frame_diff = current_frame - prev_frame
        if frame_diff == 0:
            return False
        
        time_diff = frame_diff / self.fps
        
        # 속도 계산 (픽셀/초)
        speed = distance / time_diff
        
        # 정지 판단
        return speed < self.stopped_speed_threshold

    def reset(self):
        """상태 초기화"""
        self.vehicle_states.clear()
    
    def get_status(self) -> Dict:
        """현재 상태 반환"""
        return {
            'active_vehicles': len(self.vehicle_states)
        }