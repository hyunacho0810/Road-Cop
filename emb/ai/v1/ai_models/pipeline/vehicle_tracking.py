"""
차량 추적 모듈
ByteTrack 알고리즘 기반 차량 추적
"""
import numpy as np
from collections import defaultdict, deque
import cv2


class KalmanFilterTracker:
    """간단한 칼만 필터 기반 추적기"""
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
    def __init__(self, track_id, bbox, conf):
        self.track_id = track_id
        self.bbox = bbox  # [x1, y1, x2, y2]
        self.conf = conf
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


class VehicleTracker:
    """ByteTrack 스타일 차량 추적기"""
    def __init__(self, 
                 track_thresh=0.5,      # 추적 시작 임계값
                 match_thresh=0.7,       # 매칭 IoU 임계값
                 max_age=30):            # 최대 미탐지 프레임 수
        """
        Args:
            track_thresh: 추적 시작을 위한 최소 신뢰도
            match_thresh: 매칭을 위한 최소 IoU
            max_age: 이 프레임만큼 탐지 안되면 삭제
        """
        print("🎯 차량 추적기 초기화 중...")
        
        self.track_thresh = track_thresh
        self.match_thresh = match_thresh
        self.max_age = max_age
        
        self.tracks = []
        self.next_id = 1
        self.frame_count = 0
        
    @staticmethod
    def iou(box1, box2):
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
    
    def associate(self, detections):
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
                iou_matrix[t, d] = self.iou(track.bbox, det['bbox'])
        
        # 그리디 매칭 (간단한 버전)
        matched = []
        unmatched_tracks = list(range(len(self.tracks)))
        unmatched_dets = list(range(len(detections)))
        
        # IoU가 높은 순서로 매칭
        while iou_matrix.size > 0:
            # 최대 IoU 찾기
            max_iou = iou_matrix.max()
            
            if max_iou < self.match_thresh:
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
    
    def update(self, detections):
        """
        프레임 단위 업데이트
        
        Args:
            detections: [{'bbox': [x1,y1,x2,y2], 'conf': float, 'cls': int}, ...]
            
        Returns:
            active_tracks: 활성 트랙 리스트
        """
        self.frame_count += 1
        
        # 1. 기존 트랙 예측
        for track in self.tracks:
            track.predict()
        
        # 2. 높은 신뢰도 탐지만 필터링
        high_conf_dets = [d for d in detections if d['conf'] >= self.track_thresh]
        
        # 3. 매칭
        matched, unmatched_tracks, unmatched_dets = self.associate(high_conf_dets)
        
        # 4. 매칭된 트랙 업데이트
        for track_idx, det_idx in matched:
            self.tracks[track_idx].update(
                high_conf_dets[det_idx]['bbox'],
                high_conf_dets[det_idx]['conf']
            )
        
        # 5. 매칭 안된 트랙 처리
        for track_idx in unmatched_tracks:
            self.tracks[track_idx].mark_missed()
        
        # 6. 새로운 트랙 생성
        for det_idx in unmatched_dets:
            det = high_conf_dets[det_idx]
            new_track = Track(self.next_id, det['bbox'], det['conf'])
            self.tracks.append(new_track)
            self.next_id += 1
        
        # 7. 오래된 트랙 삭제
        self.tracks = [t for t in self.tracks 
                      if t.time_since_update <= self.max_age]
        
        # 8. 활성 트랙만 반환 (최근에 탐지된 것들)
        active_tracks = [t for t in self.tracks if t.time_since_update == 0]
        
        return active_tracks
    
    def get_all_tracks(self):
        """모든 트랙 반환 (미탐지 포함)"""
        return self.tracks
    
    def visualize(self, frame, tracks=None):
        """추적 결과 시각화"""
        if tracks is None:
            tracks = self.tracks
        
        vis_frame = frame.copy()
        
        for track in tracks:
            x1, y1, x2, y2 = [int(v) for v in track.bbox]
            
            # 색상 (ID에 따라 다르게)
            color = (
                (track.track_id * 50) % 255,
                (track.track_id * 100) % 255,
                (track.track_id * 150) % 255
            )
            
            # 바운딩 박스
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), color, 2)
            
            # ID 표시
            label = f"ID:{track.track_id}"
            cv2.putText(vis_frame, label, (x1, y1-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # 궤적 그리기
            if len(track.trajectory) > 1:
                points = np.array(track.trajectory, dtype=np.int32)
                cv2.polylines(vis_frame, [points], False, color, 2)
        
        # 프레임 정보
        info_text = f"Frame: {self.frame_count} | Tracks: {len(tracks)}"
        cv2.putText(vis_frame, info_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return vis_frame


if __name__ == "__main__":
    # 테스트 코드
    tracker = VehicleTracker()
    
    # 샘플 탐지 결과로 테스트
    sample_dets = [
        {'bbox': [100, 100, 200, 200], 'conf': 0.9, 'cls': 2},
        {'bbox': [300, 150, 400, 250], 'conf': 0.85, 'cls': 2}
    ]
    
    tracks = tracker.update(sample_dets)
    print(f"활성 트랙 수: {len(tracks)}")
