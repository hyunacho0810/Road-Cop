"""
기하학 계산 유틸리티
"""
import numpy as np
from typing import List, Tuple, Optional
import math


def compute_bbox_center(bbox: List[float]) -> Tuple[float, float]:
    """
    바운딩 박스 중심점 계산
    
    Args:
        bbox: [x1, y1, x2, y2]
    
    Returns:
        (cx, cy): 중심점
    """
    x1, y1, x2, y2 = bbox
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2
    return (cx, cy)


def compute_bbox_bottom_center(bbox: List[float]) -> Tuple[float, float]:
    """
    바운딩 박스 하단 중심점 (차량 위치)
    
    Args:
        bbox: [x1, y1, x2, y2]
    
    Returns:
        (cx, cy): 하단 중심점
    """
    x1, y1, x2, y2 = bbox
    cx = (x1 + x2) / 2
    cy = y2  # 하단
    return (cx, cy)


def point_to_line_distance(point: Tuple[float, float], 
                          line: List[Tuple[float, float]]) -> float:
    """
    점과 차선(polyline) 사이의 최소 거리
    
    Args:
        point: (x, y)
        line: [(x1,y1), (x2,y2), ...]
    
    Returns:
        min_distance: 최소 거리 (픽셀)
    """
    if len(line) < 2:
        return float('inf')
    
    px, py = point
    min_dist = float('inf')
    
    for i in range(len(line) - 1):
        x1, y1 = line[i]
        x2, y2 = line[i + 1]
        
        # 선분과 점 사이 거리
        A = px - x1
        B = py - y1
        C = x2 - x1
        D = y2 - y1
        
        dot = A * C + B * D
        len_sq = C * C + D * D
        
        if len_sq == 0:
            dist = math.sqrt(A * A + B * B)
        else:
            param = dot / len_sq
            
            if param < 0:
                xx, yy = x1, y1
            elif param > 1:
                xx, yy = x2, y2
            else:
                xx = x1 + param * C
                yy = y1 + param * D
            
            dx = px - xx
            dy = py - yy
            dist = math.sqrt(dx * dx + dy * dy)
        
        min_dist = min(min_dist, dist)
    
    return min_dist


def compute_iou(bbox1: List[float], bbox2: List[float]) -> float:
    """
    두 바운딩 박스의 IoU 계산
    
    Args:
        bbox1, bbox2: [x1, y1, x2, y2]
    
    Returns:
        iou: IoU 값
    """
    x1_1, y1_1, x2_1, y2_1 = bbox1
    x1_2, y1_2, x2_2, y2_2 = bbox2
    
    # 교집합
    x1_i = max(x1_1, x1_2)
    y1_i = max(y1_1, y1_2)
    x2_i = min(x2_1, x2_2)
    y2_i = min(y2_1, y2_2)
    
    if x2_i < x1_i or y2_i < y1_i:
        return 0.0
    
    inter_area = (x2_i - x1_i) * (y2_i - y1_i)
    
    # 합집합
    area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
    area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
    union_area = area1 + area2 - inter_area
    
    iou = inter_area / union_area if union_area > 0 else 0.0
    
    return iou


def compute_overlap_ratio(bbox1: List[float], bbox2: List[float]) -> float:
    """
    bbox1이 bbox2와 겹치는 비율

    Args:
        bbox1: 대상 bbox [x1, y1, x2, y2]
        bbox2: 기준 bbox [x1, y1, x2, y2]

    Returns:
        ratio: bbox1 영역 대비 겹치는 비율
    """
    x1_1, y1_1, x2_1, y2_1 = bbox1
    x1_2, y1_2, x2_2, y2_2 = bbox2

    # 교집합
    x1_i = max(x1_1, x1_2)
    y1_i = max(y1_1, y1_2)
    x2_i = min(x2_1, x2_2)
    y2_i = min(y2_1, y2_2)

    if x2_i < x1_i or y2_i < y1_i:
        return 0.0

    inter_area = (x2_i - x1_i) * (y2_i - y1_i)
    area1 = (x2_1 - x1_1) * (y2_1 - y1_1)

    ratio = inter_area / area1 if area1 > 0 else 0.0

    return ratio


def bbox_overlap_ratio(bbox1: List[float], bbox2: List[float]) -> float:
    """
    bbox1이 bbox2와 겹치는 비율 (compute_overlap_ratio와 동일)

    정지선 침범 감지 등에서 사용하기 위한 별칭 함수

    Args:
        bbox1: 대상 bbox [x1, y1, x2, y2]
        bbox2: 기준 bbox [x1, y1, x2, y2]

    Returns:
        ratio: bbox1 영역 대비 겹치는 비율
    """
    return compute_overlap_ratio(bbox1, bbox2)


def compute_line_orientation(line: List[Tuple[float, float]]) -> float:
    """
    차선의 방향 각도 계산 (도)
    
    Args:
        line: [(x1,y1), (x2,y2), ...]
    
    Returns:
        angle: 각도 (0-180도)
    """
    if len(line) < 2:
        return 0.0
    
    # 시작점과 끝점으로 각도 계산
    x1, y1 = line[0]
    x2, y2 = line[-1]
    
    dx = x2 - x1
    dy = y2 - y1
    
    angle = math.atan2(dy, dx)
    angle_deg = math.degrees(angle)
    
    # 0-180도로 정규화
    angle_deg = angle_deg % 180
    
    return angle_deg


def is_perpendicular(angle1: float, angle2: float, 
                     threshold: Tuple[float, float] = (80, 100)) -> bool:
    """
    두 각도가 직교하는지 판단
    
    Args:
        angle1, angle2: 각도 (도)
        threshold: (min, max) 허용 범위
    
    Returns:
        is_perp: 직교 여부
    """
    diff = abs(angle1 - angle2)
    diff = min(diff, 180 - diff)  # 0-90도로 정규화
    
    return threshold[0] <= diff <= threshold[1]


def points_in_polygon(points: List[Tuple[float, float]], 
                     polygon: List[Tuple[float, float]]) -> List[bool]:
    """
    점들이 다각형 내부에 있는지 판단
    
    Args:
        points: [(x1,y1), (x2,y2), ...]
        polygon: [(x1,y1), (x2,y2), ...] (닫힌 다각형)
    
    Returns:
        inside: [True/False, ...]
    """
    from matplotlib.path import Path
    
    path = Path(polygon)
    inside = path.contains_points(points)
    
    return inside.tolist()


def expand_bbox(bbox: List[float], scale: float = 1.2) -> List[float]:
    """
    바운딩 박스 확대
    
    Args:
        bbox: [x1, y1, x2, y2]
        scale: 확대 비율
    
    Returns:
        expanded_bbox: [x1, y1, x2, y2]
    """
    x1, y1, x2, y2 = bbox
    
    cx, cy = compute_bbox_center(bbox)
    w = x2 - x1
    h = y2 - y1
    
    new_w = w * scale
    new_h = h * scale
    
    new_x1 = cx - new_w / 2
    new_y1 = cy - new_h / 2
    new_x2 = cx + new_w / 2
    new_y2 = cy + new_h / 2
    
    return [new_x1, new_y1, new_x2, new_y2]


def compute_velocity(history: List[Tuple[float, float]], 
                    fps: float = 15.0) -> Optional[Tuple[float, float]]:
    """
    위치 히스토리에서 속도 계산
    
    Args:
        history: [(x1,y1), (x2,y2), ...] (시간 순서)
        fps: 프레임 레이트
    
    Returns:
        (vx, vy): 속도 (픽셀/초) 또는 None
    """
    if len(history) < 2:
        return None
    
    # 최근 5개 포인트로 평균 속도 계산
    recent = history[-5:]
    
    if len(recent) < 2:
        return None
    
    dx = recent[-1][0] - recent[0][0]
    dy = recent[-1][1] - recent[0][1]
    dt = (len(recent) - 1) / fps  # 초
    
    if dt == 0:
        return None
    
    vx = dx / dt
    vy = dy / dt
    
    return (vx, vy)


def compute_speed(velocity: Optional[Tuple[float, float]]) -> float:
    """
    속도 벡터에서 스칼라 속도 계산
    
    Args:
        velocity: (vx, vy) 픽셀/초
    
    Returns:
        speed: 스칼라 속도 (픽셀/초)
    """
    if velocity is None:
        return 0.0
    
    vx, vy = velocity
    speed = math.sqrt(vx * vx + vy * vy)
    
    return speed


