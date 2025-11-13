"""
YOLO 차량 + 횡단보도 + 정지선 검출 모듈
학습된 YOLOv8 모델을 사용하여 차량/횡단보도/정지선을 검출
"""
import torch
from ultralytics import YOLO
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np
from pathlib import Path


def _resolve_path(p: str):
    """
    경로 해석 규칙 (절대경로 우선):
      - 절대경로면 그대로 사용
      - 파일명만 오면: <프로젝트루트>/models/<파일>
      - models/ | checkpoints/ | config/ | test_data/ 로 시작하면: <프로젝트루트>/<해당경로>
      - 그 외: 현재 파일이 있는 디렉터리 기준으로 join

    중요: 여기서는 symlink를 굳이 따라가지 않기 위해 .resolve()를 쓰지 않는다.
    """
    from pathlib import Path
    path = Path(p)
    if path.is_absolute():
        return path

    root = Path(__file__).resolve().parents[1]  # .../emb/ai/v2

    # 파일명만
    if len(path.parts) == 1:
        return root / "models" / path

    # 루트 기준으로 신뢰하는 접두어들
    if path.parts and path.parts[0] in ("models", "checkpoints", "config", "test_data"):
        return root / path

    # 그 외는 현재 파일(models 디렉토리) 기준
    return Path(__file__).resolve().parent / path

    # emb/ai/v2 루트
    root = Path(__file__).resolve().parents[1]  # .../emb/ai/v2

    # 'models/', 'checkpoints/', 'config/', 'test_data/'로 시작하면 루트에 붙인다
    if path.parts and path.parts[0] in ("models", "checkpoints", "config", "test_data"):
        return (root / path).resolve()

    # 그 외엔 현재 파일(models 폴더) 기준으로
    return (Path(__file__).resolve().parent / path).resolve()


class YOLODetector:
    """
    YOLOv8 기반 차량 + 횡단보도 + 정지선 검출기

    학습된 모델은 다음을 검출:
    - 차량 (car, truck, bus, motorcycle)
    - 횡단보도 (crosswalk)
    - 정지선 (stopline)
    """

    def __init__(
        self,
        model_path: str,
        device: str = "cuda",
        conf_threshold: float = 0.3,
        iou_threshold: float = 0.5,
    ):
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

        # ✅ 파일 기준으로 경로 보정 (핵심 수정)
        model_path = _resolve_path(model_path)
        print(f"[DEBUG] model_path={model_path} exists={model_path.exists()} is_symlink={model_path.is_symlink()}");
        if not model_path.exists():
            raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {model_path}")

        print(f"🚗 YOLO 모델 로드 중: {model_path}")
        self.model = YOLO(str(model_path))
        try:
            self.model.to(device)
        except Exception:
            # CUDA 불가 환경 fallback
            self.model.to("cpu")
            self.device = "cpu"

        # 클래스 매핑 (yolov8n_crosswalk_stopline.pt 가정)
        # 0: car, 1: truck, 2: bus, 3: motorcycle, 4: crosswalk, 5: stopline
        self.vehicle_class_ids = {0: "car", 1: "truck", 2: "bus", 3: "motorcycle"}
        self.crosswalk_class_id = 4
        self.stopline_class_id = 5

        print("✓ YOLO 초기화 완료")
        print(f"  - Device: {self.device}")
        print(f"  - Conf threshold: {self.conf_threshold}")
        print(f"  - Vehicle classes: {list(self.vehicle_class_ids.values())}")
        print(f"  - Crosswalk class ID: {self.crosswalk_class_id}")
        print(f"  - Stopline class ID: {self.stopline_class_id}")

    def detect(self, frame: np.ndarray) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        프레임에서 차량, 횡단보도, 정지선 검출
        Args:
            frame: BGR 이미지 (H, W, 3)
        Returns:
            vehicles: [{'bbox':[x1,y1,x2,y2],'conf':..., 'class':'car','class_id':0}, ...]
            crosswalks: [{'bbox':..., 'conf':...}, ...]
            stoplines:  [{'bbox':..., 'conf':...}, ...]
        """
        results = self.model(
            frame, conf=self.conf_threshold, iou=self.iou_threshold, verbose=False
        )[0]

        vehicles: List[Dict] = []
        crosswalks: List[Dict] = []
        stoplines: List[Dict] = []

        if results.boxes is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            confidences = results.boxes.conf.cpu().numpy()
            class_ids = results.boxes.cls.cpu().numpy().astype(int)

            for box, conf, cls_id in zip(boxes, confidences, class_ids):
                x1, y1, x2, y2 = box

                if cls_id in self.vehicle_class_ids:
                    vehicles.append(
                        {
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "conf": float(conf),
                            "class": self.vehicle_class_ids[cls_id],
                            "class_id": int(cls_id),
                        }
                    )
                elif cls_id == self.crosswalk_class_id:
                    crosswalks.append(
                        {
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "conf": float(conf),
                        }
                    )
                elif cls_id == self.stopline_class_id:
                    stoplines.append(
                        {
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "conf": float(conf),
                        }
                    )

        return vehicles, crosswalks, stoplines

    def set_confidence_threshold(self, threshold: float):
        self.conf_threshold = threshold

    def get_model_info(self) -> Dict:
        return {
            "device": self.device,
            "conf_threshold": self.conf_threshold,
            "iou_threshold": self.iou_threshold,
            "vehicle_classes": list(self.vehicle_class_ids.values()),
            "crosswalk_class_id": self.crosswalk_class_id,
            "stopline_class_id": self.stopline_class_id,
        }


if __name__ == "__main__":
    # 간단 자가 테스트
    import numpy as np

    detector = YOLODetector(
        model_path="models/yolov8n_crosswalk_stopline.pt", device="cuda", conf_threshold=0.3
    )
    dummy = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    v, c, s = detector.detect(dummy)
    print(len(v), len(c), len(s))
