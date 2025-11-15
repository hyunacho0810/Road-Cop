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
    YOLOv8 기반 차량 + 횡단보도 + 정지선 검출기 (듀얼 모델)

    두 개의 모델 사용:
    1. 차량 검출: COCO 사전학습 모델 (car, truck, bus, motorcycle)
    2. 횡단보도/정지선 검출: 커스텀 학습 모델 (crosswalk, stopline)
    """

    def __init__(self,
                 vehicle_model_path: str,
                 crosswalk_model_path: str,
                 device: str = 'cuda',
                 conf_threshold: float = 0.3,
                 iou_threshold: float = 0.5):
        """
        Args:
            vehicle_model_path: 차량 검출 YOLO 모델 경로 (.pt, .onnx)
            crosswalk_model_path: 횡단보도/정지선 검출 YOLO 모델 경로 (.pt, .onnx)
            device: 'cuda' or 'cpu'
            conf_threshold: 신뢰도 임계값
            iou_threshold: NMS IoU 임계값
        """
        self.device = device
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold

        # ========================================
        # 차량 검출 모델 로드 (COCO)
        # ========================================
        vehicle_model_path = Path(vehicle_model_path)
        if not vehicle_model_path.exists():
            raise FileNotFoundError(f"차량 모델 파일을 찾을 수 없습니다: {vehicle_model_path}")

        if vehicle_model_path.suffix == '.onnx':
            model_type = "ONNX"
        elif vehicle_model_path.suffix == '.engine':
            model_type = "TensorRT"
        else:
            model_type = "PyTorch"

        print(f"🚗 차량 검출 YOLO 모델 로드 중 ({model_type}): {vehicle_model_path}")
        self.vehicle_model = YOLO(str(vehicle_model_path), task='detect')

        # Only call .to(device) for PyTorch models
        if model_type == "PyTorch":
            self.vehicle_model.to(device)

        # COCO 데이터셋 차량 클래스 (class_id: name)
        self.vehicle_class_ids = {
            2: 'car',
            3: 'motorcycle',
            5: 'bus',
            7: 'truck'
        }

        print(f"✓ 차량 모델 초기화 완료")
        print(f"  - Vehicle classes (COCO): {list(self.vehicle_class_ids.values())}")

        # ========================================
        # 횡단보도/정지선 검출 모델 로드
        # ========================================
        crosswalk_model_path = Path(crosswalk_model_path)
        if not crosswalk_model_path.exists():
            raise FileNotFoundError(f"횡단보도 모델 파일을 찾을 수 없습니다: {crosswalk_model_path}")

        if crosswalk_model_path.suffix == '.onnx':
            model_type = "ONNX"
        elif crosswalk_model_path.suffix == '.engine':
            model_type = "TensorRT"
        else:
            model_type = "PyTorch"

        print(f"🚶 횡단보도/정지선 검출 YOLO 모델 로드 중 ({model_type}): {crosswalk_model_path}")
        self.crosswalk_model = YOLO(str(crosswalk_model_path), task='detect')

        # Only call .to(device) for PyTorch models
        if model_type == "PyTorch":
            self.crosswalk_model.to(device)

        # 횡단보도/정지선 클래스 (커스텀 모델)
        # 모델 구조: {0: 'car', 1: 'truck', 2: 'bus', 3: 'motorcycle', 4: 'crosswalk', 5: 'stopline'}
        self.crosswalk_class_id = 4  # crosswalk
        self.stopline_class_id = 5   # stopline

        print(f"✓ 횡단보도/정지선 모델 초기화 완료")
        print(f"  - Crosswalk class ID: {self.crosswalk_class_id}")
        print(f"  - Stopline class ID: {self.stopline_class_id}")

        print(f"\n✓ YOLO 듀얼 모델 초기화 완료")
        print(f"  - Device: {device}")
        print(f"  - Conf threshold: {conf_threshold}")
    
    def detect(self, frame: np.ndarray) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        프레임에서 차량, 횡단보도, 정지선 검출 (듀얼 모델)

        Args:
            frame: BGR 이미지 (H, W, 3)

        Returns:
            vehicles: 차량 검출 결과 리스트
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.95, 'class': 'car'}, ...]
            crosswalks: 횡단보도 검출 결과 리스트
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.90}, ...]
            stoplines: 정지선 검출 결과 리스트
                [{'bbox': [x1,y1,x2,y2], 'conf': 0.85}, ...]
        """
        vehicles = []
        crosswalks = []
        stoplines = []

        # ========================================
        # 1. 차량 검출 (COCO 모델)
        # ========================================
        vehicle_results = self.vehicle_model(
            frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            verbose=False
        )[0]

        if vehicle_results.boxes is not None:
            boxes = vehicle_results.boxes.xyxy.cpu().numpy()
            confidences = vehicle_results.boxes.conf.cpu().numpy()
            class_ids = vehicle_results.boxes.cls.cpu().numpy().astype(int)

            for box, conf, cls_id in zip(boxes, confidences, class_ids):
                # COCO 클래스 중 차량만 필터링
                if cls_id in self.vehicle_class_ids:
                    x1, y1, x2, y2 = box
                    vehicles.append({
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'conf': float(conf),
                        'class': self.vehicle_class_ids[cls_id],
                        'class_id': cls_id
                    })

        # ========================================
        # 2. 횡단보도/정지선 검출 (커스텀 모델)
        # ========================================
        crosswalk_results = self.crosswalk_model(
            frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            verbose=False
        )[0]

        if crosswalk_results.boxes is not None:
            boxes = crosswalk_results.boxes.xyxy.cpu().numpy()
            confidences = crosswalk_results.boxes.conf.cpu().numpy()
            class_ids = crosswalk_results.boxes.cls.cpu().numpy().astype(int)

            for box, conf, cls_id in zip(boxes, confidences, class_ids):
                x1, y1, x2, y2 = box

                # 횡단보도 검출
                if cls_id == self.crosswalk_class_id:
                    crosswalks.append({
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'conf': float(conf)
                    })

                # 정지선 검출
                elif cls_id == self.stopline_class_id:
                    stoplines.append({
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'conf': float(conf)
                    })

        return vehicles, crosswalks, stoplines
    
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
            'vehicle_class_ids': self.vehicle_class_ids,
            'crosswalk_class_id': self.crosswalk_class_id,
            'stopline_class_id': self.stopline_class_id,
            'model_type': 'dual_yolo'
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
    vehicles, crosswalks, stoplines = detector.detect(test_frame)

    print(f"\n검출 결과:")
    print(f"  차량: {len(vehicles)}대")
    print(f"  횡단보도: {len(crosswalks)}개")
    print(f"  정지선: {len(stoplines)}개")

    if vehicles:
        print(f"\n첫 번째 차량:")
        print(f"  {vehicles[0]}")