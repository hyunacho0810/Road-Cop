"""
차량 탐지 모듈
YOLOv8n 기반 차량 객체 탐지
"""
import torch
from ultralytics import YOLO
import cv2
import numpy as np
from pathlib import Path


class VehicleDetector:
    def __init__(self, model_path='models/yolov8n.pt', conf_threshold=0.5):
        """
        Args:
            model_path: YOLOv8 모델 경로
            conf_threshold: 신뢰도 임계값
        """
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"🚗 차량 탐지기 초기화 중... (Device: {self.device})")
        
        # YOLOv8 모델 로드
        self.model = YOLO(model_path)
        self.model.to(self.device)
        self.conf_threshold = conf_threshold
        
        # 차량 관련 클래스 ID (COCO dataset 기준)
        # 2: car, 3: motorcycle, 5: bus, 7: truck
        self.vehicle_classes = [2, 3, 5, 7]
        
    def detect(self, frame):
        """
        프레임에서 차량 탐지
        
        Args:
            frame: OpenCV BGR 이미지
            
        Returns:
            list: 탐지된 차량 정보 리스트
                  [{'bbox': [x1,y1,x2,y2], 'conf': float, 'cls': int}, ...]
        """
        # YOLOv8 추론
        results = self.model(frame, verbose=False)[0]
        
        detections = []
        for box in results.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            
            # 차량 클래스이고 신뢰도가 임계값 이상인 경우만
            if cls in self.vehicle_classes and conf >= self.conf_threshold:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                detections.append({
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'conf': conf,
                    'cls': cls
                })
        
        return detections
    
    def detect_batch(self, frames):
        """배치 처리"""
        results = self.model(frames, verbose=False)
        batch_detections = []
        
        for result in results:
            detections = []
            for box in result.boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                
                if cls in self.vehicle_classes and conf >= self.conf_threshold:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    detections.append({
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'conf': conf,
                        'cls': cls
                    })
            batch_detections.append(detections)
        
        return batch_detections
    
    def visualize(self, frame, detections):
        """탐지 결과 시각화"""
        vis_frame = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            conf = det['conf']
            
            # 바운딩 박스 그리기
            cv2.rectangle(vis_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # 신뢰도 표시
            label = f"Vehicle {conf:.2f}"
            cv2.putText(vis_frame, label, (x1, y1-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return vis_frame


if __name__ == "__main__":
    # 테스트 코드
    detector = VehicleDetector()
    
    # 샘플 이미지로 테스트
    test_img = np.zeros((720, 1280, 3), dtype=np.uint8)
    detections = detector.detect(test_img)
    print(f"탐지된 차량 수: {len(detections)}")
