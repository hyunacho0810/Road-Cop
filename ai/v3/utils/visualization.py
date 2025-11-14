"""
시각화 유틸리티
"""
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional


class Visualizer:
    """
    결과 시각화
    """
    
    def __init__(self):
        """초기화"""
        # 색상 정의 (BGR)
        self.colors = {
            'vehicle': (0, 255, 0),      # 녹색
            'crosswalk': (255, 0, 0),    # 파란색
            'violation': (0, 0, 255),    # 빨강
            'lane': (255, 255, 0),       # 하늘색
            'text': (255, 255, 255),     # 흰색
            'track_id': (0, 255, 255)    # 노랑
        }
        
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 0.6
        self.thickness = 2
    
    def draw_detections(self,
                       frame: np.ndarray,
                       vehicles: List[Dict],
                       crosswalks: List[Dict]) -> np.ndarray:
        """
        검출 결과 그리기
        
        Args:
            frame: 입력 프레임
            vehicles: 차량 검출 결과
            crosswalks: 횡단보도 검출 결과
        
        Returns:
            vis_frame: 시각화된 프레임
        """
        vis = frame.copy()
        
        # 차량 bbox
        for vehicle in vehicles:
            bbox = vehicle['bbox']
            conf = vehicle['conf']
            vclass = vehicle['class']
            
            x1, y1, x2, y2 = [int(v) for v in bbox]
            
            cv2.rectangle(vis, (x1, y1), (x2, y2), self.colors['vehicle'], 2)
            
            label = f"{vclass} {conf:.2f}"
            cv2.putText(vis, label, (x1, y1 - 5),
                       self.font, self.font_scale, self.colors['vehicle'], self.thickness)
        
        # 횡단보도 bbox
        for cw in crosswalks:
            bbox = cw['bbox']
            x1, y1, x2, y2 = [int(v) for v in bbox]
            
            cv2.rectangle(vis, (x1, y1), (x2, y2), self.colors['crosswalk'], 2)
            cv2.putText(vis, "Crosswalk", (x1, y1 - 5),
                       self.font, self.font_scale, self.colors['crosswalk'], self.thickness)
        
        return vis
    
    def draw_tracks(self,
                   frame: np.ndarray,
                   tracks: List[Dict],
                   show_trajectory: bool = True) -> np.ndarray:
        """
        추적 결과 그리기
        
        Args:
            frame: 입력 프레임
            tracks: 추적 결과
            show_trajectory: 궤적 표시 여부
        
        Returns:
            vis_frame: 시각화된 프레임
        """
        vis = frame.copy()
        
        for track in tracks:
            track_id = track['track_id']
            bbox = track['bbox']
            
            x1, y1, x2, y2 = [int(v) for v in bbox]
            
            # bbox
            cv2.rectangle(vis, (x1, y1), (x2, y2), self.colors['track_id'], 2)
            
            # Track ID
            label = f"ID:{track_id}"
            cv2.putText(vis, label, (x1, y1 - 5),
                       self.font, self.font_scale, self.colors['track_id'], self.thickness)
            
            # 궤적
            if show_trajectory and 'center_history' in track:
                history = track['center_history']
                if len(history) >= 2:
                    pts = np.array(history, dtype=np.int32)
                    cv2.polylines(vis, [pts], False, self.colors['track_id'], 2)
        
        return vis
    
    def draw_lanes(self,
                  frame: np.ndarray,
                  lanes: List[Dict]) -> np.ndarray:
        """
        차선 그리기

        Args:
            frame: 입력 프레임
            lanes: 차선 리스트
                [{'lane_id': 0, 'points': [(x,y), ...], 'lane_type': 'white_solid', ...}, ...]

        Returns:
            vis_frame: 시각화된 프레임
        """
        vis = frame.copy()

        for lane in lanes:
            points = lane['points']

            if len(points) < 2:
                continue

            pts = np.array(points, dtype=np.int32)

            # lane_type 기반 색상 결정
            lane_type = lane.get('lane_type', '')
            line_color = lane.get('line_color', '백색')  # 하위 호환
            line_type = lane.get('line_type', '실선')    # 하위 호환

            # 색상: 노란색(yellow) 차선은 노란색, 흰색(white) 차선은 하늘색
            if lane_type.startswith('yellow') or line_color == '황색':
                color = (0, 255, 255)  # 노란색 (BGR)
            else:
                color = (255, 255, 0)  # 하늘색 (BGR)

            # 두께: 실선(solid)은 굵게, 점선(dotted)은 얇게
            if 'solid' in lane_type or line_type == '실선':
                thickness = 3
            else:
                thickness = 2

            cv2.polylines(vis, [pts], False, color, thickness)

            # Lane ID (시작점에 표시)
            if len(points) > 0:
                x, y = points[0]
                cv2.putText(vis, f"L{lane['lane_id']}", (int(x), int(y)),
                           self.font, 0.5, color, 1)

        return vis
    
    def draw_violations(self,
                       frame: np.ndarray,
                       violations: List[Dict]) -> np.ndarray:
        """
        위반 표시
        
        Args:
            frame: 입력 프레임
            violations: 위반 리스트
        
        Returns:
            vis_frame: 시각화된 프레임
        """
        vis = frame.copy()
        
        for viol in violations:
            bbox = viol['bbox']
            vtype = viol['violation_type']
            
            x1, y1, x2, y2 = [int(v) for v in bbox]
            
            # 빨간 bbox
            cv2.rectangle(vis, (x1, y1), (x2, y2), self.colors['violation'], 3)
            
            # 위반 타입
            label = f"VIOLATION Type {int(vtype)}"
            
            # 배경
            (text_w, text_h), _ = cv2.getTextSize(label, self.font, self.font_scale, self.thickness)
            cv2.rectangle(vis, (x1, y1 - text_h - 10), (x1 + text_w, y1), 
                         self.colors['violation'], -1)
            
            # 텍스트
            cv2.putText(vis, label, (x1, y1 - 5),
                       self.font, self.font_scale, (255, 255, 255), self.thickness)
        
        return vis
    
    def draw_scene_info(self,
                       frame: np.ndarray,
                       scene_type: str,
                       intersection_zone: Optional[List[float]] = None) -> np.ndarray:
        """
        씬 정보 표시
        
        Args:
            frame: 입력 프레임
            scene_type: "intersection" or "normal_road"
            intersection_zone: 교차로 영역 (있으면)
        
        Returns:
            vis_frame: 시각화된 프레임
        """
        vis = frame.copy()
        
        # 씬 타입 텍스트
        text = f"Scene: {scene_type}"
        cv2.putText(vis, text, (10, 30),
                   self.font, 0.8, self.colors['text'], 2)
        
        # 교차로 영역 표시
        if intersection_zone is not None:
            x1, y1, x2, y2 = [int(v) for v in intersection_zone]
            
            # 반투명 오버레이
            overlay = vis.copy()
            cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 255, 255), -1)
            cv2.addWeighted(overlay, 0.2, vis, 0.8, 0, vis)
            
            # 테두리
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 255, 255), 2)
            cv2.putText(vis, "Intersection Zone", (x1, y1 - 5),
                       self.font, 0.6, (0, 255, 255), 2)
        
        return vis
    
    def draw_full_result(self,
                        frame: np.ndarray,
                        result: Dict) -> np.ndarray:
        """
        전체 결과 시각화
        
        Args:
            frame: 입력 프레임
            result: pipeline 결과
        
        Returns:
            vis_frame: 시각화된 프레임
        """
        vis = frame.copy()
        
        # 1. 씬 정보
        scene_type = result.get('scene_type', 'normal_road')
        intersection_zone = None
        
        if scene_type == "intersection":
            # 교차로 영역 (씬 분류기에서 가져와야 하지만, 여기서는 간단히)
            pass
        
        vis = self.draw_scene_info(vis, scene_type, intersection_zone)
        
        # 2. 추적
        tracks = result.get('tracks', [])
        if tracks:
            vis = self.draw_tracks(vis, tracks, show_trajectory=True)
        
        # 3. 차선
        lanes = result.get('lanes', [])
        if lanes:
            vis = self.draw_lanes(vis, lanes)
        
        # 4. 위반
        violations = result.get('violations', [])
        if violations:
            vis = self.draw_violations(vis, violations)
        
        # 5. 프레임 정보
        frame_idx = result.get('frame_idx', 0)
        cv2.putText(vis, f"Frame: {frame_idx}", (10, 60),
                   self.font, 0.6, self.colors['text'], 2)
        
        return vis


