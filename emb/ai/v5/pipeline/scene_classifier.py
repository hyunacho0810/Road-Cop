"""
씬 분류기: 횡단보도 검출을 통한 교차로/일반도로 판단
"""
from typing import List, Dict


class SceneClassifier:
    """
    씬 분류: 횡단보도 개수로 교차로 판단 (단순화 버전)
    """

    def __init__(self, min_crosswalks: int = 2):
        """
        Args:
            min_crosswalks: 교차로 판단 최소 횡단보도 개수
        """
        self.min_crosswalks = min_crosswalks

        self.current_scene = "normal_road"  # "intersection" or "normal_road"
        self.intersection_zone = None  # 교차로 영역 [x1, y1, x2, y2]
        self.crosswalk_groups = []  # 횡단보도 그룹 (호환성 유지)
    
    def classify(self, crosswalks: List[Dict]) -> str:
        """
        프레임에서 씬 분류 (단순화 버전)

        Args:
            crosswalks: 횡단보도 검출 결과
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.90}, ...]

        Returns:
            scene_type: "intersection" or "normal_road"
        """
        # 디버그: 횡단보도 개수 출력
        # print(f"[Scene] crosswalk count = {len(crosswalks)}")

        # 단순 로직: 횡단보도 2개 이상이면 교차로
        if len(crosswalks) >= self.min_crosswalks:
            self.current_scene = "intersection"
            # 모든 횡단보도를 포함하는 사각형 영역 계산
            self.intersection_zone = self._compute_simple_zone(crosswalks)
            # print(f"[Scene] → Intersection detected (횡단보도 {len(crosswalks)}개)")
            # print(f"[Scene] → Intersection zone: {self.intersection_zone}")
        else:
            self.current_scene = "normal_road"
            self.intersection_zone = None
            self.crosswalk_groups = []
            # print(f"[Scene] → Normal road (횡단보도 {len(crosswalks)}개)")

        return self.current_scene
    
    def _compute_simple_zone(self, crosswalks: List[Dict]) -> List[float]:
        """
        모든 횡단보도를 포함하는 단순 사각형 영역 계산

        Args:
            crosswalks: 횡단보도 리스트

        Returns:
            zone: [x1, y1, x2, y2] - 모든 횡단보도를 포함하는 사각형
        """
        if not crosswalks:
            return [0, 0, 0, 0]

        # 모든 횡단보도의 bbox에서 최소/최대 좌표 찾기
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


