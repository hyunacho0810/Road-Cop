"""
TensorRT Lane Segmentation Detector (v5 optimized)
- v3 TensorRT 엔진 로딩 안정성 유지
- v5의 polyline, stabilization, adaptive caching 로직 그대로 유지
- JetPack 6.x 호환 (pycuda 없음)
"""

import numpy as np
import cv2
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from scipy import ndimage

import tensorrt as trt
import torch

import sys
sys.path.append(str(Path(__file__).parent.parent / 'utils'))

# Polyline + Stabilization
try:
    from lane_stabilizer import TemporalLaneStabilizer, FixedCameraLaneStabilizer
    from polyline_converter import improved_mask_to_polyline
    STABILIZERS_AVAILABLE = True
except ImportError:
    print("Warning: stabilizer modules missing")
    STABILIZERS_AVAILABLE = False


# ======================================================================
# TensorRT Loader (v3 안정성 참고 + v5 구조)
# ======================================================================

class TRTUNet:
    def __init__(self, engine_path: str):
        engine_path = Path(engine_path)
        if not engine_path.exists():
            raise FileNotFoundError(f"TensorRT 엔진 없음: {engine_path}")

        print(f"🛣️ Loading TensorRT U-Net engine: {engine_path}")

        logger = trt.Logger(trt.Logger.INFO)
        trt.init_libnvinfer_plugins(logger, "")

        with open(engine_path, "rb") as f:
            runtime = trt.Runtime(logger)
            self.engine = runtime.deserialize_cuda_engine(f.read())

        if self.engine is None:
            raise RuntimeError("TensorRT 엔진 로드 실패")

        self.context = self.engine.create_execution_context()

        # ----------- 🔥 Binding index 자동 탐지 로직 -----------
        self.input_idx = None
        self.output_idx = None

        for i in range(self.engine.num_bindings):
            if self.engine.binding_is_input(i):
                self.input_idx = i
            else:
                self.output_idx = i

        if self.input_idx is None or self.output_idx is None:
            raise RuntimeError("엔진 binding input/output 탐색 실패")

        # --------------------------------------------------------

        self.input_shape = list(self.engine.get_binding_shape(self.input_idx))
        self.output_shape = list(self.engine.get_binding_shape(self.output_idx))

        self.h = self.input_shape[2]
        self.w = self.input_shape[3]

        # 텐서 이름 가져오기
        self.input_name = self.engine.get_tensor_name(self.input_idx)
        self.output_name = self.engine.get_tensor_name(self.output_idx)

        # ----------- GPU 메모리 할당 (PyTorch CUDA) ----------
        self.input_buffer = torch.zeros(tuple(self.input_shape), dtype=torch.float32, device='cuda')
        self.output_buffer = torch.zeros(tuple(self.output_shape), dtype=torch.float32, device='cuda')

        print(f"  - Input: {self.input_shape} (idx={self.input_idx})")
        print(f"  - Output: {self.output_shape} (idx={self.output_idx})")
    
    def infer(self, img_bgr: np.ndarray) -> np.ndarray:
        """
        img_bgr: (H,W,3) BGR frame
        return: (C,H,W) float32 mask logits
        """

        # ----- 1) Resize + Normalize -----
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        img_resized = cv2.resize(img_rgb, (self.w, self.h))

        x = img_resized.astype(np.float32) / 255.0
        x = np.transpose(x, (2, 0, 1))[None, ...]  # (1,3,H,W)

        # ----- 2) CPU -> GPU 복사 (PyTorch) -----
        self.input_buffer.copy_(torch.from_numpy(x).cuda())

        # ----- 3) TensorRT 텐서 주소 설정 -----
        self.context.set_tensor_address(self.input_name, self.input_buffer.data_ptr())
        self.context.set_tensor_address(self.output_name, self.output_buffer.data_ptr())

        # ----- 4) TensorRT 실행 -----
        self.context.execute_v2([self.input_buffer.data_ptr(), self.output_buffer.data_ptr()])

        # ----- 5) GPU -> CPU 복사 -----
        output = self.output_buffer.cpu().numpy()

        # ----- 6) 결과 반환 -----
        return output[0]  # (C,H,W)


# ======================================================================
# LaneDetector (v5 탐지 로직 그대로)
# ======================================================================

class LaneDetector:
    def __init__(
        self,
        model_path: str,
        confidence_threshold: float = 0.3,
        min_points: int = 5,
        min_y_range: int = 50,
        img_h: int = 360,
        img_w: int = 640,
        use_stabilization: bool = True,
        fps: int = 15,
        video_duration: Optional[float] = None,
        use_improved_polyline: bool = True,
        use_adaptive_caching: bool = True,
        cache_validation_interval: int = 10,
        device: str = "cuda"
    ):
        self.confidence_threshold = confidence_threshold
        self.min_points = min_points
        self.min_y_range = min_y_range
        self.img_h = img_h
        self.img_w = img_w
        self.use_stabilization = use_stabilization and STABILIZERS_AVAILABLE
        self.use_improved_polyline = use_improved_polyline
        self.use_adaptive_caching = use_adaptive_caching
        self.cache_validation_interval = cache_validation_interval

        self.frame_counter = 0
        self.model_call_counter = 0
        self.cache_hit_counter = 0
        self.cached_lanes = None
        self.cache_active = False

        model_path = Path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"모델 파일 없음: {model_path}")

        print(f"🛣️ TensorRT LaneSeg 모델 로드: {model_path}")
        self.trt_model = TRTUNet(str(model_path))

        self.class_names = [
            'background',
            'white_solid',
            'white_dotted',
            'yellow_solid',
            'yellow_dotted'
        ]

        # Stabilizer
        self.temporal_stabilizer = None
        self.fixed_camera_stabilizer = None
        if self.use_stabilization:
            self.temporal_stabilizer = TemporalLaneStabilizer(
                fps=fps,
                video_duration=video_duration,
                confidence_threshold=0.6
            )
            self.fixed_camera_stabilizer = FixedCameraLaneStabilizer(
                calibration_frames=min(20, int(fps * 1.5)),
                deviation_threshold=50.0
            )

        print("✓ LaneDetector Ready")

    # ------------------------------------------------------------
    # TensorRT inference → mask
    # ------------------------------------------------------------
    def _predict_mask(self, frame):
        pred = self.trt_model.infer(frame)
        return np.argmax(pred, axis=0).astype(np.uint8)

    # ------------------------------------------------------------
    # Main detect()
    # ------------------------------------------------------------
    def detect(self, frame: np.ndarray):

        self.frame_counter += 1

        # ----------------------------
        # Adaptive caching
        # ----------------------------
        if self.use_adaptive_caching and self.cache_active:
            if self.frame_counter % self.cache_validation_interval != 0:
                self.cache_hit_counter += 1
                return self.cached_lanes if self.cached_lanes else []

        self.model_call_counter += 1

        # ----------------------------
        # TensorRT inference
        # ----------------------------
        mask = self._predict_mask(frame)

        lanes = []
        H, W = frame.shape[:2]
        sx, sy = W / self.img_w, H / self.img_h

        # ----------------------------
        # Polyline extraction
        # ----------------------------
        for cid in range(1, 5):

            if self.use_improved_polyline:
                polylines = improved_mask_to_polyline(
                    mask,
                    cid,
                    step_x=3,
                    min_area=50,
                    base_min_vertical_span=35,
                    roi_ratio=0.10,
                    poly_order=2,
                    max_dx_per_step=10,
                    sample_step_y=3,
                    use_morphology=True,
                    use_ransac=True,
                    use_savgol=True
                )
            else:
                polylines = []

            lane_type = self.class_names[cid]
            for poly in polylines:
                scaled = [(x * sx, y * sy) for x, y in poly]
                lanes.append({"points": scaled, "lane_type": lane_type})

        # ----------------------------
        # Stabilization
        # ----------------------------
        if self.use_stabilization:
            lanes = self.fixed_camera_stabilizer.update(lanes)
            conf = min(1.0, len(lanes) / 6.0)
            lanes = self.temporal_stabilizer.update(lanes, conf)

            if self.use_adaptive_caching and not self.cache_active:
                if self.fixed_camera_stabilizer.is_calibrated:
                    self.cache_active = True
                    self.cached_lanes = lanes
                    print(f"Adaptive caching ON (frame={self.frame_counter})")

            elif self.use_adaptive_caching and self.cache_active:
                dev = self.fixed_camera_stabilizer._calculate_deviation(lanes, self.cached_lanes)
                if dev > self.fixed_camera_stabilizer.deviation_threshold:
                    print(f"Recalibration (dev={dev:.1f}px)")
                    self.cache_active = False
                    self.fixed_camera_stabilizer.reset()
                else:
                    self.cached_lanes = lanes

        return lanes
