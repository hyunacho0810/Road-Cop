"""
개선된 비정상 주행 감지 모듈
- 실선/점선 혼합 처리
- 동시 차로변경: 좌우 차량이 같은 차선으로 진입
- 2개 차로 연속 변경: 1→3차선 직접 이동
- 안전거리: 속도-15 공식
"""
import cv2
import numpy as np
from collections import defaultdict, deque
from enum import Enum
from emb.mqtt.mqtt_client import MQTTClient
import time
import uuid
from datetime import datetime
from typing import Optional

class ViolationType(Enum):
    """위반 유형"""
    NO_TURN_SIGNAL = "방향지시등 불이행"
    SOLID_LINE_CHANGE = "실선구간 차선변경"
    DOUBLE_LANE_CHANGE = "2개 차로 연속 변경"  # 1→3차선
    SIMULTANEOUS_LANE_CHANGE = "동시 차로변경"  # 좌우 차량이 동시에 같은 차선으로
    LANE_STRADDLING = "차선 물기"
    CONGESTION_LANE_CHANGE = "정체구간 차선변경"
    UNSAFE_DISTANCE = "안전거리 미확보"  # 속도-15


class ImprovedAbnormalDetector:
    """개선된 비정상 주행 탐지기"""
    
    def __init__(self, frame_width=1280, frame_height=720, fps=15, mqtt_client: Optional[MQTTClient]=None, site_id:str="siteA", camera_id: str="cam01"):
        print("🚨 개선된 비정상 주행 탐지기 초기화 중...")
        
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.fps = fps

        # MQTT 
        self.mqtt = mqtt_client
        self.site_id = site_id
        self.camera_id = camera_id
        
        # 차선 영역 정의 (3차선 도로)
        self.num_lanes = 3
        self.lane_width = frame_width / self.num_lanes
        
        # 차량별 이력
        self.vehicle_history = defaultdict(lambda: {
            'lane_history': deque(maxlen=60),  # 4초 이력
            'position_history': deque(maxlen=60),
            'speed_history': deque(maxlen=10),
            'lane_change_frames': [],  # 차선 변경이 발생한 프레임들
            'last_lane_change_frame': -100,
            'violations': []
        })
        
        self.frame_count = 0
        
        # 임계값 (15fps 기준)
        self.DOUBLE_LANE_CHANGE_FRAMES = 30  # 2초 이내 (1→3차선)
        self.SIMULTANEOUS_WINDOW = 5  # 동시 판단 윈도우 (0.33초)
        self.CONGESTION_SPEED_THRESHOLD = 1.0
        self.LANE_STRADDLING_RATIO = 0.3
        
        # 안전거리: (속도 - 15) 미터 = (속도 - 15) * (픽셀/미터 변환)
        # 가정: 1미터 = 10픽셀 (카메라 설정에 따라 조정 필요)
        self.METERS_TO_PIXELS = 10
        
        # LaneATTDetector Lazy 캐시
        self._laneatt = None
    
    # LaneATTDetector를 필요 시에만 생성해서 매 프레임 재생성 방지
    def _get_laneatt(self):
        if self._laneatt is None:
            from emb.ai_models.lane_detector_laneatt import LaneATTDetector
            self._laneatt = LaneATTDetector()
        return self._laneatt
    
    # MQTT에 보낼 detected 페이로드 최소 메타데이터 생성
    def _build_event_meta(self, track_id: int, vtype: ViolationType, speed: float, confidence: Optional[float]=None):
        return {
            "schema_version": "v1",
            "event_id": f"{uuid.uuid4()}",
            "timestamp": datetime.now().isoformat(),
            "site_id": self.site_id,
            "camera_id": self.camera_id,
            "vehicle_id": track_id,
            "violation_type": vtype.name.lower(),  # 예: "double_lane_change"
            "confidence": confidence if confidence is not None else 0.9
        }

    def get_lane_number(self, x_position):
        """X 좌표로부터 차선 번호 (0: 왼쪽, 1: 중앙, 2: 오른쪽)"""
        lane = int(x_position / self.lane_width)
        return max(0, min(lane, self.num_lanes - 1))
    
    def calculate_speed(self, position_history):
        """속도 계산 (픽셀/프레임 → km/h 추정)"""
        if len(position_history) < 2:
            return 0
        
        # 최근 5프레임 평균
        recent = list(position_history)[-5:]
        total_dist = 0
        
        for i in range(1, len(recent)):
            x1, y1 = recent[i-1]
            x2, y2 = recent[i]
            dist = np.sqrt((x2-x1)**2 + (y2-y1)**2)
            total_dist += dist
        
        pixels_per_frame = total_dist / (len(recent) - 1) if len(recent) > 1 else 0
        
        # 픽셀/프레임 → km/h 변환 (가정)
        # 1픽셀 = 0.1미터, 15fps
        # pixels_per_frame * 0.1m * 15fps * 3.6 = km/h
        speed_kmh = pixels_per_frame * 0.1 * self.fps * 3.6
        
        return speed_kmh
    
    def calculate_safe_distance(self, speed_kmh):
        """
        안전거리 계산: (속도 - 15) 공식
        
        Args:
            speed_kmh: 속도 (km/h)
            
        Returns:
            safe_distance_pixels: 안전거리 (픽셀)
        """
        safe_distance_meters = max(0, speed_kmh - 15)
        safe_distance_pixels = safe_distance_meters * self.METERS_TO_PIXELS
        return safe_distance_pixels
    
    def check_unsafe_distance(self, track, other_tracks):
        """
        안전거리 미확보 여부 (속도-15 공식)
        
        Returns:
            (is_unsafe, other_id, distance, required_distance)
        """
        history = self.vehicle_history[track.track_id]
        speed = self.calculate_speed(history['position_history'])
        required_distance = self.calculate_safe_distance(speed)
        
        x1, y1, x2, y2 = track.bbox
        track_center = ((x1+x2)/2, (y1+y2)/2)
        
        for other in other_tracks:
            if other.track_id == track.track_id:
                continue
            
            ox1, oy1, ox2, oy2 = other.bbox
            other_center = ((ox1+ox2)/2, (oy1+oy2)/2)
            
            # 실제 거리
            distance = np.sqrt(
                (track_center[0] - other_center[0])**2 + 
                (track_center[1] - other_center[1])**2
            )
            
            # 안전거리 위반
            if distance < required_distance:
                return True, other.track_id, distance, required_distance
        
        return False, None, 0, 0
    
    def detect_double_lane_change(self, track_id, lane_history, frame_count):
        """
        2개 차로 연속 변경 감지 (1→3차선 또는 3→1차선)
        
        Returns:
            (is_violation, from_lane, to_lane)
        """
        if len(lane_history) < 10:
            return False, None, None
        
        recent = list(lane_history)[-30:]  # 최근 2초
        
        # 차선 변경 패턴 찾기
        changes = []
        for i in range(1, len(recent)):
            if recent[i] != recent[i-1]:
                changes.append((recent[i-1], recent[i], i))
        
        # 2개 이상의 차선 변경이 있는지 확인
        if len(changes) < 2:
            return False, None, None
        
        # 1→3 또는 3→1 직접 이동 체크
        for i in range(len(changes) - 1):
            from_lane1, to_lane1, frame1 = changes[i]
            from_lane2, to_lane2, frame2 = changes[i+1]
            
            # 시간차가 2초 이내
            if frame2 - frame1 <= self.DOUBLE_LANE_CHANGE_FRAMES:
                # 1→2→3 또는 3→2→1 패턴
                if abs(from_lane1 - to_lane2) >= 2:
                    return True, from_lane1, to_lane2
        
        return False, None, None
    
    def detect_simultaneous_lane_change(self, tracks, current_frame):
        """
        동시 차로변경 감지: 좌우의 차량이 동시에 같은 차선으로 진입
        
        Returns:
            [(track1_id, track2_id, target_lane), ...]
        """
        violations = []
        
        # 최근 프레임에서 차선 변경한 차량들
        recent_changers = []
        
        for track in tracks:
            history = self.vehicle_history[track.track_id]
            lane_history = list(history['lane_history'])
            
            if len(lane_history) >= 2:
                prev_lane = lane_history[-2]
                curr_lane = lane_history[-1]
                
                if prev_lane != curr_lane:
                    # 차선 변경 발생
                    recent_changers.append({
                        'track_id': track.track_id,
                        'from_lane': prev_lane,
                        'to_lane': curr_lane,
                        'frame': current_frame
                    })
        
        # 동시에 같은 차선으로 진입한 경우 찾기
        for i in range(len(recent_changers)):
            for j in range(i+1, len(recent_changers)):
                changer1 = recent_changers[i]
                changer2 = recent_changers[j]
                
                # 프레임 차이가 윈도우 이내
                frame_diff = abs(changer1['frame'] - changer2['frame'])
                if frame_diff <= self.SIMULTANEOUS_WINDOW:
                    # 같은 차선으로 진입
                    if changer1['to_lane'] == changer2['to_lane']:
                        # 서로 다른 방향에서 진입
                        if changer1['from_lane'] != changer2['from_lane']:
                            violations.append((
                                changer1['track_id'],
                                changer2['track_id'],
                                changer1['to_lane']
                            ))
        
        return violations
    
    def is_congestion(self, tracks):
        """정체 구간 여부"""
        if len(tracks) < 2:
            return False
        
        speeds = []
        for track in tracks:
            history = self.vehicle_history[track.track_id]
            speed = self.calculate_speed(history['position_history'])
            speeds.append(speed)
        
        avg_speed = np.mean(speeds)
        return avg_speed < self.CONGESTION_SPEED_THRESHOLD
    
    def is_straddling_lane(self, bbox, lane_info):
        """차선 물기 감지"""
        x1, y1, x2, y2 = bbox
        vehicle_center_x = (x1 + x2) / 2
        vehicle_width = x2 - x1
        
        for lane_name in ['left_lane', 'center_lane', 'right_lane']:
            lane = lane_info.get(lane_name)
            if lane is None:
                continue
            
            # 포인트 배열인 경우 처리
            if isinstance(lane, np.ndarray) and len(lane.shape) == 2:
                # 차량 중심 y 좌표에 가장 가까운 포인트 찾기
                vehicle_center_y = (y1 + y2) / 2
                distances = np.abs(lane[:, 1] - vehicle_center_y)
                closest_idx = np.argmin(distances)
                lane_x = lane[closest_idx, 0]
            else:
                # 직선 형식 [x1, y1, x2, y2]
                lx1, ly1, lx2, ly2 = lane
                # 차량 중심 y에서의 차선 x 계산
                vehicle_center_y = (y1 + y2) / 2
                if ly2 != ly1:
                    t = (vehicle_center_y - ly1) / (ly2 - ly1)
                    lane_x = lx1 + t * (lx2 - lx1)
                else:
                    lane_x = lx1
            
            # 차량이 차선을 걸치는지 확인
            if abs(vehicle_center_x - lane_x) < vehicle_width * 0.3:
                return True
    
        return False
    
    def detect(self, tracks, lane_info, frame_image=None):
        """
        비정상 주행 감지
        
        Args:
            tracks: 활성 트랙 리스트
            lane_info: 개선된 차선 탐지 결과 (실선/점선 정보 포함)
            frame_image: 현재 프레임 이미지 (선택)
            
        Returns:
            violations: 위반 정보 리스트
        """
        self.frame_count += 1
        violations = []
        
        # 정체 구간 여부
        is_congested = self.is_congestion(tracks)
        
        # 각 트랙 처리
        for track in tracks:
            track_id = track.track_id
            history = self.vehicle_history[track_id]
            
            # 현재 위치 및 차선
            center = track.get_bottom_center()
            current_lane = self.get_lane_number(center[0])
            
            # 이력 업데이트
            history['position_history'].append(center)
            history['lane_history'].append(current_lane)
            
            # 속도 계산
            speed = self.calculate_speed(history['position_history'])
            history['speed_history'].append(speed)
            
            # === 위반 1: 실선구간 차선변경 ===
            if len(history['lane_history']) >= 2:
                prev_lane = history['lane_history'][-2]
                
                if current_lane != prev_lane:
                    # 차선 변경 발생
                    history['lane_change_frames'].append(self.frame_count)
                    
                    # 실선 여부 체크 (LaneATT 차선 정보 사용)
                    detector = self._get_laneatt()
                    is_solid = detector.is_solid_line_at_position(lane_info, center[0])
                    
                    if is_solid:
                        violations.append({
                            'track_id': track_id,
                            'type': ViolationType.SOLID_LINE_CHANGE,
                            'frame': self.frame_count,
                            'bbox': track.bbox,
                            'description': f'실선 구간에서 차선 변경 (차로 {prev_lane}→{current_lane})',
                            'speed': speed
                        })

                        # MQTT: violation/detected 발행 제거 (S3 업로드 후 violation/uploaded만 발행)
                        # if self.mqtt and self.mqtt.is_connected:
                        #     meta = self._build_event_meta(
                        #         track_id, ViolationType.SOLID_LINE_CHANGE, speed,
                        #         confidence = history['speed_history'][-1] if history['speed_history'] else 0.9
                        #     )
                        #     self.mqtt.publish_detected(meta)
                    
                    # === 위반 2: 2개 차로 연속 변경 (1→3차선) ===
                    is_double, from_lane, to_lane = self.detect_double_lane_change(
                        track_id, history['lane_history'], self.frame_count
                    )
                    
                    if is_double:
                        violations.append({
                            'track_id': track_id,
                            'type': ViolationType.DOUBLE_LANE_CHANGE,
                            'frame': self.frame_count,
                            'bbox': track.bbox,
                            'description': f'2개 차로 연속 변경 ({from_lane}→{to_lane}차선)',
                            'speed': speed
                        })
                        # MQTT: violation/detected 발행 제거 (S3 업로드 후 violation/uploaded만 발행)
                        # if self.mqtt and self.mqtt.is_connected:
                        #     meta = self._build_event_meta(track_id, ViolationType.DOUBLE_LANE_CHANGE, speed)
                        #     self.mqtt.publish_detected(meta)
                    
                    # === 위반 4: 정체구간 차선변경 ===
                    if is_congested:
                        violations.append({
                            'track_id': track_id,
                            'type': ViolationType.CONGESTION_LANE_CHANGE,
                            'frame': self.frame_count,
                            'bbox': track.bbox,
                            'description': f'정체 구간 차선 변경 (평균 속도: {speed:.1f}km/h)',
                            'speed': speed
                        })
                        # MQTT: violation/detected 발행 제거 (S3 업로드 후 violation/uploaded만 발행)
                        # if self.mqtt and self.mqtt.is_connected:
                        #     meta = self._build_event_meta(track_id, ViolationType.CONGESTION_LANE_CHANGE, speed)
                        #     self.mqtt.publish_detected(meta)
            
            # === 위반 5: 안전거리 미확보 (속도-15) ===
            is_unsafe, other_id, distance, required = self.check_unsafe_distance(track, tracks)
            if is_unsafe and speed > 15:  # 속도가 15km/h 이상일 때만
                violations.append({
                    'track_id': track_id,
                    'type': ViolationType.UNSAFE_DISTANCE,
                    'frame': self.frame_count,
                    'bbox': track.bbox,
                    'description': f'안전거리 미확보 (속도: {speed:.0f}km/h, 필요거리: {required:.0f}m, 실제거리: {distance/self.METERS_TO_PIXELS:.0f}m)',
                    'speed': speed,
                    'other_vehicle_id': other_id
                })

                # MQTT: violation/detected 발행 제거 (S3 업로드 후 violation/uploaded만 발행)
                # if self.mqtt and self.mqtt.is_connected:
                #     meta = self._build_event_meta(track_id, ViolationType.UNSAFE_DISTANCE, speed)
                #     self.mqtt.publish_detected(meta)
            
            # === 위반 6: 차선 물기 ===
            if self.is_straddling_lane(track.bbox, lane_info):
                violations.append({
                    'track_id': track_id,
                    'type': ViolationType.LANE_STRADDLING,
                    'frame': self.frame_count,
                    'bbox': track.bbox,
                    'description': '차선을 걸치고 주행',
                    'speed': speed
                })
        
        # === 위반 3: 동시 차로변경 ===
        simultaneous_violations = self.detect_simultaneous_lane_change(tracks, self.frame_count)
        for track1_id, track2_id, target_lane in simultaneous_violations:
            # 두 차량 모두에게 위반 기록
            track1 = next((t for t in tracks if t.track_id == track1_id), None)
            track2 = next((t for t in tracks if t.track_id == track2_id), None)
            
            if track1 and track2:
                violations.append({
                    'track_id': track1_id,
                    'type': ViolationType.SIMULTANEOUS_LANE_CHANGE,
                    'frame': self.frame_count,
                    'bbox': track1.bbox,
                    'description': f'동시 차로변경 (차량 {track2_id}와 함께 {target_lane}차선 진입)',
                    'speed': self.calculate_speed(self.vehicle_history[track1_id]['position_history']),
                    'related_vehicle_id': track2_id
                })
        
        return violations
    
    def visualize(self, frame, violations):
        """위반 시각화"""
        vis_frame = frame.copy()
        
        # 차선 구분선
        for i in range(1, self.num_lanes):
            x = int(i * self.lane_width)
            cv2.line(vis_frame, (x, 0), (x, self.frame_height), 
                    (255, 255, 255), 2, cv2.LINE_AA)
        
        # 위반 표시
        for violation in violations:
            x1, y1, x2, y2 = [int(v) for v in violation['bbox']]
            
            # 위반 유형별 색상
            colors = {
                ViolationType.SOLID_LINE_CHANGE: (0, 0, 255),      # 빨강
                ViolationType.DOUBLE_LANE_CHANGE: (0, 165, 255),   # 주황
                ViolationType.SIMULTANEOUS_LANE_CHANGE: (255, 0, 255),  # 자홍
                ViolationType.LANE_STRADDLING: (0, 255, 255),      # 노랑
                ViolationType.CONGESTION_LANE_CHANGE: (128, 0, 128),  # 보라
                ViolationType.UNSAFE_DISTANCE: (0, 100, 255),      # 진한 주황
            }
            
            color = colors.get(violation['type'], (0, 0, 255))
            
            # 박스
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, 3)
            
            # 위반 유형
            label = f"{violation['type'].value}"
            cv2.putText(vis_frame, label, (x1, y1-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # 통계
        cv2.putText(vis_frame, f"Violations: {len(violations)}", 
                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        return vis_frame


if __name__ == "__main__":
    print("개선된 비정상 주행 탐지기 테스트 완료")
