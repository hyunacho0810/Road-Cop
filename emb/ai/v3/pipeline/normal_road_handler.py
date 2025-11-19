"""
일반 도로 핸들러: 차선 위반 탐지

Type 1: 실선구간 차선변경 (실선을 넘어 차선 변경)
Type 2: 동시 차로변경 (4초 이내 2대 이상 같은 차선으로)
Type 3: 차선 물기 (차선 위 3초 이상 주행)
Type 4: 2개 차로 연속변경 (3초 이내 2번 차선 변경)
Type 5: 중앙선 침범 (노란색 이중선 침범, 차량의 1/3 이상)
Type 6: 정지선 침범 (정지선 overlap 10% 이상, 중복 위반 가능)
"""
from typing import List, Dict, Optional, Tuple
from emb.ai.v3.models.tracker import Track
from emb.ai.v3.pipeline.violation_types import ViolationType
from emb.ai.v3.utils.geometry import (
    compute_bbox_bottom_center,
    point_to_line_distance,
    bbox_overlap_ratio
)


class LaneInfo:
    """차선 정보"""
    def __init__(self,
                 lane_id: int,
                 points: List[Tuple[float, float]],
                 lane_type: str = "white_solid"):
        """
        Args:
            lane_id: 차선 ID
            points: 차선 좌표 [(x1,y1), (x2,y2), ...]
            lane_type: "white_solid" | "white_dotted" | "yellow_solid" | "yellow_dotted"
        """
        self.lane_id = lane_id
        self.points = points
        self.lane_type = lane_type

        # 하위 호환성을 위한 속성
        if lane_type.startswith("white"):
            self.line_color = "백색"
        elif lane_type.startswith("yellow"):
            self.line_color = "황색"
        else:
            self.line_color = "백색"

        if "solid" in lane_type:
            self.line_type = "실선"
        elif "dotted" in lane_type:
            self.line_type = "점선"
        else:
            self.line_type = "실선"


class NormalRoadHandler:
    """
    일반 도로 모드: 차선 위반 탐지
    """
    
    def __init__(self,
                 fps: float = 15.0,
                 lane_distance_threshold: float = 30.0,
                 straddle_time_threshold: float = 3.0,
                 lane_change_window: float = 3.0,
                 simultaneous_window: float = 4.0,
                 stopline_overlap_threshold: float = 0.3):
        """
        Args:
            fps: 프레임 레이트
            lane_distance_threshold: 차선 물기 판단 거리 (픽셀)
            straddle_time_threshold: 차선 물기 최소 시간 (초)
            lane_change_window: 2개 차로 연속변경 판단 윈도우 (초)
            simultaneous_window: 동시 차로변경 판단 윈도우 (초)
            stopline_overlap_threshold: 정지선 침범 판단 overlap 비율
        """
        self.fps = fps
        self.lane_distance_threshold = lane_distance_threshold
        self.straddle_time_threshold = straddle_time_threshold
        self.lane_change_window = lane_change_window
        self.simultaneous_window = simultaneous_window
        self.stopline_overlap_threshold = stopline_overlap_threshold

        # 차량별 상태
        self.vehicle_states: Dict[int, Dict] = {}
        
        # 차선 변경 이벤트 기록 (동시 차로변경 판단용)
        self.lane_change_events: List[Dict] = []  # [{'track_id', 'frame', 'from_lane', 'to_lane'}, ...]
        
        print(f"🛣️  NormalRoadHandler 초기화")
        print(f"  - Lane distance: {lane_distance_threshold}px")
        print(f"  - Straddle time: {straddle_time_threshold}초")
        print(f"  - Lane change window: {lane_change_window}초")
        print(f"  - Simultaneous window: {simultaneous_window}초")
    
    def process_frame(self,
                     tracks: List[Track],
                     lanes: List[LaneInfo],
                     frame_idx: int,
                     stoplines: List[Dict] = None) -> List[Dict]:
        """
        프레임 처리: 차선 위반 + 정지선 침범 체크

        Args:
            tracks: 활성 추적 리스트
            lanes: 검출된 차선 리스트
            frame_idx: 현재 프레임 인덱스
            stoplines: 검출된 정지선 리스트 (optional)

        Returns:
            violations: 위반 리스트
        """
        violations = []

        if stoplines is None:
            stoplines = []
        current_time = frame_idx / self.fps
        
        if len(lanes) == 0:
            return violations
        
        for track in tracks:
            track_id = track.track_id
            bbox = track.bbox
            
            # 차량 하단 중심점
            bottom_center = compute_bbox_bottom_center(bbox)
            
            # 차량의 현재 차선 및 차선과의 거리 계산
            lane_id, distance = self._find_closest_lane(bottom_center, lanes)
            
            # 상태 초기화
            if track_id not in self.vehicle_states:
                self.vehicle_states[track_id] = {
                    'current_lane_id': lane_id,
                    'previous_lane_id': lane_id,
                    'lane_change_history': [],  # [(frame, from_lane, to_lane), ...]
                    'straddle_start_frame': None,
                    'last_update_frame': frame_idx,
                    'violation_history': {}  # {violation_type: [frame_idx1, frame_idx2, ...]}
                }
            
            state = self.vehicle_states[track_id]
            prev_lane = state['current_lane_id']
            
            # 1. 차선 변경 감지
            if lane_id != prev_lane and prev_lane is not None:
                # 차선 변경 발생
                state['lane_change_history'].append((frame_idx, prev_lane, lane_id))

                # Type 1: 실선구간 차선변경 체크
                crossed_lane = self._get_crossed_lane(prev_lane, lane_id, lanes)
                if crossed_lane and "solid" in crossed_lane.lane_type:
                    # 실선 넘김!
                    violation = {
                        'track_id': track_id,
                        'violation_type': ViolationType.SOLID_LINE_CROSSING,
                        'frame_idx': frame_idx,
                        'bbox': bbox,
                        'confidence': 0.95,
                        'metadata': {
                            'from_lane': prev_lane,
                            'to_lane': lane_id,
                            'crossed_lane_id': crossed_lane.lane_id,
                            'lane_type': crossed_lane.lane_type
                        }
                    }
                    violations.append(violation)

                    print(f"🚨 실선구간 차선변경 위반!")
                    print(f"  - Track ID: {track_id}")
                    print(f"  - Lane {prev_lane} → {lane_id} ({crossed_lane.lane_type} 넘김)")

                # 동시 차로변경 이벤트 기록
                self.lane_change_events.append({
                    'track_id': track_id,
                    'frame': frame_idx,
                    'time': current_time,
                    'from_lane': prev_lane,
                    'to_lane': lane_id
                })

                print(f"  🔄 차선 변경: Track {track_id}, Lane {prev_lane} → {lane_id}")

                # Type 4: 2개 차로 연속변경 체크
                violation = self._check_double_lane_change(track_id, frame_idx, bbox)
                if violation:
                    violations.append(violation)

            # 2. 차선 물기 감지 (Type 3)
            if distance <= self.lane_distance_threshold:
                # 차선 위에 있음
                if state['straddle_start_frame'] is None:
                    # 차선 물기 시작
                    state['straddle_start_frame'] = frame_idx
                else:
                    # 차선 물기 지속 시간 계산
                    start_time = state['straddle_start_frame'] / self.fps
                    straddle_duration = current_time - start_time

                    if straddle_duration >= self.straddle_time_threshold:
                        # 위반! (중복 위반 가능)
                        violation = {
                            'track_id': track_id,
                            'violation_type': ViolationType.LANE_STRADDLING,
                            'frame_idx': frame_idx,
                            'bbox': bbox,
                            'confidence': 0.90,
                            'metadata': {
                                'straddle_duration': straddle_duration,
                                'start_frame': state['straddle_start_frame'],
                                'lane_id': lane_id,
                                'distance_to_lane': distance
                            }
                        }
                        violations.append(violation)

                        print(f"🚨 차선 물기 위반!")
                        print(f"  - Track ID: {track_id}")
                        print(f"  - Duration: {straddle_duration:.1f}초")
            else:
                # 차선에서 벗어남
                state['straddle_start_frame'] = None

            # 3. 중앙선 침범 감지 (Type 5)
            center_line_violation = self._check_center_line_violation(track_id, bbox, lanes, frame_idx)
            if center_line_violation:
                violations.append(center_line_violation)
                print(f"🚨 중앙선 침범 위반!")
                print(f"  - Track ID: {track_id}")
                print(f"  - Intrusion ratio: {center_line_violation['metadata']['intrusion_ratio']:.2%}")

            # 상태 업데이트
            state['previous_lane_id'] = prev_lane
            state['current_lane_id'] = lane_id
            state['last_update_frame'] = frame_idx

        # 4. 동시 차로변경 체크 (Type 2)
        simultaneous_violations = self._check_simultaneous_lane_change(frame_idx, tracks)
        violations.extend(simultaneous_violations)

        # 5. 정지선 침범 체크 (Type 6)
        stopline_violations = self._check_stopline_violation(tracks, stoplines, frame_idx)
        violations.extend(stopline_violations)

        # 오래된 이벤트 정리
        self._cleanup_old_events(current_time)

        return violations
    
    def _find_closest_lane(self, 
                          point: Tuple[float, float],
                          lanes: List[LaneInfo]) -> Tuple[Optional[int], float]:
        """
        점에서 가장 가까운 차선 찾기
        
        Returns:
            (lane_id, distance): 차선 ID와 거리
        """
        if len(lanes) == 0:
            return None, float('inf')
        
        min_distance = float('inf')
        closest_lane_id = None
        
        for lane in lanes:
            distance = point_to_line_distance(point, lane.points)
            
            if distance < min_distance:
                min_distance = distance
                closest_lane_id = lane.lane_id
        
        return closest_lane_id, min_distance
    
    def _get_crossed_lane(self,
                         from_lane_id: int,
                         to_lane_id: int,
                         lanes: List[LaneInfo]) -> Optional[LaneInfo]:
        """
        두 차로 사이에서 넘은 차선 찾기
        
        Args:
            from_lane_id: 출발 차로
            to_lane_id: 도착 차로
            lanes: 전체 차선 리스트
        
        Returns:
            crossed_lane: 넘은 차선 (LaneInfo) 또는 None
        """
        # 인접한 차로인지 확인
        lane_diff = abs(to_lane_id - from_lane_id)
        
        if lane_diff != 1:
            # 인접하지 않음 (2개 이상 차로 변경)
            return None
        
        # 넘은 차선 ID (두 차로 사이의 차선)
        if from_lane_id < to_lane_id:
            # 오른쪽으로 이동
            crossed_lane_id = from_lane_id
        else:
            # 왼쪽으로 이동
            crossed_lane_id = to_lane_id
        
        # 해당 차선 찾기
        for lane in lanes:
            if lane.lane_id == crossed_lane_id:
                return lane

        return None

    def _find_center_lines(self, lanes: List[LaneInfo]) -> List[LaneInfo]:
        """
        중앙선 찾기 (노란색 선들)

        Args:
            lanes: 전체 차선 리스트

        Returns:
            center_lines: 노란색(yellow_) 차선 리스트
        """
        center_lines = [lane for lane in lanes if lane.lane_type.startswith("yellow")]
        return center_lines

    def _check_center_line_violation(self,
                                    track_id: int,
                                    bbox: List[float],
                                    lanes: List[LaneInfo],
                                    frame_idx: int) -> Optional[Dict]:
        """
        중앙선 침범 체크 (Type 5)

        조건:
        - 노란색 이중선(중앙선)을 기준으로
        - 차량의 1/3 이상이 중앙선을 넘어가면 위반

        Args:
            track_id: 차량 추적 ID
            bbox: 차량 bbox [x1, y1, x2, y2]
            lanes: 전체 차선 리스트
            frame_idx: 현재 프레임

        Returns:
            violation: 위반 정보 또는 None
        """
        # 중앙선 찾기
        center_lines = self._find_center_lines(lanes)

        if len(center_lines) < 2:
            # 중앙선이 2개 미만이면 중앙선 침범 체크 불가
            return None

        # 차량의 전방 1/3 지점 계산
        x1, y1, x2, y2 = bbox
        vehicle_width = x2 - x1
        vehicle_center_x = (x1 + x2) / 2

        # 차량 머리 부분 (전방 1/3)
        vehicle_front_third = vehicle_width / 3

        # 중앙선들의 평균 위치 계산 (이중선의 중간)
        center_line_x_positions = []
        for center_line in center_lines:
            # 차량 y 좌표와 비슷한 높이의 중앙선 x 좌표 찾기
            vehicle_y = (y1 + y2) / 2

            # 차선 포인트 중 차량 y와 가장 가까운 점 찾기
            min_y_diff = float('inf')
            closest_x = None

            for x, y in center_line.points:
                y_diff = abs(y - vehicle_y)
                if y_diff < min_y_diff:
                    min_y_diff = y_diff
                    closest_x = x

            if closest_x is not None:
                center_line_x_positions.append(closest_x)

        if not center_line_x_positions:
            return None

        # 중앙선의 평균 X 위치
        center_line_x = sum(center_line_x_positions) / len(center_line_x_positions)

        # 차량이 중앙선을 넘었는지 판단
        # 차량 중심에서 중앙선까지의 거리
        distance_to_center = abs(vehicle_center_x - center_line_x)

        # 차량의 1/3 이상이 중앙선을 넘었는지
        if distance_to_center < vehicle_front_third:
            # 중앙선 침범!
            return {
                'track_id': track_id,
                'violation_type': ViolationType.CENTER_LINE_VIOLATION,
                'frame_idx': frame_idx,
                'bbox': bbox,
                'confidence': 0.95,
                'metadata': {
                    'center_line_x': center_line_x,
                    'vehicle_center_x': vehicle_center_x,
                    'distance_to_center': distance_to_center,
                    'vehicle_width': vehicle_width,
                    'intrusion_ratio': (vehicle_front_third - distance_to_center) / vehicle_width
                }
            }

        return None

    def _check_double_lane_change(self,
                                  track_id: int,
                                  frame_idx: int,
                                  bbox: List[float]) -> Optional[Dict]:
        """
        2개 차로 연속변경 체크 (Type 4)

        조건: 3초 이내 2번 차선 변경
        """
        state = self.vehicle_states[track_id]
        history = state['lane_change_history']
        
        if len(history) < 2:
            return None
        
        # 최근 2개 차선 변경
        recent_changes = history[-2:]
        
        frame1, from1, to1 = recent_changes[0]
        frame2, from2, to2 = recent_changes[1]
        
        # 시간 차이
        time_diff = (frame2 - frame1) / self.fps
        
        if time_diff <= self.lane_change_window:
            # 위반!
            return {
                'track_id': track_id,
                'violation_type': ViolationType.DOUBLE_LANE_CHANGE,
                'frame_idx': frame_idx,
                'bbox': bbox,
                'confidence': 0.95,
                'metadata': {
                    'first_change': {'frame': frame1, 'from': from1, 'to': to1},
                    'second_change': {'frame': frame2, 'from': from2, 'to': to2},
                    'time_diff': time_diff
                }
            }
        
        return None
    
    def _check_simultaneous_lane_change(self,
                                       frame_idx: int,
                                       tracks: List[Track]) -> List[Dict]:
        """
        동시 차로변경 체크 (Type 2)

        조건:
        - 4초 이내 2대 이상이 같은 차선으로 변경
        - 두 차량 간 거리가 한 차량 길이 이내 (가까움)
        """
        violations = []
        current_time = frame_idx / self.fps

        # 최근 4초 이내 이벤트만
        recent_events = [
            e for e in self.lane_change_events
            if current_time - e['time'] <= self.simultaneous_window
        ]

        if len(recent_events) < 2:
            return violations

        # 같은 목적 차선으로 변경한 이벤트 그룹화
        lane_groups: Dict[int, List[Dict]] = {}

        for event in recent_events:
            to_lane = event['to_lane']
            if to_lane not in lane_groups:
                lane_groups[to_lane] = []
            lane_groups[to_lane].append(event)

        # 2대 이상이 같은 차선으로
        for to_lane, events in lane_groups.items():
            if len(events) >= 2:
                # 차량 간 거리 체크
                # 같은 차선으로 변경한 차량들 간의 거리 확인
                violating_pairs = []

                for i in range(len(events)):
                    for j in range(i+1, len(events)):
                        event1 = events[i]
                        event2 = events[j]

                        # 두 차량의 bbox 가져오기
                        track1_bbox = None
                        track2_bbox = None

                        for track in tracks:
                            if track.track_id == event1['track_id']:
                                track1_bbox = track.bbox
                            if track.track_id == event2['track_id']:
                                track2_bbox = track.bbox

                        if track1_bbox is None or track2_bbox is None:
                            continue

                        # 두 차량 간 거리 계산
                        distance = self._compute_vehicle_distance(track1_bbox, track2_bbox)

                        # 차량 평균 길이 계산
                        vehicle1_length = abs(track1_bbox[3] - track1_bbox[1])  # height as length
                        vehicle2_length = abs(track2_bbox[3] - track2_bbox[1])
                        avg_vehicle_length = (vehicle1_length + vehicle2_length) / 2

                        # 거리가 한 차량 길이 이내인지 확인
                        if distance <= avg_vehicle_length:
                            violating_pairs.append((event1, event2, distance))

                # 위반 발생한 차량들에 대해 기록
                violating_track_ids = set()
                for event1, event2, distance in violating_pairs:
                    violating_track_ids.add(event1['track_id'])
                    violating_track_ids.add(event2['track_id'])

                for track_id in violating_track_ids:
                    # 해당 track 찾기
                    track_bbox = None
                    for track in tracks:
                        if track.track_id == track_id:
                            track_bbox = track.bbox
                            break

                    if track_bbox is None:
                        continue

                    violation = {
                        'track_id': track_id,
                        'violation_type': ViolationType.SIMULTANEOUS_LANE_CHANGE,
                        'frame_idx': frame_idx,
                        'bbox': track_bbox,
                        'confidence': 0.90,
                        'metadata': {
                            'to_lane': to_lane,
                            'total_vehicles': len(violating_track_ids),
                            'events': [e for e in events if e['track_id'] in violating_track_ids]
                        }
                    }
                    violations.append(violation)

                if violations:
                    print(f"🚨 동시 차로변경 위반!")
                    print(f"  - Lane {to_lane}로 {len(violating_track_ids)}대 진입 (거리 조건 충족)")

        return violations

    def _compute_vehicle_distance(self, bbox1: List[float], bbox2: List[float]) -> float:
        """
        두 차량 간 거리 계산 (중심점 간 유클리드 거리)

        Args:
            bbox1: 첫 번째 차량 bbox [x1, y1, x2, y2]
            bbox2: 두 번째 차량 bbox [x1, y1, x2, y2]

        Returns:
            distance: 중심점 간 거리 (픽셀)
        """
        # 각 bbox의 중심점
        center1 = compute_bbox_bottom_center(bbox1)
        center2 = compute_bbox_bottom_center(bbox2)

        # 유클리드 거리
        distance = ((center1[0] - center2[0])**2 + (center1[1] - center2[1])**2)**0.5

        return distance
    
    def _check_stopline_violation(self,
                                  tracks: List[Track],
                                  stoplines: List[Dict],
                                  frame_idx: int) -> List[Dict]:
        """
        정지선 침범 체크 (Type 6)

        Args:
            tracks: 활성 추적 리스트
            stoplines: 검출된 정지선 리스트
            frame_idx: 현재 프레임

        Returns:
            violations: 위반 리스트
        """
        violations = []

        if len(stoplines) == 0:
            return violations

        for track in tracks:
            track_id = track.track_id
            bbox = track.bbox

            # 정지선과의 overlap 확인 (정지 여부 무관)
            for stopline in stoplines:
                stopline_bbox = stopline['bbox']
                overlap = bbox_overlap_ratio(bbox, stopline_bbox)

                if overlap >= self.stopline_overlap_threshold:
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

                    print(f"🚨 정지선 침범 위반!")
                    print(f"  - Track ID: {track_id}")
                    print(f"  - Frame: {frame_idx}")
                    print(f"  - Overlap: {overlap:.2%}")

                    break  # 하나의 정지선만 체크 (같은 프레임에서)

        return violations

    def _cleanup_old_events(self, current_time: float):
        """오래된 차선 변경 이벤트 정리"""
        self.lane_change_events = [
            e for e in self.lane_change_events
            if current_time - e['time'] <= self.simultaneous_window * 2
        ]

    def reset(self):
        """상태 초기화"""
        self.vehicle_states.clear()
        self.lane_change_events.clear()

    def get_status(self) -> Dict:
        """현재 상태 반환"""
        return {
            'active_vehicles': len(self.vehicle_states),
            'recent_lane_changes': len(self.lane_change_events)
        }


