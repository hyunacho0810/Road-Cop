"""
YOLO 차량 + 횡단보도/정지선 검출 모듈 (pt/onnx/engine 자동 지원)
- Ultralytics YOLO API의 predict()만 사용해 TRT(.engine) 호환
"""

from pathlib import Path
from typing import List, Dict, Tuple, Optional
import numpy as np

from ultralytics import YOLO


class YOLODetector:
    """
    듀얼 모델:
      1) vehicle_model_path: 차량 검출 (car/truck/bus/motorcycle)
      2) crosswalk_model_path: 횡단보도(crosswalk)/정지선(stopline)
    지원 포맷: .pt / .onnx / .engine (TensorRT)
    """

    def __init__(
        self,
        vehicle_model_path: str,
        crosswalk_model_path: str,
        device: str = "auto",
        conf_threshold: float = 0.3,
        iou_threshold: float = 0.5,
        vehicle_imgsz: int = 960,
        crosswalk_imgsz: int = 640,
    ):
        self.vehicle_path = Path(vehicle_model_path)
        self.crosswalk_path = Path(crosswalk_model_path)
        if not self.vehicle_path.exists():
            raise FileNotFoundError(f"차량 모델 파일 없음: {self.vehicle_path}")
        if not self.crosswalk_path.exists():
            raise FileNotFoundError(f"횡단보도/정지선 모델 파일 없음: {self.crosswalk_path}")

        # device 결정
        # - TRT(.engine) → device는 정수 index 필요(예: 0)
        # - 그 외 → 'cuda' 또는 'cpu'
        self.vehicle_rt = self._infer_runtime(self.vehicle_path)
        self.crosswalk_rt = self._infer_runtime(self.crosswalk_path)
        self.device_str, self.device_arg = self._resolve_device(device, self.vehicle_rt, self.crosswalk_rt)

        self.conf_threshold = float(conf_threshold)
        self.iou_threshold = float(iou_threshold)
        self.vehicle_imgsz = int(vehicle_imgsz)
        self.crosswalk_imgsz = int(crosswalk_imgsz)

        # 모델 로드 (predict 전용)
        print(f"차량 모델 로드: {self.vehicle_path}  (runtime={self.vehicle_rt})")
        self.vehicle_model = YOLO(str(self.vehicle_path))  # predict만 사용
        print(f"횡단보도/정지선 모델 로드: {self.crosswalk_path}  (runtime={self.crosswalk_rt})")
        self.crosswalk_model = YOLO(str(self.crosswalk_path))

        # 클래스 이름 파악
        self.vehicle_names = self._safe_class_names(self.vehicle_model)
        self.crosswalk_names = self._safe_class_names(self.crosswalk_model)

        # 차량 클래스 매핑 (COCO 기본값으로 폴백)
        self.vehicle_class_ids = self._resolve_vehicle_class_ids(self.vehicle_names)

        # crosswalk/stopline 인덱스 추론 (이름 기반 우선, 없으면 4/5 폴백)
        self.crosswalk_class_id, self.stopline_class_id = self._resolve_crosswalk_stopline_ids(self.crosswalk_names)

        print("YOLO 듀얼 모델 초기화 완료")
        print(f"  - Device: {self.device_str} (arg={self.device_arg})")
        print(f"  - Conf: {self.conf_threshold}, IoU: {self.iou_threshold}")
        print(f"  - Vehicle classes: {self.vehicle_class_ids}")
        print(f"  - Crosswalk ID: {self.crosswalk_class_id}, Stopline ID: {self.stopline_class_id}")

    # ---------- Public API ----------

    def detect(self, frame: np.ndarray) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Args
          frame: BGR np.ndarray (H, W, 3)
        Returns
          vehicles, crosswalks, stoplines
        """
        if not isinstance(frame, np.ndarray) or frame.ndim != 3:
            raise ValueError("frame은 (H, W, 3) 형태의 np.ndarray 여야 함")

        # 1) 차량 검출
        vres = self.vehicle_model.predict(
            source=frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            imgsz=self.vehicle_imgsz,
            device=self.device_arg,
            verbose=False,
        )[0]

        vehicles: List[Dict] = []
        if vres.boxes is not None:
            boxes = vres.boxes.xyxy.cpu().numpy()
            confs = vres.boxes.conf.cpu().numpy()
            clses = vres.boxes.cls.cpu().numpy().astype(int)

            for box, conf, cid in zip(boxes, confs, clses):
                if cid in self.vehicle_class_ids:
                    x1, y1, x2, y2 = box.tolist()
                    vehicles.append(
                        {
                            "bbox": [float(x1), float(y1), float(x2), float(y2)],
                            "conf": float(conf),
                            "class": self.vehicle_class_ids[cid],
                            "class_id": int(cid),
                        }
                    )

        # 2) 횡단보도/정지선
        cres = self.crosswalk_model.predict(
            source=frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            imgsz=self.crosswalk_imgsz,
            device=self.device_arg,
            verbose=False,
        )[0]

        crosswalks: List[Dict] = []
        stoplines: List[Dict] = []
        if cres.boxes is not None:
            boxes = cres.boxes.xyxy.cpu().numpy()
            confs = cres.boxes.conf.cpu().numpy()
            clses = cres.boxes.cls.cpu().numpy().astype(int)
            for box, conf, cid in zip(boxes, confs, clses):
                x1, y1, x2, y2 = box.tolist()
                if cid == self.crosswalk_class_id:
                    crosswalks.append({"bbox": [float(x1), float(y1), float(x2), float(y2)], "conf": float(conf)})
                elif cid == self.stopline_class_id:
                    stoplines.append({"bbox": [float(x1), float(y1), float(x2), float(y2)], "conf": float(conf)})

        return vehicles, crosswalks, stoplines

    def set_confidence_threshold(self, threshold: float):
        self.conf_threshold = float(threshold)

    def get_model_info(self) -> Dict:
        return {
            "device_display": self.device_str,
            "device_arg": self.device_arg,
            "conf": self.conf_threshold,
            "iou": self.iou_threshold,
            "vehicle_runtime": self.vehicle_rt,
            "crosswalk_runtime": self.crosswalk_rt,
            "vehicle_names": self.vehicle_names,
            "crosswalk_names": self.crosswalk_names,
            "vehicle_class_ids": self.vehicle_class_ids,
            "crosswalk_class_id": self.crosswalk_class_id,
            "stopline_class_id": self.stopline_class_id,
        }

    # ---------- Helpers ----------

    def _infer_runtime(self, path: Path) -> str:
        s = path.suffix.lower()
        if s == ".engine":
            return "trt"
        if s == ".onnx":
            return "onnx"
        if s == ".pt":
            return "pt"
        return "unknown"

    def _resolve_device(self, device: str, rt1: str, rt2: str) -> Tuple[str, object]:
        """
        반환:
          device_str: 표시용 문자열
          device_arg: predict()에 넘길 값 (정수 index 또는 'cpu')
        """
        wants_trt = (rt1 == "trt") or (rt2 == "trt")
        if device == "auto":
            try:
                import torch  # noqa: F401

                cuda_ok = False
                try:
                    cuda_ok = torch.cuda.is_available()
                except Exception:
                    cuda_ok = False

                if wants_trt:
                    # TRT는 GPU 필수. CUDA 없으면 바로 에러를 내 명확히 알림
                    if not cuda_ok:
                        raise RuntimeError("TensorRT 엔진을 사용하려면 CUDA GPU가 필요합니다. 현재 CUDA 사용 불가.")
                    return "cuda:0", 0  # 정수 index
                else:
                    if cuda_ok:
                        return "cuda:0", 0
                    return "cpu", "cpu"
            except Exception:
                # torch 자체가 없거나 오류면 CPU
                if wants_trt:
                    raise RuntimeError("TensorRT 엔진을 사용하려면 CUDA 환경이 필요합니다.")
                return "cpu", "cpu"

        # 사용자가 직접 지정
        if device.startswith("cuda") or device == "gpu":
            if wants_trt:
                # TRT는 정수 index가 가장 안전
                return "cuda:0", 0
            else:
                return device, 0
        if device == "cpu":
            if wants_trt:
                raise RuntimeError("TensorRT 엔진은 CPU에서 실행할 수 없습니다.")
            return "cpu", "cpu"
        # 정수 문자열인 경우도 처리
        try:
            idx = int(device)
            return f"cuda:{idx}", idx
        except Exception:
            pass

        # 불명확하면 auto 규칙 재사용
        return self._resolve_device("auto", rt1, rt2)

    def _safe_class_names(self, model: YOLO) -> Dict[int, str]:
        """
        Ultralytics 모델에서 names를 최대한 안전하게 뽑아냄.
        .engine에서도 대부분 보존되지만, 없으면 {} 반환.
        """
        names = {}
        # 우선순위: model.names → model.model.names
        if hasattr(model, "names") and isinstance(model.names, (list, dict)):
            if isinstance(model.names, list):
                names = {i: n for i, n in enumerate(model.names)}
            else:
                names = dict(model.names)
        elif hasattr(model, "model") and hasattr(model.model, "names"):
            nn = model.model.names
            if isinstance(nn, list):
                names = {i: n for i, n in enumerate(nn)}
            elif isinstance(nn, dict):
                names = dict(nn)
        return names

    def _resolve_vehicle_class_ids(self, names: Dict[int, str]) -> Dict[int, str]:
        """
        차량 클래스를 이름 기반으로 우선 매핑. 없으면 COCO 기본 인덱스로 폴백.
        """
        wanted = {"car", "truck", "bus", "motorcycle", "motorbike", "bike"}  # 일부 모델은 'motorbike' 사용
        mapping: Dict[int, str] = {}

        lower = {i: (n or "").lower() for i, n in names.items()}
        for i, n in lower.items():
            if n in wanted:
                # bike/motorbike는 motorcycle로 통일
                std = "motorcycle" if n in {"bike", "motorbike"} else n
                mapping[i] = std

        if mapping:
            return mapping

        # 폴백: COCO id
        return {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}

    def _resolve_crosswalk_stopline_ids(self, names: Dict[int, str]) -> Tuple[int, int]:
        """
        crosswalk/stopline 인덱스 추론. 없으면 (4, 5) 폴백.
        """
        if names:
            inv = {str(v).lower(): k for k, v in names.items()}
            cw = inv.get("crosswalk", None)
            sl = inv.get("stopline", None)
            if cw is not None and sl is not None:
                return int(cw), int(sl)
        return 4, 5  # 프로젝트 기본 규약
