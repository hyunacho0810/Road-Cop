"""
TensorRT 기반 Lane Segmentation Detector
lane_seg_epoch40.trt 엔진 파일을 직접 로드하여 추론
JetPack 6.0+ - PyCUDA 없이 TensorRT Python API만 사용
"""

import sys
from pathlib import Path

# 프로젝트 루트 경로 추가
_script_path = Path(__file__).resolve()
_PROJECT_ROOT = _script_path.parent.parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import tensorrt as trt
import torch
import numpy as np
import cv2
from typing import List, Dict

# polyline 변환 함수 임포트
try:
    from emb.ai.v3.models.lane_detector import mask_to_polyline_v5
except ModuleNotFoundError:
    from lane_detector import mask_to_polyline_v5


class LaneDetectorTRT:
    """
    TensorRT 기반 Lane Segmentation Detector
    """

    def __init__(self,
                 engine_path: str,
                 confidence_threshold: float = 0.3,
                 min_points: int = 5,
                 min_y_range: int = 50,
                 img_h: int = 360,
                 img_w: int = 640):
        """
        Args:
            engine_path: TensorRT 엔진 파일 경로 (.trt, .engine)
            confidence_threshold: 차선 존재 확률 임계값 (사용 안 함, 호환성 유지)
            min_points: 최소 유효 포인트 수
            min_y_range: 최소 Y 범위
            img_h, img_w: 모델 입력 이미지 크기
        """
        self.confidence_threshold = confidence_threshold
        self.min_points = min_points
        self.min_y_range = min_y_range
        self.img_h = img_h
        self.img_w = img_w

        # TensorRT 엔진 로드
        engine_path = Path(engine_path)
        if not engine_path.exists():
            raise FileNotFoundError(f"TensorRT 엔진 파일을 찾을 수 없습니다: {engine_path}")

        print(f"🛣️  TensorRT Lane Segmentation 엔진 로드 중: {engine_path}")

        # TensorRT 로거
        self.logger = trt.Logger(trt.Logger.WARNING)

        # 엔진 로드
        with open(engine_path, 'rb') as f:
            engine_data = f.read()

        runtime = trt.Runtime(self.logger)
        self.engine = runtime.deserialize_cuda_engine(engine_data)
        self.context = self.engine.create_execution_context()

        # 입/출력 바인딩 정보 가져오기
        self.input_name = self.engine.get_tensor_name(0)
        self.output_name = self.engine.get_tensor_name(1)

        # 입력 shape 확인
        self.input_shape = self.engine.get_tensor_shape(self.input_name)
        print(f"  Input shape: {self.input_shape}")
        print(f"  Input name: {self.input_name}")

        # 출력 shape 확인
        self.output_shape = self.engine.get_tensor_shape(self.output_name)
        print(f"  Output shape: {self.output_shape}")
        print(f"  Output name: {self.output_name}")

        # GPU 메모리에 텐서 할당 (CUDA)
        self.input_buffer = torch.zeros(tuple(self.input_shape), dtype=torch.float32, device='cuda')
        self.output_buffer = torch.zeros(tuple(self.output_shape), dtype=torch.float32, device='cuda')

        # Normalization 파라미터
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)

        # Class names
        self.class_names = ['background', 'white_solid', 'white_dotted', 'yellow_solid', 'yellow_dotted']

        print(f"✓ TensorRT Lane Segmentation 초기화 완료")
        print(f"  - Input size: {img_w}x{img_h}")
        print(f"  - TensorRT version: {trt.__version__}")

    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        """
        이미지 전처리

        Args:
            frame: BGR 이미지 (H, W, 3)

        Returns:
            np.ndarray: [1, 3, img_h, img_w] float32
        """
        # BGR → RGB
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Resize
        img_resized = cv2.resize(img_rgb, (self.img_w, self.img_h))

        # Normalize
        img_normalized = img_resized.astype(np.float32) / 255.0
        img_normalized = img_normalized.transpose(2, 0, 1)[np.newaxis, :]  # [1, 3, H, W]
        img_normalized = (img_normalized - self.mean) / self.std

        return img_normalized.astype(np.float32)

    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        프레임에서 차선 검출

        Args:
            frame: BGR 이미지 (H, W, 3)

        Returns:
            lanes: 차선 정보 리스트
        """
        # 전처리
        img_tensor = self.preprocess(frame)

        # 입력 버퍼에 복사 (NumPy → Torch CUDA)
        self.input_buffer.copy_(torch.from_numpy(img_tensor).cuda())

        # 텐서 주소 설정
        self.context.set_tensor_address(self.input_name, self.input_buffer.data_ptr())
        self.context.set_tensor_address(self.output_name, self.output_buffer.data_ptr())

        # 추론 실행
        self.context.execute_v2([self.input_buffer.data_ptr(), self.output_buffer.data_ptr()])

        # Output shape: [1, num_classes, H, W]
        output = self.output_buffer.cpu().numpy()

        # argmax to get class predictions
        pred_mask = np.argmax(output[0], axis=0).astype(np.uint8)

        # Segmentation mask를 polyline으로 변환
        all_lanes = []

        # 각 클래스별로 polyline 추출 (class_id 1~4: 차선들)
        for class_id in range(1, 5):
            polylines = mask_to_polyline_v5(
                pred_mask,
                class_id,
                step_x=3,
                min_area=50,
                base_min_vertical_span=35,
                roi_ratio=0.10,
                poly_order=2,
                max_dx_per_step=10,
                sample_step_y=3
            )

            # 원본 해상도로 스케일링 및 타입 정보 추가
            orig_h, orig_w = frame.shape[:2]
            scale_x = orig_w / self.img_w
            scale_y = orig_h / self.img_h

            lane_type = self.class_names[class_id]

            for polyline in polylines:
                scaled_points = [(x * scale_x, y * scale_y) for x, y in polyline]
                all_lanes.append({
                    'points': scaled_points,
                    'lane_type': lane_type
                })

        return all_lanes

    def set_confidence_threshold(self, threshold: float):
        """신뢰도 임계값 변경 (호환성 유지용)"""
        self.confidence_threshold = threshold

    def get_model_info(self) -> Dict:
        """모델 정보 반환"""
        return {
            'device': 'TensorRT',
            'confidence_threshold': self.confidence_threshold,
            'min_points': self.min_points,
            'min_y_range': self.min_y_range,
            'input_size': (self.img_w, self.img_h),
            'model_type': 'U-Net Segmentation (TensorRT)'
        }


if __name__ == "__main__":
    import sys
    from pathlib import Path

    # 프로젝트 루트 추가
    script_path = Path(__file__).resolve()
    PROJECT_ROOT = script_path.parent.parent.parent.parent
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))

    # 테스트 코드
    engine_path = "emb/ai/v3/checkpoints/line_detect/lane_seg_epoch40.trt"

    # 검출기 초기화
    detector = LaneDetectorTRT(
        engine_path=engine_path,
        confidence_threshold=0.3
    )

    # 테스트 이미지 생성
    test_frame = np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8)

    # 검출 실행
    lanes = detector.detect(test_frame)

    print(f"\n검출 결과:")
    print(f"  차선: {len(lanes)}개")

    if lanes:
        print(f"\n첫 번째 차선:")
        print(f"  타입: {lanes[0]['lane_type']}")
        print(f"  포인트 수: {len(lanes[0]['points'])}")
