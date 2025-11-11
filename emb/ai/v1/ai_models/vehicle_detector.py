"""
차량 탐지 모듈
YOLOv8n 기반 차량 객체 탐지
"""
from typing import List, Dict, Any, Sequence
import torch
from ultralytics import YOLO
import cv2
import numpy as np
from .base import BaseDetector


class VehicleDetector(BaseDetector):
    def __init__(
        self,
        model_path: str = "emb/ai_models/yolov8n.pt",
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45,
        use_half_if_cuda: bool = True,
    ):
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.conf_threshold = float(conf_threshold)
        self.iou_threshold = float(iou_threshold)
        self.use_half = bool(use_half_if_cuda and self.device.startswith("cuda"))

        print(
            f"VehicleDetector init (device={self.device}, "
            f"conf={self.conf_threshold}, iou={self.iou_threshold}, half={self.use_half})"
        )

        self.model = YOLO(model_path)
        try:
            self.model.fuse()
        except Exception:
            pass

        # 2: car, 3: motorcycle, 5: bus, 7: truck (COCO)
        self.vehicle_classes = {2, 3, 5, 7}

        # GPU warmup (optional)
        if self.device.startswith("cuda"):
            dummy = np.zeros((640, 640, 3), dtype=np.uint8)
            _ = self.model.predict(
                dummy,
                device=self.device,
                conf=self.conf_threshold,
                iou=self.iou_threshold,
                half=self.use_half,
                verbose=False,
            )

    def _to_records(self, res) -> List[Dict[str, Any]]:
        vehicles: List[Dict[str, Any]] = []
        if not hasattr(res, "boxes") or res.boxes is None or res.boxes.data is None:
            return vehicles

        boxes = res.boxes
        xyxy = getattr(boxes, "xyxy", None)
        cls = getattr(boxes, "cls", None)
        conf = getattr(boxes, "conf", None)
        if xyxy is None or cls is None or conf is None:
            return vehicles

        xyxy = xyxy.detach().cpu().numpy()
        cls = cls.detach().cpu().numpy().astype(int)
        conf = conf.detach().cpu().numpy()

        for (x1, y1, x2, y2), c, s in zip(xyxy, cls, conf):
            if c in self.vehicle_classes and s >= self.conf_threshold:
                vehicles.append(
                    {"bbox": [int(x1), int(y1), int(x2), int(y2)], "conf": float(s), "cls": int(c)}
                )
        return vehicles

    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Args:
            frame: BGR uint8 (H,W,3)
        Returns:
            {"vehicles": [{bbox:[x1,y1,x2,y2], conf:float, cls:int}, ...]}
        """
        res = self.model.predict(
            frame,
            device=self.device,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            half=self.use_half,
            verbose=False,
        )[0]
        return {"vehicles": self._to_records(res)}

    def detect_batch(self, frames: Sequence[np.ndarray]) -> List[Dict[str, Any]]:
        if not frames:
            return []
        results = self.model.predict(
            list(frames),
            device=self.device,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            half=self.use_half,
            verbose=False,
        )
        return [{"vehicles": self._to_records(r)} for r in results]

    def visualize(self, frame: np.ndarray, result: Dict[str, Any]) -> np.ndarray:
        vis = frame.copy()
        for det in result.get("vehicles", []):
            x1, y1, x2, y2 = det["bbox"]
            conf = det["conf"]
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                vis,
                f"Vehicle {conf:.2f}",
                (x1, max(0, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2,
                lineType=cv2.LINE_AA,
            )
        return vis


if __name__ == "__main__":
    det = VehicleDetector()
    test_img = np.zeros((720, 1280, 3), dtype=np.uint8)
    out = det.detect(test_img)
    print(f"탐지된 차량 수: {len(out.get('vehicles', []))}")
