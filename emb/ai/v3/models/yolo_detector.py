"""
YOLO 차량 + 횡단보도/정지선 검출 모듈 (Optimized)
- TensorRT / ONNX / PyTorch 자동 감지
- YOLO 듀얼 모델 병렬 추론 (ThreadPoolExecutor)
- 횡단보도/정지선은 N프레임 캐싱(기본 3프레임)
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

from pathlib import Path
from typing import List, Dict, Tuple
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from ultralytics import YOLO


class YOLODetector:
    """
    YOLOv8 기반 차량 + 횡단보도 + 정지선 검출기 (듀얼 모델)
    - vehicle_model: COCO 차량 계열
    - crosswalk_model: crosswalk/stopline 커스텀
    """

    def __init__(
        self,
        vehicle_model_path: str,
        crosswalk_model_path: str,
        device: str = "cuda",
        conf_threshold: float = 0.3,
        iou_threshold: float = 0.5,
        crosswalk_every_n: int = 3,   # 기본 3프레임 간격
    ):
        self.device = device
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.crosswalk_every_n = max(1, int(crosswalk_every_n))

        # COCO 차량 클래스 ID 매핑
        self.vehicle_class_ids = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}

        # 내부 상태: 프레임 인덱스와 캐시
        self._frame_idx = 0
        self._cached_crosswalks: List[Dict] = []
        self._cached_stoplines: List[Dict] = []

        # 차량 모델 로드
        v_path = Path(vehicle_model_path)
        if not v_path.exists():
            raise FileNotFoundError(f"차량 모델 파일을 찾을 수 없습니다: {v_path}")

        v_type = self._infer_backend(v_path.suffix)
        print(f"🚗 차량 검출 YOLO 모델 로드 중 ({v_type}): {v_path}")
        self.vehicle_model = YOLO(str(v_path), task="detect")
        if v_type == "PyTorch":
            # TensorRT/ONNX는 .to() 불필요
            self.vehicle_model.to(self.device)
        print("✓ 차량 모델 초기화 완료")
        print(f"  - Vehicle classes: {list(self.vehicle_class_ids.values())}")

        # 횡단보도/정지선 모델 로드
        c_path = Path(crosswalk_model_path)
        if not c_path.exists():
            raise FileNotFoundError(f"횡단보도 모델 파일을 찾을 수 없습니다: {c_path}")

        c_type = self._infer_backend(c_path.suffix)
        print(f"🚶 횡단보도/정지선 YOLO 모델 로드 중 ({c_type}): {c_path}")
        self.crosswalk_model = YOLO(str(c_path), task="detect")
        if c_type == "PyTorch":
            self.crosswalk_model.to(self.device)

        # 클래스 ID (커스텀 학습 기준)
        self.crosswalk_class_id = 4
        self.stopline_class_id = 5

        print("✓ 횡단보도/정지선 모델 초기화 완료")
        print(f"  - Crosswalk class ID: {self.crosswalk_class_id}")
        print(f"  - Stopline class ID: {self.stopline_class_id}")
        print("\n✓ YOLO 듀얼 모델 초기화 완료")
        print(f"  - Device: {self.device}")
        print(f"  - Conf threshold: {self.conf_threshold}")
        print(f"  - Crosswalk every N frames: {self.crosswalk_every_n}")

    @staticmethod
    def _infer_backend(suffix: str) -> str:
        if suffix == ".engine":
            return "TensorRT"
        if suffix == ".onnx":
            return "ONNX"
        return "PyTorch"

    def detect(self, frame: np.ndarray) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Args:
            frame: BGR numpy array (H, W, 3)
        Returns:
            vehicles, crosswalks, stoplines
        """
        vehicles: List[Dict] = []
        crosswalks: List[Dict] = []
        stoplines: List[Dict] = []

        # 차량은 항상 실행
        run_crosswalk = (self._frame_idx % self.crosswalk_every_n == 0)

        if run_crosswalk:
            # 두 모델 병렬 실행
            with ThreadPoolExecutor(max_workers=2) as ex:
                fut_v = ex.submit(
                    self.vehicle_model, frame,
                    conf=self.conf_threshold, iou=self.iou_threshold, verbose=False
                )
                fut_c = ex.submit(
                    self.crosswalk_model, frame,
                    conf=self.conf_threshold, iou=self.iou_threshold, verbose=False
                )
                vehicle_results = fut_v.result()[0]
                crosswalk_results = fut_c.result()[0]
        else:
            # 차량만 실행, 횡단보도/정지선은 캐시 사용
            vehicle_results = self.vehicle_model(
                frame, conf=self.conf_threshold, iou=self.iou_threshold, verbose=False
            )[0]
            crosswalk_results = None

        # 차량 결과 파싱
        if vehicle_results.boxes is not None:
            boxes = vehicle_results.boxes.xyxy.cpu().numpy()
            confs = vehicle_results.boxes.conf.cpu().numpy()
            cls_ids = vehicle_results.boxes.cls.cpu().numpy().astype(int)
            for box, conf, cid in zip(boxes, confs, cls_ids):
                if cid in self.vehicle_class_ids:
                    x1, y1, x2, y2 = box
                    vehicles.append({
                        "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        "conf": float(conf),
                        "class": self.vehicle_class_ids[cid],
                        "class_id": cid,
                    })

        # 횡단보도/정지선 결과 파싱 또는 캐시
        if run_crosswalk:
            cw, sl = [], []
            if crosswalk_results is not None and crosswalk_results.boxes is not None:
                boxes = crosswalk_results.boxes.xyxy.cpu().numpy()
                confs = crosswalk_results.boxes.conf.cpu().numpy()
                cls_ids = crosswalk_results.boxes.cls.cpu().numpy().astype(int)
                for box, conf, cid in zip(boxes, confs, cls_ids):
                    x1, y1, x2, y2 = box
                    if cid == self.crosswalk_class_id:
                        cw.append({
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "conf": float(conf),
                        })
                    elif cid == self.stopline_class_id:
                        sl.append({
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "conf": float(conf),
                        })
            # 캐시 갱신
            self._cached_crosswalks = cw
            self._cached_stoplines = sl
            crosswalks, stoplines = cw, sl
        else:
            crosswalks = list(self._cached_crosswalks)
            stoplines = list(self._cached_stoplines)

        self._frame_idx += 1
        return vehicles, crosswalks, stoplines

    def set_confidence_threshold(self, threshold: float):
        self.conf_threshold = float(threshold)

    def get_model_info(self) -> Dict:
        return {
            "device": self.device,
            "conf_threshold": self.conf_threshold,
            "iou_threshold": self.iou_threshold,
            "vehicle_classes": list(self.vehicle_class_ids.values()),
            "crosswalk_class_id": self.crosswalk_class_id,
            "stopline_class_id": self.stopline_class_id,
            "crosswalk_every_n": self.crosswalk_every_n,
            "model_type": "dual_yolo",
        }


if __name__ == "__main__":
    # 간단 동작 테스트 (더미 프레임)
    import numpy as np
    dummy = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    # 경로는 실제 환경에 맞게 수정
    det = YOLODetector(
        vehicle_model_path="emb/ai/v3/checkpoints/car_detect/yolov8n.engine",
        crosswalk_model_path="emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.engine",
        device="cuda",
        conf_threshold=0.3,
        iou_threshold=0.5,
        crosswalk_every_n=3,
    )
    v, c, s = det.detect(dummy)
    print(f"vehicles={len(v)}, crosswalks={len(c)}, stoplines={len(s)}")
