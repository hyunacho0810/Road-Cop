"""
ByteTrack 기반 차량 추적 모듈
Kalman Filter를 사용한 위치 예측 및 추적
"""
import numpy as np
from collections import deque
from typing import List, Dict, Optional
import cv2


class KalmanFilterTracker:
    """Kalman Filter 기반 추적기"""
    def __init__(self):
        self.kf = cv2.KalmanFilter(8, 4)  # 8 state, 4 measurement

        # 상태 전이 행렬
        self.kf.transitionMatrix = np.eye(8, dtype=np.float32)
        self.kf.transitionMatrix[0, 4] = 1
        self.kf.transitionMatrix[1, 5] = 1
        self.kf.transitionMatrix[2, 6] = 1
        self.kf.transitionMatrix[3, 7] = 1

        # 측정 행렬
        self.kf.measurementMatrix = np.zeros((4, 8), dtype=np.float32)
        self.kf.measurementMatrix[0, 0] = 1
        self.kf.measurementMatrix[1, 1] = 1
        self.kf.measurementMatrix[2, 2] = 1
        self.kf.measurementMatrix[3, 3] = 1

        # 프로세스 노이즈
        self.kf.processNoiseCov = np.eye(8, dtype=np.float32) * 0.03

        # 측정 노이즈
        self.kf.measurementNoiseCov = np.eye(4, dtype=np.float32) * 0.1

    def init(self, bbox):
        """초기화"""
        x, y, w, h = bbox
        self.kf.statePost = np.array([x, y, w, h, 0, 0, 0, 0], dtype=np.float32)

    def predict(self):
        """예측"""
        pred = self.kf.predict()
        return pred[:4].flatten()

    def update(self, bbox):
        """업데이트"""
        x, y, w, h = bbox
        measurement = np.array([x, y, w, h], dtype=np.float32)
        self.kf.correct(measurement)
        return self.kf.statePost[:4].flatten()


class Track:
    """개별 추적 객체"""
    def __init__(self, track_id, bbox, conf, class_name="car"):
        self.track_id = track_id
        self.bbox = bbox  # [x1, y1, x2, y2]
        self.conf = conf
        self.class_name = class_name
        self.age = 0
        self.hits = 1
        self.time_since_update = 0

        # 칼만 필터 초기화
        self.kf = KalmanFilterTracker()
        cx = (bbox[0] + bbox[2]) / 2
        cy = (bbox[1] + bbox[3]) / 2
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        self.kf.init([cx, cy, w, h])

        # 궤적 기록 (최근 30프레임)
        self.trajectory = deque(maxlen=30)
        self.trajectory.append(self.get_center())

        # 차선 변경 감지용
        self.lane_history = deque(maxlen=10)

    def predict(self):
        """다음 위치 예측"""
        pred = self.kf.predict()
        cx, cy, w, h = pred

        # bbox 형태로 변환
        x1 = cx - w/2
        y1 = cy - h/2
        x2 = cx + w/2
        y2 = cy + h/2

        return [x1, y1, x2, y2]

    def update(self, bbox, conf):
        """위치 업데이트"""
        self.bbox = bbox
        self.conf = conf
        self.hits += 1
        self.time_since_update = 0

        # 칼만 필터 업데이트
        cx = (bbox[0] + bbox[2]) / 2
        cy = (bbox[1] + bbox[3]) / 2
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        self.kf.update([cx, cy, w, h])

        # 궤적 업데이트
        self.trajectory.append(self.get_center())

    def get_center(self):
        """중심점 반환"""
        cx = (self.bbox[0] + self.bbox[2]) / 2
        cy = (self.bbox[1] + self.bbox[3]) / 2
        return (int(cx), int(cy))

    def get_bottom_center(self):
        """하단 중심점 반환 (차량 위치로 사용)"""
        cx = (self.bbox[0] + self.bbox[2]) / 2
        cy = self.bbox[3]  # 하단 y 좌표
        return (int(cx), int(cy))

    def mark_missed(self):
        """미탐지 표시"""
        self.time_since_update += 1
        self.age += 1

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'track_id': self.track_id,
            'bbox': self.bbox,
            'confidence': self.conf,
            'class': self.class_name,
            'age': self.age,
            'hits': self.hits,
            'center': self.get_center(),
            'bottom_center': self.get_bottom_center()
        }


class SimpleTracker:
    """ByteTrack 스타일 차량 추적기"""
    def __init__(self,
                 iou_threshold: float = 0.3,
                 max_age: int = 30,
                 min_hits: int = 3):
        """
        Args:
            iou_threshold: 매칭을 위한 최소 IoU
            max_age: 이 프레임만큼 탐지 안되면 삭제
            min_hits: 확정 트랙으로 인정하기 위한 최소 hit 수
        """
        self.iou_threshold = iou_threshold
        self.max_age = max_age
        self.min_hits = min_hits

        self.tracks: List[Track] = []
        self.next_id = 1
        self.frame_count = 0

    @staticmethod
    def _calculate_iou(box1, box2):
        """IoU 계산"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2

        # 교집합 영역
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)

        if x2_i < x1_i or y2_i < y1_i:
            return 0.0

        inter_area = (x2_i - x1_i) * (y2_i - y1_i)

        # 합집합 영역
        box1_area = (x2_1 - x1_1) * (y2_1 - y1_1)
        box2_area = (x2_2 - x1_2) * (y2_2 - y1_2)
        union_area = box1_area + box2_area - inter_area

        return inter_area / union_area if union_area > 0 else 0.0

    def _associate(self, detections: List[Dict]):
        """
        탐지 결과와 기존 트랙 매칭

        Returns:
            matched: [(track_idx, det_idx), ...]
            unmatched_tracks: [track_idx, ...]
            unmatched_dets: [det_idx, ...]
        """
        if len(self.tracks) == 0:
            return [], [], list(range(len(detections)))

        if len(detections) == 0:
            return [], list(range(len(self.tracks))), []

        # IoU 매트릭스 계산
        iou_matrix = np.zeros((len(self.tracks), len(detections)))

        for t, track in enumerate(self.tracks):
            for d, det in enumerate(detections):
                iou_matrix[t, d] = self._calculate_iou(track.bbox, det['bbox'])

        # 그리디 매칭
        matched = []
        unmatched_tracks = list(range(len(self.tracks)))
        unmatched_dets = list(range(len(detections)))

        # IoU가 높은 순서로 매칭
        while iou_matrix.size > 0 and len(unmatched_tracks) > 0 and len(unmatched_dets) > 0:
            # 최대 IoU 찾기
            max_iou = iou_matrix.max()

            if max_iou < self.iou_threshold:
                break

            max_idx = np.unravel_index(iou_matrix.argmax(), iou_matrix.shape)
            track_idx, det_idx = max_idx

            matched.append((track_idx, det_idx))

            # 매칭된 것들 제거
            iou_matrix[track_idx, :] = 0
            iou_matrix[:, det_idx] = 0

        # 매칭 안된 것들 찾기
        matched_track_indices = [m[0] for m in matched]
        matched_det_indices = [m[1] for m in matched]

        unmatched_tracks = [i for i in range(len(self.tracks))
                           if i not in matched_track_indices]
        unmatched_dets = [i for i in range(len(detections))
                         if i not in matched_det_indices]

        return matched, unmatched_tracks, unmatched_dets

    def update(self, detections: List[Dict]) -> List[Track]:
        """
        프레임 단위 업데이트

        Args:
            detections: [{'bbox': [x1,y1,x2,y2], 'conf': float, 'class': str}, ...]

        Returns:
            active_tracks: 활성 트랙 리스트
        """
        self.frame_count += 1

        # 1. 기존 트랙 예측
        for track in self.tracks:
            track.predict()

        # 2. 매칭
        matched, unmatched_tracks, unmatched_dets = self._associate(detections)

        # 3. 매칭된 트랙 업데이트
        for track_idx, det_idx in matched:
            self.tracks[track_idx].update(
                detections[det_idx]['bbox'],
                detections[det_idx]['conf']
            )

        # 4. 매칭 안된 트랙 처리
        for track_idx in unmatched_tracks:
            self.tracks[track_idx].mark_missed()

        # 5. 새로운 트랙 생성
        for det_idx in unmatched_dets:
            det = detections[det_idx]
            new_track = Track(
                self.next_id,
                det['bbox'],
                det['conf'],
                det.get('class', 'car')
            )
            self.tracks.append(new_track)
            self.next_id += 1

        # 6. 오래된 트랙 삭제
        self.tracks = [t for t in self.tracks
                      if t.time_since_update <= self.max_age]

        # 7. 활성 트랙 반환 (최소 hits 조건 만족)
        # min_hits=1이면 모든 트랙, min_hits=3이면 3번 이상 탐지된 트랙만
        active_tracks = [t for t in self.tracks if t.hits >= self.min_hits]

        return active_tracks

    def get_all_tracks(self) -> List[Track]:
        """모든 트랙 반환 (미탐지 포함)"""
        return self.tracks

    def get_track_by_id(self, track_id: int) -> Optional[Track]:
        """Get track by ID"""
        for track in self.tracks:
            if track.track_id == track_id:
                return track
        return None

    def reset(self):
        """Reset tracker state"""
        self.tracks = []
        self.next_id = 1
        self.frame_count = 0


