"""
TensorRT 기반 Lane Segmentation Detector (drop-in)
- 추가 파일 없이 단일 파일로 동작
- PyCUDA 미사용, TensorRT + torch.cuda 텐서만 사용
- 엔진 I/O 바인딩은 TensorRT v8 방식(context.set_tensor_address)
"""

from pathlib import Path
from typing import List, Dict, Tuple

import cv2
import numpy as np
import tensorrt as trt
import torch
from scipy import ndimage


# =============================================================================
# Polyline 변환: mask_to_polyline_v5  (파일 분리 없이 이 파일에 포함)
# =============================================================================
def mask_to_polyline_v5(mask,
                        class_id,
                        step_x=3,
                        min_area=50,
                        base_min_vertical_span=35,
                        roi_ratio=0.10,
                        poly_order=2,
                        max_dx_per_step=10,
                        sample_step_y=3):
    """
    Segmentation mask -> Polyline (column-wise centerline + x(y) polyfit)
    """
    h, w = mask.shape
    binary = (mask == class_id).astype(np.uint8)

    # 상단 ROI 일부 제거 (원근 수렴 노이즈 감소)
    if roi_ratio > 0:
        cut_h = int(h * roi_ratio)
        binary[:cut_h, :] = 0

    if binary.sum() < min_area:
        return []

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    polylines = []

    for lab in range(1, num_labels):
        area = stats[lab, cv2.CC_STAT_AREA]
        x, y, bw, bh, _ = stats[lab]

        # 필터: 작은 컴포넌트/가로로 과도하게 넓은 블랍 제거
        if area < min_area:
            continue
        if bh < base_min_vertical_span:
            continue
        if bw > bh * 3:
            continue

        comp = (labels == lab)
        xs = np.arange(x, x + bw, step_x)

        raw = []
        for cx in xs:
            ys = np.where(comp[:, cx])[0]
            if len(ys) == 0:
                continue
            cy = ys.mean()
            raw.append([cx, cy])

        if len(raw) < 5:
            continue

        raw = np.array(raw, dtype=np.float32)
        # y 기준 정렬
        raw = raw[np.argsort(raw[:, 1])]

        # y median smoothing
        raw[:, 1] = ndimage.median_filter(raw[:, 1], size=7)

        # 세로 스팬 재확인
        if raw[:, 1].max() - raw[:, 1].min() < base_min_vertical_span:
            continue

        ys = raw[:, 1]
        xs_fit = raw[:, 0]

        # 포인트 적으면 1차, 많으면 지정 차수
        deg = 1 if len(raw) < 10 else poly_order
        try:
            coeffs = np.polyfit(ys, xs_fit, deg)
            y_min, y_max = ys.min(), ys.max()
            fitted_y = np.arange(y_min, y_max + 1, sample_step_y)
            poly = np.poly1d(coeffs)
            fitted_x = poly(fitted_y)
        except np.linalg.LinAlgError:
            fitted_x, fitted_y = xs_fit, ys

        # Δx 제한으로 급격 꺾임 방지
        fitted_x = np.array(fitted_x, dtype=np.float32)
        fitted_y = np.array(fitted_y, dtype=np.float32)
        for i in range(1, len(fitted_x)):
            dx = fitted_x[i] - fitted_x[i - 1]
            if abs(dx) > max_dx_per_step:
                fitted_x[i] = fitted_x[i - 1] + np.clip(dx, -max_dx_per_step, max_dx_per_step)

        # 이미지 범위 클램프
        fitted_x = np.clip(fitted_x, 0, w - 1)
        fitted_y = np.clip(fitted_y, 0, h - 1)

        polyline = [(int(px), int(py)) for px, py in zip(fitted_x, fitted_y)]
        if len(polyline) >= 5:
            polylines.append(polyline)

    return polylines


# =============================================================================
# TensorRT Lane Detector (drop-in)
# =============================================================================
class LaneDetector:
    """
    TensorRT 기반 U-Net Segmentation 차선 검출기
    - 엔진: [1,3,H,W] -> [1,C,H,W] (float32/FP16 호환)
    - Torch CUDA 텐서를 I/O 버퍼로 사용 (PyCUDA 불필요)
    """

    def __init__(self,
                 model_path: str,
                 device: str = 'cuda',
                 confidence_threshold: float = 0.3,   # 호환성 유지용, 사용 안 함
                 min_points: int = 5,                 # 호환성 유지용
                 min_y_range: int = 50,               # 호환성 유지용
                 img_h: int = 360,
                 img_w: int = 640):
        self.device = device
        self.confidence_threshold = confidence_threshold
        self.min_points = min_points
        self.min_y_range = min_y_range
        self.img_h = img_h
        self.img_w = img_w

        engine_path = Path(model_path)
        if not engine_path.exists():
            raise FileNotFoundError(f"TensorRT 엔진 파일을 찾을 수 없습니다: {engine_path}")

        print(f"🛣️  U-Net Segmentation 모델 로드 중: {engine_path}")

        # TensorRT 설정
        self.logger = trt.Logger(trt.Logger.WARNING)
        with open(engine_path, 'rb') as f:
            engine_data = f.read()
        runtime = trt.Runtime(self.logger)
        self.engine = runtime.deserialize_cuda_engine(engine_data)
        self.context = self.engine.create_execution_context()

        # 바인딩 이름 / 모양
        self.input_name = self.engine.get_tensor_name(0)
        self.output_name = self.engine.get_tensor_name(1)
        self.input_shape = tuple(self.engine.get_tensor_shape(self.input_name))
        self.output_shape = tuple(self.engine.get_tensor_shape(self.output_name))

        # Torch CUDA 버퍼 (float32) — FP16 엔진이어도 TRT가 내부에서 변환
        self.input_buffer = torch.zeros(self.input_shape, dtype=torch.float32, device='cuda')
        self.output_buffer = torch.zeros(self.output_shape, dtype=torch.float32, device='cuda')

        # 정규화 파라미터
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)

        # 클래스 이름 (0: 배경)
        self.class_names = ['background', 'white_solid', 'white_dotted', 'yellow_solid', 'yellow_dotted']

        print("✓ U-Net Segmentation 초기화 완료")
        print(f"  - Device: TensorRT/CUDA")
        print(f"  - Input shape:  {self.input_shape}")
        print(f"  - Output shape: {self.output_shape}")

    # --------------------------
    # 전처리
    # --------------------------
    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_resized = cv2.resize(img_rgb, (self.img_w, self.img_h))
        img = img_resized.astype(np.float32) / 255.0
        img = img.transpose(2, 0, 1)[np.newaxis, :]  # [1,3,H,W]
        img = (img - self.mean) / self.std
        return img.astype(np.float32)

    # --------------------------
    # 추론
    # --------------------------
    def detect(self, frame: np.ndarray) -> List[Dict]:
        # 전처리 → CUDA 버퍼에 복사
        inp = self.preprocess(frame)
        self.input_buffer.copy_(torch.from_numpy(inp).to(self.input_buffer.dtype).cuda())

        # 바인딩 주소 설정
        self.context.set_tensor_address(self.input_name, self.input_buffer.data_ptr())
        self.context.set_tensor_address(self.output_name, self.output_buffer.data_ptr())

        # 실행
        self.context.execute_v2([self.input_buffer.data_ptr(), self.output_buffer.data_ptr()])

        # [1, C, H, W] → argmax
        output = self.output_buffer.detach().cpu().numpy()
        pred_mask = np.argmax(output[0], axis=0).astype(np.uint8)

        # mask → polyline
        lanes: List[Dict] = []
        orig_h, orig_w = frame.shape[:2]
        scale_x = orig_w / self.img_w
        scale_y = orig_h / self.img_h

        for class_id in range(1, len(self.class_names)):
            polylines = mask_to_polyline_v5(pred_mask, class_id)
            lane_type = self.class_names[class_id]
            for poly in polylines:
                scaled = [(x * scale_x, y * scale_y) for x, y in poly]
                lanes.append({'points': scaled, 'lane_type': lane_type})

        return lanes

    # 호환성용 메서드
    def set_confidence_threshold(self, threshold: float):
        self.confidence_threshold = threshold

    def get_model_info(self) -> Dict:
        return {
            'device': 'TensorRT/CUDA',
            'confidence_threshold': self.confidence_threshold,
            'min_points': self.min_points,
            'min_y_range': self.min_y_range,
            'input_size': (self.img_w, self.img_h),
            'model_type': 'U-Net Segmentation (TensorRT)'
        }


# 단독 실행 테스트
if __name__ == "__main__":
    # 경로는 너 프로젝트에 맞게
    engine_path = "emb/ai/v4/checkpoints/line_detect/lane_seg.engine"
    det = LaneDetector(engine_path)
    test = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    lanes = det.detect(test)
    print(f"검출 차선: {len(lanes)}개")
    if lanes:
        print(f"첫 번째 차선 타입: {lanes[0]['lane_type']}, 포인트 수: {len(lanes[0]['points'])}")
