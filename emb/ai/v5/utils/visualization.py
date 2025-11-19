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

    def __init__(self, font_path: Optional[str] = None):
        """초기화

        Args:
            font_path: 사용하지 않음 (하위 호환성 유지)
        """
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
    
    # draw_tracks 메서드 제거됨 (추적 결과 시각화 불필요)
    # draw_lanes 메서드 제거됨 (차선 시각화 불필요)
    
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

            x1, y1, x2, y2 = [int(v) for v in bbox]

            # 빨간 bbox만 표시 (위반 타입 텍스트 제거)
            cv2.rectangle(vis, (x1, y1), (x2, y2), self.colors['violation'], 3)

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

            # 반투명 오버레이 (연한 빨간색)
            overlay = vis.copy()
            cv2.rectangle(overlay, (x1, y1), (x2, y2), (128, 128, 255), -1)  # 연한 빨간색 (BGR)
            cv2.addWeighted(overlay, 0.35, vis, 0.65, 0, vis)

            # 테두리 (빨간색)
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(vis, "Intersection Zone", (x1, y1 - 5),
                       self.font, 0.6, (0, 0, 255), 2)
        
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

        # 2. 위반
        violations = result.get('violations', [])
        if violations:
            vis = self.draw_violations(vis, violations)

        # 3. 프레임 정보
        frame_idx = result.get('frame_idx', 0)
        cv2.putText(vis, f"Frame: {frame_idx}", (10, 60),
                   self.font, 0.6, self.colors['text'], 2)
        
        return vis


