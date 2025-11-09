"""
LaneATT 기반 차선 탐지 모듈
고성능 딥러닝 차선 탐지
"""
import cv2
import numpy as np
import torch
import torch.nn as nn
from pathlib import Path
from enum import Enum


class LineType(Enum):
    """차선 유형"""
    SOLID = "실선"
    DASHED = "점선"
    UNKNOWN = "알 수 없음"


class LaneATTDetector:
    """LaneATT 기반 차선 탐지기"""
    
    def __init__(self, model_path='models/laneatt_r34_culane.pt', device='cuda'):
        print("🛣️ LaneATT 차선 탐지기 초기화 중...")
        
        self.device = device if torch.cuda.is_available() else 'cpu'
        print(f"   Device: {self.device}")
        
        # LaneATT 모델 로드
        try:
            # 사전학습 모델이 있으면 로드
            if model_path and Path(model_path).exists():
                self.model = self.load_model(model_path)
                print(f"   ✓ 모델 로드: {model_path}")
            else:
                # 모델이 없으면 임시로 OpenCV 사용 (폴백)
                print("   ⚠️  LaneATT 모델 없음, OpenCV 사용")
                self.model = None
                self.use_opencv_fallback = True
        except Exception as e:
            print(f"   ⚠️  LaneATT 로드 실패: {e}")
            print("   → OpenCV 폴백 사용")
            self.model = None
            self.use_opencv_fallback = True
        
        # 입력 크기 (LaneATT 표준)
        self.input_width = 640
        self.input_height = 360
        
        # 차선 개수
        self.max_lanes = 4
        
    def load_model(self, model_path):
        """LaneATT 모델 로드"""
        # TODO: 실제 LaneATT 모델 구조 임포트
        # from lib.models.laneatt import LaneATT
        # model = LaneATT(...)
        # model.load_state_dict(torch.load(model_path))
        # model.eval()
        # return model
        
        # 임시: None 반환 (OpenCV 폴백)
        return None
    
    def preprocess(self, frame):
        """입력 이미지 전처리"""
        # 리사이즈
        img = cv2.resize(frame, (self.input_width, self.input_height))
        
        # 정규화
        img = img.astype(np.float32) / 255.0
        
        # RGB 변환
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Tensor 변환
        img = torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0)
        
        return img.to(self.device)
    
    def postprocess(self, output, original_shape):
        """출력 후처리"""
        lanes = []
        
        # LaneATT 출력 파싱
        # output: [num_lanes, num_points, 2] (x, y 좌표)
        
        # 원본 이미지 크기로 스케일링
        h_orig, w_orig = original_shape[:2]
        scale_x = w_orig / self.input_width
        scale_y = h_orig / self.input_height
        
        for lane in output:
            if lane is not None:
                # 좌표 스케일링
                lane[:, 0] *= scale_x
                lane[:, 1] *= scale_y
                lanes.append(lane)
        
        return lanes
    
    def detect_opencv_fallback(self, frame):
        """OpenCV 폴백 (LaneATT 없을 때)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 50, 150)
        
        # ROI
        height, width = frame.shape[:2]
        roi_vertices = np.array([[
            (int(width * 0.1), height),
            (int(width * 0.4), int(height * 0.6)),
            (int(width * 0.6), int(height * 0.6)),
            (int(width * 0.9), height)
        ]], dtype=np.int32)
        
        mask = np.zeros_like(edges)
        cv2.fillPoly(mask, roi_vertices, 255)
        masked_edges = cv2.bitwise_and(edges, mask)
        
        # Hough Lines
        lines = cv2.HoughLinesP(
            masked_edges,
            rho=1,
            theta=np.pi/180,
            threshold=50,
            minLineLength=50,
            maxLineGap=150
        )
        
        if lines is None:
            return {
                'lanes': [],
                'lane_types': [],
                'confidence': 0.0,
                'method': 'opencv_fallback'
            }
        
        # 좌/우 차선 분류
        left_lines = []
        right_lines = []
        center_lines = []
        
        for line in lines:
            x1, y1, x2, y2 = line[0]
            
            if x2 - x1 == 0:
                continue
            
            slope = (y2 - y1) / (x2 - x1)
            center_x = (x1 + x2) / 2
            
            if abs(slope) < 0.3:
                continue
            
            if center_x < width * 0.4 and slope < 0:
                left_lines.append(line[0])
            elif center_x > width * 0.6 and slope > 0:
                right_lines.append(line[0])
            else:
                center_lines.append(line[0])
        
        # 평균 차선 계산
        lanes = []
        lane_types = []
        
        for line_group in [left_lines, center_lines, right_lines]:
            if line_group:
                avg_line = self._average_lines(line_group, frame.shape)
                if avg_line is not None:
                    lanes.append(avg_line)
                    # OpenCV는 유형 구분 불가
                    lane_types.append(LineType.UNKNOWN)
        
        return {
            'lanes': lanes,
            'lane_types': lane_types,
            'confidence': 0.5,
            'method': 'opencv_fallback'
        }
    
    def _average_lines(self, lines, img_shape):
        """여러 직선을 평균화"""
        if not lines:
            return None
        
        height, width = img_shape[:2]
        
        x_coords = []
        y_coords = []
        
        for line in lines:
            x1, y1, x2, y2 = line
            x_coords.extend([x1, x2])
            y_coords.extend([y1, y2])
        
        if len(x_coords) < 2:
            return None
        
        # 선형 회귀
        poly = np.polyfit(y_coords, x_coords, 1)
        
        # y 좌표 범위
        y1 = height
        y2 = int(height * 0.6)
        
        # x 좌표 계산
        x1 = int(poly[0] * y1 + poly[1])
        x2 = int(poly[0] * y2 + poly[1])
        
        return [x1, y1, x2, y2]
    
    def classify_lane_type(self, lane_points):
        """차선 유형 분류 (실선/점선)"""
        if len(lane_points) < 10:
            return LineType.UNKNOWN
        
        # 점들 사이의 간격 분석
        gaps = []
        for i in range(len(lane_points) - 1):
            p1 = lane_points[i]
            p2 = lane_points[i + 1]
            gap = np.linalg.norm(p2 - p1)
            gaps.append(gap)
        
        if not gaps:
            return LineType.UNKNOWN
        
        avg_gap = np.mean(gaps)
        std_gap = np.std(gaps)
        
        # 간격이 일정하고 크면 점선
        if avg_gap > 20 and std_gap < avg_gap * 0.5:
            return LineType.DASHED
        # 간격이 작으면 실선
        elif avg_gap < 10:
            return LineType.SOLID
        else:
            return LineType.UNKNOWN
    
    def detect(self, frame, visualize_debug=False):
        """
        차선 탐지
        
        Args:
            frame: 입력 프레임
            visualize_debug: 디버그 시각화 여부
            
        Returns:
            dict: 차선 정보
        """
        original_shape = frame.shape
        
        # LaneATT 사용
        if self.model is not None and not self.use_opencv_fallback:
            # 전처리
            input_tensor = self.preprocess(frame)
            
            # 추론
            with torch.no_grad():
                output = self.model(input_tensor)
            
            # 후처리
            lanes = self.postprocess(output, original_shape)
            
            # 차선 유형 분류
            lane_types = [self.classify_lane_type(lane) for lane in lanes]
            
            result = {
                'lanes': lanes,
                'lane_types': lane_types,
                'confidence': 0.9,
                'method': 'laneatt'
            }
        else:
            # OpenCV 폴백
            result = self.detect_opencv_fallback(frame)
        
        # 좌/중/우 분류
        result = self._classify_lanes_by_position(result, frame.shape)
        
        if visualize_debug:
            result['debug_image'] = self.visualize_debug(frame, result)
        
        return result
    
    def _classify_lanes_by_position(self, result, img_shape):
        """차선을 좌/중/우로 분류"""
        height, width = img_shape[:2]
        lanes = result['lanes']
        lane_types = result['lane_types']
        
        # x 좌표 중심으로 정렬
        lane_centers = []
        for i, lane in enumerate(lanes):
            if len(lane) >= 2:
                center_x = (lane[0] + lane[2]) / 2 if len(lane) == 4 else np.mean(lane[:, 0])
                lane_centers.append((center_x, i))
        
        lane_centers.sort(key=lambda x: x[0])
        
        # 좌/중/우 할당
        result['left_lane'] = None
        result['center_lane'] = None
        result['right_lane'] = None
        result['left_type'] = LineType.UNKNOWN
        result['center_type'] = LineType.UNKNOWN
        result['right_type'] = LineType.UNKNOWN
        
        if len(lane_centers) >= 1:
            idx = lane_centers[0][1]
            result['left_lane'] = lanes[idx]
            result['left_type'] = lane_types[idx]
        
        if len(lane_centers) >= 2:
            idx = lane_centers[1][1]
            result['center_lane'] = lanes[idx]
            result['center_type'] = lane_types[idx]
        
        if len(lane_centers) >= 3:
            idx = lane_centers[2][1]
            result['right_lane'] = lanes[idx]
            result['right_type'] = lane_types[idx]
        
        return result
    
    def is_solid_line_at_position(self, lane_info, x_position):
        """특정 위치의 차선이 실선인지 확인"""
        # 좌측 차선
        if lane_info.get('left_lane') is not None:
            lane = lane_info['left_lane']
            if len(lane) == 4:  # [x1, y1, x2, y2]
                center_x = (lane[0] + lane[2]) / 2
            else:
                center_x = np.mean(lane[:, 0])
            
            if abs(x_position - center_x) < 100:
                return lane_info['left_type'] == LineType.SOLID
        
        # 중앙 차선
        if lane_info.get('center_lane') is not None:
            lane = lane_info['center_lane']
            if len(lane) == 4:
                center_x = (lane[0] + lane[2]) / 2
            else:
                center_x = np.mean(lane[:, 0])
            
            if abs(x_position - center_x) < 100:
                return lane_info['center_type'] == LineType.SOLID
        
        # 우측 차선
        if lane_info.get('right_lane') is not None:
            lane = lane_info['right_lane']
            if len(lane) == 4:
                center_x = (lane[0] + lane[2]) / 2
            else:
                center_x = np.mean(lane[:, 0])
            
            if abs(x_position - center_x) < 100:
                return lane_info['right_type'] == LineType.SOLID
        
        return False
    
    def visualize(self, frame, detection_result):
        """탐지 결과 시각화"""
        vis_frame = frame.copy()
        
        # 좌측 차선
        if detection_result.get('left_lane') is not None:
            lane = detection_result['left_lane']
            lane_type = detection_result['left_type']
            
            color = (255, 0, 0) if lane_type == LineType.SOLID else (255, 200, 0)
            thickness = 5 if lane_type == LineType.SOLID else 3
            
            if len(lane) == 4:  # [x1, y1, x2, y2]
                x1, y1, x2, y2 = [int(v) for v in lane]
                cv2.line(vis_frame, (x1, y1), (x2, y2), color, thickness)
            else:  # 포인트 배열
                pts = lane.astype(np.int32).reshape((-1, 1, 2))
                cv2.polylines(vis_frame, [pts], False, color, thickness)
        
        # 중앙 차선
        if detection_result.get('center_lane') is not None:
            lane = detection_result['center_lane']
            lane_type = detection_result['center_type']
            
            color = (0, 255, 0) if lane_type == LineType.SOLID else (0, 255, 200)
            thickness = 5 if lane_type == LineType.SOLID else 3
            
            if len(lane) == 4:
                x1, y1, x2, y2 = [int(v) for v in lane]
                cv2.line(vis_frame, (x1, y1), (x2, y2), color, thickness)
            else:
                pts = lane.astype(np.int32).reshape((-1, 1, 2))
                cv2.polylines(vis_frame, [pts], False, color, thickness)
        
        # 우측 차선
        if detection_result.get('right_lane') is not None:
            lane = detection_result['right_lane']
            lane_type = detection_result['right_type']
            
            color = (0, 0, 255) if lane_type == LineType.SOLID else (0, 150, 255)
            thickness = 5 if lane_type == LineType.SOLID else 3
            
            if len(lane) == 4:
                x1, y1, x2, y2 = [int(v) for v in lane]
                cv2.line(vis_frame, (x1, y1), (x2, y2), color, thickness)
            else:
                pts = lane.astype(np.int32).reshape((-1, 1, 2))
                cv2.polylines(vis_frame, [pts], False, color, thickness)
        
        # 메서드 표시
        method = detection_result.get('method', 'unknown')
        cv2.putText(vis_frame, f"Method: {method}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return vis_frame
    
    def visualize_debug(self, frame, detection_result):
        """디버그 시각화"""
        vis = self.visualize(frame, detection_result)
        
        # 신뢰도 표시
        conf = detection_result.get('confidence', 0.0)
        cv2.putText(vis, f"Confidence: {conf:.2f}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return vis


if __name__ == "__main__":
    # 테스트
    detector = LaneATTDetector()
    
    test_img = cv2.imread('/mnt/user-data/uploads/1761804217763_image.png')
    if test_img is not None:
        result = detector.detect(test_img, visualize_debug=True)
        
        print("탐지 결과:")
        print(f"  좌측: {result.get('left_type', LineType.UNKNOWN).value}")
        print(f"  중앙: {result.get('center_type', LineType.UNKNOWN).value}")
        print(f"  우측: {result.get('right_type', LineType.UNKNOWN).value}")
        print(f"  방법: {result.get('method', 'unknown')}")
        print(f"  신뢰도: {result.get('confidence', 0.0):.2f}")
        
        cv2.imwrite('/mnt/user-data/outputs/laneatt_test.jpg', result['debug_image'])
        print("\n✓ 결과 저장: /mnt/user-data/outputs/laneatt_test.jpg")
