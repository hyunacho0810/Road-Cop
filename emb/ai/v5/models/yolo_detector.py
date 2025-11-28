"""
YOLO 차량 + 횡단보도/정지선 검출 모듈 (v5 Optimized)
- TensorRT / ONNX / PyTorch 자동 감지
- YOLO 듀얼 모델 병렬 추론 (ThreadPoolExecutor)
- 횡단보도/정지선은 N프레임 캐싱(기본 3프레임)
- v5 기본값 반영: vehicle_imgsz=960, crosswalk_imgsz=640
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

from pathlib import Path
from typing import List, Dict, Tuple, Optional
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from ultralytics import YOLO


class YOLODetector:
    """
    YOLOv8 기반 차량 + 횡단보도 + 정지선 검출기 (듀얼 모델, v5용)
    - vehicle_model: COCO 차량 계열 (car/truck/bus/motorcycle)
    - crosswalk_model: crosswalk/stopline 커스텀
    - .engine / .onnx / .pt 자동 지원 (Ultralytics YOLO 로더 사용)
    """

    def __init__(
        self,
        vehicle_model_path: str,
        crosswalk_model_path: str,
        device: str = "auto",          # "auto"|"cuda"|"cpu"
        vehicle_conf_threshold: float = 0.3,  # 차량 검출 confidence threshold
        crosswalk_conf_threshold: float = 0.25,  # 횡단보도/정지선 검출 confidence threshold
        iou_threshold: float = 0.5,
        vehicle_imgsz: int = 640,      # v5 기본
        crosswalk_imgsz: int = 640,    # v5 기본
        crosswalk_every_n: int = 3,    # N프레임 캐싱 간격
    ):
        self.vehicle_path = Path(vehicle_model_path)
        self.crosswalk_path = Path(crosswalk_model_path)
        if not self.vehicle_path.exists():
            raise FileNotFoundError(f"차량 모델 파일을 찾을 수 없습니다: {self.vehicle_path}")
        if not self.crosswalk_path.exists():
            raise FileNotFoundError(f"횡단보도/정지선 모델 파일을 찾을 수 없습니다: {self.crosswalk_path}")

        self.vehicle_rt = self._infer_backend(self.vehicle_path.suffix)
        self.crosswalk_rt = self._infer_backend(self.crosswalk_path.suffix)
        self.device_str, self.device_arg = self._resolve_device(device, self.vehicle_rt, self.crosswalk_rt)

        self.vehicle_conf_threshold = float(vehicle_conf_threshold)
        self.crosswalk_conf_threshold = float(crosswalk_conf_threshold)
        self.iou_threshold = float(iou_threshold)
        self.vehicle_imgsz = int(vehicle_imgsz)
        self.crosswalk_imgsz = int(crosswalk_imgsz)
        self.crosswalk_every_n = max(1, int(crosswalk_every_n))

        # COCO 차량 클래스 ID 매핑
        self.vehicle_class_ids = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}

        # 내부 상태: 프레임 인덱스와 캐시
        self._frame_idx = 0
        self._cached_crosswalks: List[Dict] = []
        self._cached_stoplines: List[Dict] = []

        # 고정 CCTV용: 횡단보도/정지선을 초기에 고정
        self._fixed_crosswalks: Optional[List[Dict]] = None
        self._fixed_stoplines: Optional[List[Dict]] = None
        self._calibration_complete = False
        self._calibration_frames_needed = 90  # 6초 동안 수집 (15 FPS 기준)

        # 모델 로드 (predict 전용으로만 사용)
        print(f"차량 모델 로드: {self.vehicle_path}  (runtime={self.vehicle_rt})")
        self.vehicle_model = YOLO(str(self.vehicle_path), task="detect")
        print(f"횡단보도/정지선 모델 로드: {self.crosswalk_path}  (runtime={self.crosswalk_rt})")
        self.crosswalk_model = YOLO(str(self.crosswalk_path), task="detect")

        # names로부터 클래스 이름 확보 (없으면 안전 폴백)
        self.vehicle_names = self._safe_class_names(self.vehicle_model)
        self.crosswalk_names = self._safe_class_names(self.crosswalk_model)

        # crosswalk/stopline 인덱스 추론 (이름 기반 우선, 없으면 4/5 폴백)
        self.crosswalk_class_id, self.stopline_class_id = self._resolve_crosswalk_stopline_ids(self.crosswalk_names)

        print("YOLO 듀얼 모델 초기화 완료")
        print(f"  - Device: {self.device_str} (arg={self.device_arg})")
        print(f"  - Vehicle Conf: {self.vehicle_conf_threshold}, Crosswalk Conf: {self.crosswalk_conf_threshold}, IoU: {self.iou_threshold}")
        print(f"  - Vehicle classes: {self.vehicle_class_ids}")
        print(f"  - Crosswalk ID: {self.crosswalk_class_id}, Stopline ID: {self.stopline_class_id}")
        print(f"  - Every N frames for crosswalk: {self.crosswalk_every_n}")
        print(f"  - imgsz (vehicle/crosswalk): {self.vehicle_imgsz}/{self.crosswalk_imgsz}")

    # ---------- Public API ----------
    def detect(self, frame: np.ndarray) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Args:
            frame: BGR numpy array (H, W, 3)
        Returns:
            vehicles, crosswalks, stoplines
        """
        if not isinstance(frame, np.ndarray) or frame.ndim != 3:
            raise ValueError("frame은 (H, W, 3) 형태의 np.ndarray 여야 합니다.")

        vehicles: List[Dict] = []
        crosswalks: List[Dict] = []
        stoplines: List[Dict] = []

        run_crosswalk = (self._frame_idx % self.crosswalk_every_n == 0)

        if run_crosswalk:
            # 두 모델 병렬 실행
            with ThreadPoolExecutor(max_workers=2) as ex:
                fv = ex.submit(
                    self._predict_vehicle, frame
                )
                fc = ex.submit(
                    self._predict_crosswalk, frame
                )
                vres = fv.result()
                cres = fc.result()
        else:
            # 차량만 실행, 횡단보도/정지선은 캐시 사용
            vres = self._predict_vehicle(frame)
            cres = None

        # 차량 결과 파싱
        vehicles = self._parse_boxes(vres, allow_ids=set(self.vehicle_class_ids.keys()), names=self.vehicle_names,
                                     map_vehicle=True)

        # 횡단보도/정지선 결과: calibration 완료 후엔 고정된 값 사용
        if self._calibration_complete:
            # Calibration 완료: 고정된 횡단보도/정지선 사용
            crosswalks = self._fixed_crosswalks if self._fixed_crosswalks else []
            stoplines = self._fixed_stoplines if self._fixed_stoplines else []
        else:
            # Calibration 중: 실시간 검출 또는 캐시 사용
            if run_crosswalk:
                cw, sl = self._parse_crosswalk_stopline(cres)
                self._cached_crosswalks = cw
                self._cached_stoplines = sl
                crosswalks, stoplines = cw, sl

                # Calibration 기간 종료 시 고정
                if self._frame_idx >= self._calibration_frames_needed:
                    self._fixed_crosswalks = list(cw)
                    self._fixed_stoplines = list(sl)
                    self._calibration_complete = True
                    print(f"🎯 횡단보도/정지선 고정 완료 (frame={self._frame_idx})")
                    print(f"  - 횡단보도: {len(self._fixed_crosswalks)}개")
                    print(f"  - 정지선: {len(self._fixed_stoplines)}개")
            else:
                crosswalks = list(self._cached_crosswalks)
                stoplines = list(self._cached_stoplines)

        self._frame_idx += 1
        return vehicles, crosswalks, stoplines

    def set_vehicle_confidence_threshold(self, threshold: float):
        """차량 검출 confidence threshold 설정"""
        self.vehicle_conf_threshold = float(threshold)

    def set_crosswalk_confidence_threshold(self, threshold: float):
        """횡단보도/정지선 검출 confidence threshold 설정"""
        self.crosswalk_conf_threshold = float(threshold)

    def get_model_info(self) -> Dict:
        return {
            "device_display": self.device_str,
            "device_arg": self.device_arg,
            "vehicle_conf": self.vehicle_conf_threshold,
            "crosswalk_conf": self.crosswalk_conf_threshold,
            "iou": self.iou_threshold,
            "vehicle_runtime": self.vehicle_rt,
            "crosswalk_runtime": self.crosswalk_rt,
            "vehicle_names": self.vehicle_names,
            "crosswalk_names": self.crosswalk_names,
            "vehicle_class_ids": self.vehicle_class_ids,
            "crosswalk_class_id": self.crosswalk_class_id,
            "stopline_class_id": self.stopline_class_id,
            "vehicle_imgsz": self.vehicle_imgsz,
            "crosswalk_imgsz": self.crosswalk_imgsz,
            "crosswalk_every_n": self.crosswalk_every_n,
        }

    # ---------- Internal helpers ----------
    @staticmethod
    def _infer_backend(suffix: str) -> str:
        s = suffix.lower()
        if s == ".engine":
            return "TensorRT"
        if s == ".onnx":
            return "ONNX"
        return "PyTorch"

    def _resolve_device(self, device: str, rt1: str, rt2: str) -> Tuple[str, object]:
        """
        반환:
          device_str: 표시용 문자열
          device_arg: predict()에 넘길 값 (정수 index 또는 'cpu')
        """
        wants_trt = (rt1 == "TensorRT") or (rt2 == "TensorRT")
        if device == "auto":
            try:
                import torch  # noqa
                cuda_ok = False
                try:
                    cuda_ok = torch.cuda.is_available()
                except Exception:
                    cuda_ok = False

                if wants_trt:
                    if not cuda_ok:
                        raise RuntimeError("TensorRT 엔진 사용을 위해 CUDA GPU가 필요합니다.")
                    return "cuda:0", 0  # TRT는 정수 인덱스 권장
                else:
                    if cuda_ok:
                        return "cuda:0", 0
                    return "cpu", "cpu"
            except Exception:
                if wants_trt:
                    raise RuntimeError("TensorRT 엔진을 사용하려면 CUDA 환경이 필요합니다.")
                return "cpu", "cpu"

        # 수동 지정
        if device.startswith("cuda") or device == "gpu":
            # TRT 엔진을 쓸 수 있으므로 정수 0으로 맞춘다
            return device, 0
        return "cpu", "cpu"

    @staticmethod
    def _safe_class_names(model: YOLO) -> Dict[int, str]:
        try:
            names = model.model.names  # type: ignore[attr-defined]
            if isinstance(names, dict) and names:
                # 정수 키로 강제
                return {int(k): str(v) for k, v in names.items()}
        except Exception:
            pass
        return {}

    def _resolve_crosswalk_stopline_ids(self, names: Dict[int, str]) -> Tuple[int, int]:
        if names:
            inv = {v.lower(): k for k, v in names.items()}
            cw = inv.get("crosswalk")
            sl = inv.get("stopline")
            if cw is not None and sl is not None:
                return int(cw), int(sl)
        # 폴백: 커스텀 학습 기준
        return 4, 5

    # ---- predict wrappers (Ultralytics YOLO predict only) ----
    def _predict_vehicle(self, frame: np.ndarray):
        return self.vehicle_model.predict(
            source=frame,
            conf=self.vehicle_conf_threshold,
            iou=self.iou_threshold,
            imgsz=self.vehicle_imgsz,
            device=self.device_arg,   # TRT일 때 정수 0
            verbose=False,
        )[0]

    def _predict_crosswalk(self, frame: np.ndarray):
        return self.crosswalk_model.predict(
            source=frame,
            conf=self.crosswalk_conf_threshold,
            iou=self.iou_threshold,
            imgsz=self.crosswalk_imgsz,
            device=self.device_arg,   # TRT일 때 정수 0
            verbose=False,
        )[0]

    # ---- parsing ----
    def _parse_boxes(
        self,
        results,
        allow_ids: Optional[set] = None,
        names: Optional[Dict[int, str]] = None,
        map_vehicle: bool = False,
    ) -> List[Dict]:
        out: List[Dict] = []
        if results is None or results.boxes is None:
            return out
        boxes = results.boxes.xyxy
        confs = results.boxes.conf
        clses = results.boxes.cls
        try:
            boxes = boxes.cpu().numpy()
            confs = confs.cpu().numpy()
            clses = clses.cpu().numpy().astype(int)
        except Exception:
            boxes = np.array(boxes)
            confs = np.array(confs)
            clses = np.array(clses).astype(int)

        for box, conf, cid in zip(boxes, confs, clses):
            if allow_ids is not None and cid not in allow_ids:
                continue
            x1, y1, x2, y2 = box.tolist()
            item = {
                "bbox": [float(x1), float(y1), float(x2), float(y2)],
                "conf": float(conf),
                "class_id": int(cid),
            }
            if map_vehicle:
                # 차량은 고정 매핑 사용
                if cid in self.vehicle_class_ids:
                    item["class"] = self.vehicle_class_ids[cid]
                else:
                    # names에 있으면 사용
                    if names and cid in names:
                        item["class"] = names[cid]
                    else:
                        item["class"] = str(cid)
            out.append(item)
        return out

    def _parse_crosswalk_stopline(self, results) -> Tuple[List[Dict], List[Dict]]:
        crosswalks: List[Dict] = []
        stoplines: List[Dict] = []
        if results is None or results.boxes is None:
            return crosswalks, stoplines

        boxes = results.boxes.xyxy
        confs = results.boxes.conf
        clses = results.boxes.cls
        try:
            boxes = boxes.cpu().numpy()
            confs = confs.cpu().numpy()
            clses = clses.cpu().numpy().astype(int)
        except Exception:
            boxes = np.array(boxes)
            confs = np.array(confs)
            clses = np.array(clses).astype(int)

        for box, conf, cid in zip(boxes, confs, clses):
            x1, y1, x2, y2 = box.tolist()
            if cid == self.crosswalk_class_id:
                crosswalks.append({"bbox": [float(x1), float(y1), float(x2), float(y2)], "conf": float(conf)})
            elif cid == self.stopline_class_id:
                stoplines.append({"bbox": [float(x1), float(y1), float(x2), float(y2)], "conf": float(conf)})

        return crosswalks, stoplines


if __name__ == "__main__":
    # 간단 테스트
    dummy = np.random.randint(0, 255, (360, 640, 3), dtype=np.uint8)
    det = YOLODetector(
        vehicle_model_path="emb/ai/v5/checkpoints/car_detect/best_car.engine",
        crosswalk_model_path="emb/ai/v5/checkpoints/yolo_crosswalk/best.engine",
        device="auto",
        vehicle_conf_threshold=0.3,
        crosswalk_conf_threshold=0.25,
        iou_threshold=0.5,
        vehicle_imgsz=960,
        crosswalk_imgsz=640,
        crosswalk_every_n=3,
    )
    v, c, s = det.detect(dummy)
    print(f"vehicles={len(v)}, crosswalks={len(c)}, stoplines={len(s)}")
