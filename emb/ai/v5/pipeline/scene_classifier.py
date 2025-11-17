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
                 min_crosswalks: int = 2,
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
        # 디버그: 횡단보도 개수 및 각도 출력
        print(f"[Scene] crosswalk count = {len(crosswalks)}")
        for i, cw in enumerate(crosswalks):
            angle = self._compute_bbox_orientation(cw['bbox'])
            print(f"  #{i} bbox={cw['bbox']}, angle={angle:.1f}")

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
        1. 횡단보도 2개: 서로 직교하면 교차로
        2. 횡단보도 3개: 한 쌍(2개)과 직교인 하나(1개)가 있으면 교차로
        3. 횡단보도 4개: 2개의 쌍이 직교하면 교차로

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

        # 횡단보도 3개인 경우: 한 쌍과 직교인 하나
        if len(crosswalks) == 3:
            return self._check_three_crosswalks_intersection(crosswalks)

        # 횡단보도 4개 이상인 경우: 클러스터링 로직
        # 각 횡단보도의 방향 계산 (개선된 bbox 방식)
        orientations = []
        for cw in crosswalks:
            bbox = cw['bbox']
            angle = self._compute_bbox_orientation(bbox)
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

        print(f"[Scene] 4+ crosswalks clustering: group0={len(group0)} items, group1={len(group1)} items")
        print(f"[Scene]   group0 angles: {[f'{a:.1f}' for a in group0]}")
        print(f"[Scene]   group1 angles: {[f'{a:.1f}' for a in group1]}")

        # 각 그룹이 최소 2개씩 있어야 함 (2개의 쌍)
        if len(group0) < 2 or len(group1) < 2:
            print(f"[Scene] → Group size insufficient (need 2+ in each group)")
            return False

        # 그룹 내부 평행성 체크
        for gid, group in enumerate([group0, group1]):
            angles = np.array(group)
            mean_angle = np.mean(angles)
            diffs = np.abs(angles - mean_angle)

            if np.any(diffs > self.parallel_threshold):
                print(f"[Scene] → Group{gid} not parallel (max_diff={np.max(diffs):.1f})")
                return False

        # 그룹 간 직교성 체크
        angle1 = centers[0]
        angle2 = centers[1]
        group_angle_diff = abs(angle1 - angle2)
        print(f"[Scene] → Groups perpendicular check: center0={angle1:.1f}, center1={angle2:.1f}, diff={group_angle_diff:.1f}")

        if not is_perpendicular(angle1, angle2, self.perpendicular_threshold):
            print(f"[Scene] → Groups not perpendicular")
            return False

        # 교차로로 판단
        self.crosswalk_groups = [group0, group1]
        print(f"[Scene] → Intersection detected (4+ crosswalks)")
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

        # 각 횡단보도의 방향 계산 (개선된 bbox 방식)
        angles = []
        for cw in crosswalks:
            bbox = cw['bbox']
            angle = self._compute_bbox_orientation(bbox)
            angles.append(angle)

        # 두 횡단보도가 직교하는지 확인
        angle1, angle2 = angles
        # 디버그: 두 횡단보도 간 각도 차이 출력
        print(f"[Scene] two-crosswalk angle diff = {abs(angle1-angle2):.1f}")

        if is_perpendicular(angle1, angle2, self.perpendicular_threshold):
            # 교차로로 판단 (각각을 별도 그룹으로)
            self.crosswalk_groups = [[angle1], [angle2]]
            print(f"[Scene] → Intersection detected (perpendicular)")
            return True

        print(f"[Scene] → Not perpendicular, classified as normal_road")
        return False

    def _check_three_crosswalks_intersection(self, crosswalks: List[Dict]) -> bool:
        """
        횡단보도 3개인 경우 교차로 판단: 한 쌍(2개)과 직교인 하나(1개)

        Args:
            crosswalks: 횡단보도 리스트 (길이 3)

        Returns:
            is_intersection: 교차로 여부
        """
        if len(crosswalks) != 3:
            return False

        # 각 횡단보도의 방향 계산 (개선된 bbox 방식)
        angles = []
        for cw in crosswalks:
            bbox = cw['bbox']
            angle = self._compute_bbox_orientation(bbox)
            angles.append(angle)

        # 3개 중에서 평행한 2개를 찾고, 나머지 1개가 이들과 직교하는지 확인
        # 모든 조합 시도 (0-1 평행, 0-2 평행, 1-2 평행)
        for i in range(3):
            for j in range(i+1, 3):
                k = 3 - i - j  # 나머지 인덱스 (0,1,2 중 i,j가 아닌 것)

                angle1 = angles[i]
                angle2 = angles[j]
                angle3 = angles[k]

                # i와 j가 평행한지 확인
                angle_diff = abs(angle1 - angle2)
                print(f"[Scene] three-crosswalk checking: #{i},{j} parallel (diff={angle_diff:.1f}), #{k} perpendicular to them")

                if angle_diff <= self.parallel_threshold or angle_diff >= (180 - self.parallel_threshold):
                    # i와 j는 평행
                    # k가 i,j와 직교하는지 확인
                    perp_diff = abs(angle1 - angle3)
                    print(f"[Scene]   → #{i},{j} are parallel, checking #{k} perpendicular (diff={perp_diff:.1f})")

                    if is_perpendicular(angle1, angle3, self.perpendicular_threshold):
                        # 교차로로 판단
                        self.crosswalk_groups = [[angle1, angle2], [angle3]]
                        print(f"[Scene]   → Intersection detected")
                        return True

        print(f"[Scene] → No valid 3-crosswalk intersection pattern found")
        return False

    def _compute_bbox_orientation(self, bbox: List[float]) -> float:
        """
        bbox의 방향 계산 (개선된 방식: 실제 각도 계산)

        bbox의 긴 쪽 edge를 기준으로 방향을 계산합니다.
        대각선 횡단보도도 정확하게 처리됩니다.

        Args:
            bbox: [x1, y1, x2, y2]

        Returns:
            angle: 방향 각도 (도) - 0~180 범위로 정규화
        """
        x1, y1, x2, y2 = bbox

        # bbox의 폭과 높이
        w = x2 - x1
        h = y2 - y1

        # 긴 쪽 edge의 방향 계산
        if w > h:
            # 수평에 가까움 - 수평 edge 사용
            angle_rad = math.atan2(0, w)  # 수평 방향
            angle = math.degrees(angle_rad)
        else:
            # 수직에 가까움 - 수직 edge 사용
            angle_rad = math.atan2(h, 0)  # 수직 방향
            angle = math.degrees(angle_rad)

        # 0~180 범위로 정규화
        angle = angle % 180

        return angle

    def _compute_intersection_zone(self, crosswalks: List[Dict]) -> List[float]:
        """
        횡단보도를 포함하는 교차로 영역 계산 (개선된 버전)

        횡단보도들을 모두 포함하는 영역을 계산합니다.
        외곽 횡단보도의 바깥쪽 경계를 사용합니다.

        Args:
            crosswalks: 횡단보도 리스트

        Returns:
            zone: [x1, y1, x2, y2] - 횡단보도를 포함하는 교차로 영역
        """
        # 횡단보도들의 방향 판단
        horizontal_crosswalks = []
        vertical_crosswalks = []

        for cw in crosswalks:
            bbox = cw['bbox']
            x1, y1, x2, y2 = bbox
            w = x2 - x1
            h = y2 - y1

            if w > h:
                # 수평 횡단보도 (위/아래)
                horizontal_crosswalks.append(bbox)
            else:
                # 수직 횡단보도 (좌/우)
                vertical_crosswalks.append(bbox)

        # 교차로 영역 계산 (횡단보도 포함)
        # 수평 횡단보도의 바깥쪽 y 경계
        if len(horizontal_crosswalks) >= 2:
            # 가장 위쪽 횡단보도의 위 경계 (바깥쪽)
            top_crosswalk = min(horizontal_crosswalks, key=lambda b: b[1])
            y1 = top_crosswalk[1]  # y1 (위 경계)

            # 가장 아래쪽 횡단보도의 아래 경계 (바깥쪽)
            bottom_crosswalk = max(horizontal_crosswalks, key=lambda b: b[3])
            y2 = bottom_crosswalk[3]  # y2 (아래 경계)
        elif len(horizontal_crosswalks) == 1:
            # 횡단보도 1개만 있으면 그 전체 영역 포함
            bbox = horizontal_crosswalks[0]
            y1 = bbox[1]
            y2 = bbox[3]
        else:
            # 수평 횡단보도 없으면 전체 y 범위 사용
            all_y1 = [cw['bbox'][1] for cw in crosswalks]
            all_y2 = [cw['bbox'][3] for cw in crosswalks]
            y1 = min(all_y1)
            y2 = max(all_y2)

        # 수직 횡단보도의 바깥쪽 x 경계
        if len(vertical_crosswalks) >= 2:
            # 가장 왼쪽 횡단보도의 왼쪽 경계 (바깥쪽)
            left_crosswalk = min(vertical_crosswalks, key=lambda b: b[0])
            x1 = left_crosswalk[0]  # x1 (왼쪽 경계)

            # 가장 오른쪽 횡단보도의 오른쪽 경계 (바깥쪽)
            right_crosswalk = max(vertical_crosswalks, key=lambda b: b[2])
            x2 = right_crosswalk[2]  # x2 (오른쪽 경계)
        elif len(vertical_crosswalks) == 1:
            # 횡단보도 1개만 있으면 그 전체 영역 포함
            bbox = vertical_crosswalks[0]
            x1 = bbox[0]
            x2 = bbox[2]
        else:
            # 수직 횡단보도 없으면 전체 x 범위 사용
            all_x1 = [cw['bbox'][0] for cw in crosswalks]
            all_x2 = [cw['bbox'][2] for cw in crosswalks]
            x1 = min(all_x1)
            x2 = max(all_x2)

        # 유효성 검사: 영역이 역전되지 않도록
        if x2 < x1:
            x1, x2 = x2, x1
        if y2 < y1:
            y1, y2 = y2, y1

        return [x1, y1, x2, y2]
    
    def get_scene_info(self) -> Dict:
        """씬 정보 반환"""
        return {
            'scene_type': self.current_scene,
            'intersection_zone': self.intersection_zone,
            'crosswalk_groups': self.crosswalk_groups
        }


