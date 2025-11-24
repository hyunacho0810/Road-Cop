"""
씬 분류기: 횡단보도 검출을 통한 교차로/일반도로 판단
"""
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.cluster import KMeans
import math

from utils.geometry import compute_line_orientation, is_perpendicular


class SceneClassifier:
    """
    씬 분류: 횡단보도 유무 및 클러스터링으로 교차로 판단
    """
    
    def __init__(self,
                 min_crosswalks: int = 4,
                 parallel_threshold: float = 15.0,
                 perpendicular_threshold: Tuple[float, float] = (80, 100)):
        """
        Args:
            min_crosswalks: 교차로 판단 최소 횡단보도 개수
            parallel_threshold: 평행 판단 각도 차이 (도)
            perpendicular_threshold: 직교 판단 각도 범위 (도)
        """
        self.min_crosswalks = min_crosswalks
        self.parallel_threshold = parallel_threshold
        self.perpendicular_threshold = perpendicular_threshold
        
        self.current_scene = "normal_road"  # "intersection" or "normal_road"
        self.intersection_zone = None  # 교차로 영역 [x1, y1, x2, y2]
        self.crosswalk_groups = []  # 횡단보도 그룹
    
    def classify(self, crosswalks: List[Dict]) -> str:
        """
        프레임에서 씬 분류
        
        Args:
            crosswalks: 횡단보도 검출 결과
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.90}, ...]
        
        Returns:
            scene_type: "intersection" or "normal_road"
        """
        if len(crosswalks) < self.min_crosswalks:
            self.current_scene = "normal_road"
            self.intersection_zone = None
            self.crosswalk_groups = []
            return self.current_scene
        
        # 교차로 검출
        is_intersection = self._detect_intersection(crosswalks)
        
        if is_intersection:
            self.current_scene = "intersection"
            # 모든 횡단보도를 포함하는 영역 계산
            self.intersection_zone = self._compute_intersection_zone(crosswalks)
        else:
            self.current_scene = "normal_road"
            self.intersection_zone = None
            self.crosswalk_groups = []
        
        return self.current_scene
    
    def _detect_intersection(self, crosswalks: List[Dict]) -> bool:
        """
        교차로 검출: 횡단보도 방향 클러스터링

        조건:
        1. 횡단보도 2개: 서로 직교하면 교차로 (사거리)
        2. 횡단보도 3개 이상: 기존 로직 (클러스터링 + 평행/직교 검증)

        Args:
            crosswalks: 횡단보도 리스트

        Returns:
            is_intersection: 교차로 여부
        """
        if len(crosswalks) < 2:
            return False

        # 횡단보도 2개인 경우: 직교 여부만 확인
        if len(crosswalks) == 2:
            return self._check_two_crosswalks_intersection(crosswalks)

        # 횡단보도 3개 이상인 경우: 기존 클러스터링 로직
        if len(crosswalks) < 4:
            return False
        
        # 각 횡단보도의 방향 계산
        orientations = []
        for cw in crosswalks:
            bbox = cw['bbox']
            x1, y1, x2, y2 = bbox
            
            # bbox의 긴 쪽으로 방향 추정
            w = x2 - x1
            h = y2 - y1
            
            if w > h:
                # 수평 방향
                angle = 0.0
            else:
                # 수직 방향
                angle = 90.0
            
            orientations.append(angle)
        
        # K-means 클러스터링 (K=2)
        orientations_arr = np.array(orientations).reshape(-1, 1)
        
        try:
            kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
            labels = kmeans.fit_predict(orientations_arr)
            centers = kmeans.cluster_centers_.flatten()
        except:
            return False
        
        # 그룹별로 분리
        group0 = [orientations[i] for i in range(len(labels)) if labels[i] == 0]
        group1 = [orientations[i] for i in range(len(labels)) if labels[i] == 1]
        
        # 각 그룹이 최소 2개씩 있어야 함
        if len(group0) < 2 or len(group1) < 2:
            return False
        
        # 그룹 내부 평행성 체크
        for group in [group0, group1]:
            angles = np.array(group)
            mean_angle = np.mean(angles)
            diffs = np.abs(angles - mean_angle)
            
            if np.any(diffs > self.parallel_threshold):
                return False
        
        # 그룹 간 직교성 체크
        angle1 = centers[0]
        angle2 = centers[1]
        
        if not is_perpendicular(angle1, angle2, self.perpendicular_threshold):
            return False
        
        # 교차로로 판단
        self.crosswalk_groups = [group0, group1]
        return True

    def _check_two_crosswalks_intersection(self, crosswalks: List[Dict]) -> bool:
        """
        횡단보도 2개인 경우 교차로 판단: 직교 여부만 확인

        Args:
            crosswalks: 횡단보도 리스트 (길이 2)

        Returns:
            is_intersection: 교차로 여부 (직교 시 True)
        """
        if len(crosswalks) != 2:
            return False

        # 각 횡단보도의 방향 계산
        angles = []
        for cw in crosswalks:
            bbox = cw['bbox']
            x1, y1, x2, y2 = bbox

            # bbox의 긴 쪽으로 방향 추정
            w = x2 - x1
            h = y2 - y1

            if w > h:
                # 수평 방향
                angle = 0.0
            else:
                # 수직 방향
                angle = 90.0

            angles.append(angle)

        # 두 횡단보도가 직교하는지 확인
        angle1, angle2 = angles
        if is_perpendicular(angle1, angle2, self.perpendicular_threshold):
            # 교차로로 판단 (각각을 별도 그룹으로)
            self.crosswalk_groups = [[angle1], [angle2]]
            return True

        return False

    def _compute_intersection_zone(self, crosswalks: List[Dict]) -> List[float]:
        """
        모든 횡단보도를 포함하는 영역 계산
        
        Args:
            crosswalks: 횡단보도 리스트
        
        Returns:
            zone: [x1, y1, x2, y2]
        """
        all_x1 = [cw['bbox'][0] for cw in crosswalks]
        all_y1 = [cw['bbox'][1] for cw in crosswalks]
        all_x2 = [cw['bbox'][2] for cw in crosswalks]
        all_y2 = [cw['bbox'][3] for cw in crosswalks]
        
        x1 = min(all_x1)
        y1 = min(all_y1)
        x2 = max(all_x2)
        y2 = max(all_y2)
        
        return [x1, y1, x2, y2]
    
    def get_scene_info(self) -> Dict:
        """씬 정보 반환"""
        return {
            'scene_type': self.current_scene,
            'intersection_zone': self.intersection_zone,
            'crosswalk_groups': self.crosswalk_groups
        }


