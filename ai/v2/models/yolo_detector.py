"""
YOLO 차량 + 횡단보도 검출 모듈
학습된 YOLOv8 모델을 사용하여 차량과 횡단보도를 동시에 검출
"""
import torch
from ultralytics import YOLO
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np


class YOLODetector:
    """
    YOLOv8 기반 차량 + 횡단보도 검출기
    
    학습된 모델은 다음을 검출:
    - 차량 (COCO 클래스: car, truck, bus, motorcycle 등)
    - 횡단보도 (추가 학습된 클래스: crosswalk)
    """
    
    def __init__(self, 
                 model_path: str,
                 device: str = 'cuda',
                 conf_threshold: float = 0.3,
                 iou_threshold: float = 0.5):
        """
        Args:
            model_path: 학습된 YOLO 모델 경로 (.pt)
            device: 'cuda' or 'cpu'
            conf_threshold: 신뢰도 임계값
            iou_threshold: NMS IoU 임계값
        """
        self.device = device
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        
        # 모델 로드
        model_path = Path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {model_path}")
        
        print(f"🚗 YOLO 모델 로드 중: {model_path}")
        self.model = YOLO(str(model_path))
        self.model.to(device)
        
        # 차량 관련 클래스 ID (COCO dataset 기준)
        self.vehicle_class_ids = {
            2: 'car',
            3: 'motorcycle', 
            5: 'bus',
            7: 'truck'
        }
        
        # 횡단보도 클래스 (학습 시 추가된 클래스)
        # 실제 클래스 ID는 학습 시 data.yaml에 정의된 값 확인 필요
        self.crosswalk_class_id = 80  # 예: COCO 80개 + 추가 1개
        
        print(f"✓ YOLO 초기화 완료")
        print(f"  - Device: {device}")
        print(f"  - Conf threshold: {conf_threshold}")
        print(f"  - Vehicle classes: {list(self.vehicle_class_ids.values())}")
    
    def detect(self, frame: np.ndarray) -> Tuple[List[Dict], List[Dict]]:
        """
        프레임에서 차량과 횡단보도 검출
        
        Args:
            frame: BGR 이미지 (H, W, 3)
        
        Returns:
            vehicles: 차량 검출 결과 리스트
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.95, 'class': 'car'}, ...]
            crosswalks: 횡단보도 검출 결과 리스트
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.90}, ...]
        """
        # YOLO 추론
        results = self.model(
            frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            verbose=False
        )[0]
        
        vehicles = []
        crosswalks = []
        
        if results.boxes is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            confidences = results.boxes.conf.cpu().numpy()
            class_ids = results.boxes.cls.cpu().numpy().astype(int)
            
            for box, conf, cls_id in zip(boxes, confidences, class_ids):
                x1, y1, x2, y2 = box
                
                # 차량 검출
                if cls_id in self.vehicle_class_ids:
                    vehicles.append({
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'conf': float(conf),
                        'class': self.vehicle_class_ids[cls_id],
                        'class_id': cls_id
                    })
                
                # 횡단보도 검출
                elif cls_id == self.crosswalk_class_id:
                    crosswalks.append({
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'conf': float(conf)
                    })
        
        return vehicles, crosswalks
    
    def set_confidence_threshold(self, threshold: float):
        """신뢰도 임계값 변경"""
        self.conf_threshold = threshold
    
    def get_model_info(self) -> Dict:
        """모델 정보 반환"""
        return {
            'device': self.device,
            'conf_threshold': self.conf_threshold,
            'iou_threshold': self.iou_threshold,
            'vehicle_classes': list(self.vehicle_class_ids.values()),
            'crosswalk_class_id': self.crosswalk_class_id
        }


if __name__ == "__main__":
    # 테스트 코드
    import cv2
    
    # 더미 모델 경로 (실제 사용 시 수정)
    model_path = "checkpoints/yolo_crosswalk/best.pt"
    
    # 검출기 초기화
    detector = YOLODetector(
        model_path=model_path,
        device='cuda',
        conf_threshold=0.3
    )
    
    # 테스트 이미지 생성
    test_frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    
    # 검출 실행
    vehicles, crosswalks = detector.detect(test_frame)
    
    print(f"\n검출 결과:")
    print(f"  차량: {len(vehicles)}대")
    print(f"  횡단보도: {len(crosswalks)}개")
    
    if vehicles:
        print(f"\n첫 번째 차량:")
        print(f"  {vehicles[0]}")