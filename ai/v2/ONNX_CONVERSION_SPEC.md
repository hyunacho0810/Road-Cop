# ONNX 모델 변환 스펙

Road-Cop V2 시스템의 PyTorch 모델을 ONNX 형식으로 변환하기 위한 상세 스펙 문서입니다.

---

## 1. YOLO (차량 + 횡단보도 검출)

### 모델 정보

- **원본 모델**: `checkpoints/yolo_crosswalk/best.pt`
- **프레임워크**: Ultralytics YOLOv8
- **백본**: YOLOv8 (CSPDarknet + PAN)
- **용도**: 차량 및 횡단보도 동시 검출

### 입력 스펙

```yaml
Input:
  Name: "images"
  Shape: [1, 3, 640, 640] # [batch_size, channels, height, width]
  Data Type: float32
  Format: RGB
  Range: [0.0, 1.0] # 정규화된 픽셀 값
  Color Space: RGB (BGR을 RGB로 변환 필요)
```

**전처리 과정:**

```python
# 1. BGR → RGB 변환
image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

# 2. Resize (비율 유지하며 640x640에 맞춤)
image_resized = letterbox(image_rgb, new_shape=(640, 640))

# 3. 정규화 [0, 255] → [0.0, 1.0]
image_normalized = image_resized.astype(np.float32) / 255.0

# 4. Transpose: (H, W, C) → (C, H, W)
image_transposed = np.transpose(image_normalized, (2, 0, 1))

# 5. Add batch dimension: (C, H, W) → (1, C, H, W)
image_input = np.expand_dims(image_transposed, axis=0)
```

### 출력 스펙

```yaml
Output:
  Name: "output0"
  Shape: [1, 84, 8400] # [batch_size, num_features, num_anchors]
  Data Type: float32

  # 출력 구조:
  # - num_features = 84
  #   - [0:4]: bbox 좌표 (x_center, y_center, width, height) - 정규화된 값
  #   - [4:84]: 클래스 확률 (80개 + 추가 클래스)
  # - num_anchors = 8400 (80x80 + 40x40 + 20x20 피처맵의 앵커)
```

**후처리 과정:**

```python
# 1. Transpose: [1, 84, 8400] → [1, 8400, 84]
output = output.transpose(0, 2, 1)

# 2. NMS (Non-Maximum Suppression)
boxes, scores, class_ids = non_max_suppression(
    output,
    conf_threshold=0.3,  # 신뢰도 임계값
    iou_threshold=0.5    # IoU 임계값
)

# 3. 좌표 변환: (x_center, y_center, w, h) → (x1, y1, x2, y2)
# 4. 원본 이미지 크기로 스케일링
```

### 클래스 정의

```yaml
Classes:
  # COCO 차량 클래스
  2: "car"
  3: "motorcycle"
  5: "bus"
  7: "truck"

  # 추가 학습된 클래스
  80: "crosswalk" # 횡단보도 (실제 클래스 ID는 학습 시 data.yaml 확인 필요)
```

### ONNX 변환 명령어

```python
from ultralytics import YOLO

# 모델 로드
model = YOLO("checkpoints/yolo_crosswalk/best.pt")

# ONNX 변환
model.export(
    format="onnx",
    imgsz=640,  # 입력 이미지 크기
    dynamic=False,  # 고정 배치 크기
    simplify=True,  # ONNX 그래프 단순화
    opset=12  # ONNX opset 버전
)
```

**출력 파일:** `checkpoints/yolo_crosswalk/best.onnx`

---

## 2. LaneATT (차선 검출)

### 모델 정보

- **원본 모델**: `checkpoints/laneatt_fixed/best_model_fixed.pth`
- **프레임워크**: PyTorch (Custom)
- **백본**: ResNet34 + FPN
- **용도**: 차선 검출

### 입력 스펙

```yaml
Input:
  Name: "input"
  Shape: [1, 3, 360, 640] # [batch_size, channels, height, width]
  Data Type: float32
  Format: RGB
  Range: [-2.5, 2.5] # ImageNet 정규화 후 범위
  Color Space: RGB
```

**전처리 과정:**

```python
# 1. BGR → RGB 변환
image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

# 2. Resize to 640x360
image_resized = cv2.resize(image_rgb, (640, 360))

# 3. 정규화 [0, 255] → [0.0, 1.0]
image_normalized = image_resized.astype(np.float32) / 255.0

# 4. Transpose: (H, W, C) → (C, H, W)
image_transposed = np.transpose(image_normalized, (2, 0, 1))

# 5. Add batch dimension: (C, H, W) → (1, C, H, W)
image_batched = np.expand_dims(image_transposed, axis=0)

# 6. ImageNet 정규화
mean = np.array([0.485, 0.456, 0.406]).reshape(1, 3, 1, 1)
std = np.array([0.229, 0.224, 0.225]).reshape(1, 3, 1, 1)
image_input = (image_batched - mean) / std
```

### 출력 스펙

```yaml
Output:
  Name: "output"
  Shape: [1, 7, 73] # [batch_size, max_lanes, num_points+1]
  Data Type: float32

  # 출력 구조:
  # - max_lanes = 7 (최대 검출 가능한 차선 수)
  # - num_points+1 = 73
  #   - [0]: 차선 존재 확률 (raw logit)
  #   - [1:73]: X 좌표 (72개 포인트, raw logit)

  # 주의: Raw logit 출력이므로 sigmoid 적용 필요!
```

**후처리 과정:**

```python
# 입력: output shape [1, 7, 73]
batch_size = 1
max_lanes = 7
num_points = 72
img_h = 360
img_w = 640

# Y 좌표 생성 (고정값)
y_samples = np.linspace(0, img_h - 1, num_points)  # [0, 5, 10, ..., 359]

lanes = []

for lane_idx in range(max_lanes):
    lane_pred = output[0, lane_idx, :]  # shape: [73]

    # 1. 존재 확률 계산
    existence_logit = lane_pred[0]
    existence_prob = 1 / (1 + np.exp(-existence_logit))  # sigmoid

    if existence_prob < 0.3:  # confidence_threshold
        continue

    # 2. X 좌표 계산
    x_logits = lane_pred[1:]  # shape: [72]
    x_coords = (1 / (1 + np.exp(-x_logits))) * img_w  # sigmoid + scaling

    # 3. 유효한 점 필터링
    valid_points = []
    for x, y in zip(x_coords, y_samples):
        # 이미지 범위 내 & 하단 70%만 (상단 30% 제외)
        if 0 <= x < img_w and y > img_h * 0.3:
            valid_points.append((x, y))

    # 4. 최소 포인트 수 & Y 범위 체크
    if len(valid_points) >= 5:  # min_points
        y_values = [p[1] for p in valid_points]
        if max(y_values) - min(y_values) >= 50:  # min_y_range
            lanes.append(valid_points)

# 5. 원본 이미지 크기로 스케일링
scale_x = original_width / 640
scale_y = original_height / 360

for lane in lanes:
    lane_scaled = [(x * scale_x, y * scale_y) for x, y in lane]
```

### 모델 구조 요약

```yaml
Architecture:
  Backbone:
    Type: ResNet34
    Output Channels: 512

  FPN:
    Type: Conv2d (512 → 256)
    BatchNorm + ReLU

  Lane Head:
    Layer 1: Conv2d (256 → 128), BatchNorm, ReLU
    Layer 2: Conv2d (128 → 64), BatchNorm, ReLU
    Pooling: AdaptiveAvgPool2d (global pooling)
    Flatten

  Output Layer:
    Type: Linear (64 → 511)
    # 511 = 7 lanes * 73 features
    Reshape: [B, 7, 73]
```

### ONNX 변환 명령어

```python
import torch
from models.lane_detector import LaneATTFixed

# 모델 로드
model = LaneATTFixed(
    backbone='resnet34',
    pretrained=False,
    num_points=72,
    max_lanes=7,
    img_h=360,
    img_w=640
)

checkpoint = torch.load("checkpoints/laneatt_fixed/best_model_fixed.pth")
model.load_state_dict(checkpoint['model_state_dict'])
model.eval()

# 더미 입력 생성
dummy_input = torch.randn(1, 3, 360, 640)

# ONNX 변환
torch.onnx.export(
    model,
    dummy_input,
    "checkpoints/laneatt_fixed/best_model_fixed.onnx",
    input_names=["input"],
    output_names=["output"],
    dynamic_axes={
        "input": {0: "batch_size"},
        "output": {0: "batch_size"}
    },
    opset_version=12,
    do_constant_folding=True
)
```

**출력 파일:** `checkpoints/laneatt_fixed/best_model_fixed.onnx`

---

## 3. ONNX 변환 통합 스크립트

두 모델을 한번에 변환하는 스크립트:

```python
# scripts/convert_to_onnx.py

import torch
from ultralytics import YOLO
from pathlib import Path
import sys
sys.path.append('..')
from models.lane_detector import LaneATTFixed

def convert_yolo():
    """YOLO 모델 ONNX 변환"""
    print("=" * 70)
    print("YOLO 모델 ONNX 변환 중...")
    print("=" * 70)

    model = YOLO("checkpoints/yolo_crosswalk/best.pt")

    model.export(
        format="onnx",
        imgsz=640,
        dynamic=False,
        simplify=True,
        opset=12
    )

    print("✓ YOLO 변환 완료: checkpoints/yolo_crosswalk/best.onnx")


def convert_laneatt():
    """LaneATT 모델 ONNX 변환"""
    print("\n" + "=" * 70)
    print("LaneATT 모델 ONNX 변환 중...")
    print("=" * 70)

    # 모델 로드
    model = LaneATTFixed(
        backbone='resnet34',
        pretrained=False,
        num_points=72,
        max_lanes=7,
        img_h=360,
        img_w=640
    )

    checkpoint = torch.load(
        "checkpoints/laneatt_fixed/best_model_fixed.pth",
        map_location='cpu'
    )
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()

    # 더미 입력
    dummy_input = torch.randn(1, 3, 360, 640)

    # ONNX 변환
    torch.onnx.export(
        model,
        dummy_input,
        "checkpoints/laneatt_fixed/best_model_fixed.onnx",
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={
            "input": {0: "batch_size"},
            "output": {0: "batch_size"}
        },
        opset_version=12,
        do_constant_folding=True,
        verbose=False
    )

    print("✓ LaneATT 변환 완료: checkpoints/laneatt_fixed/best_model_fixed.onnx")


def verify_onnx_models():
    """변환된 ONNX 모델 검증"""
    import onnx

    print("\n" + "=" * 70)
    print("ONNX 모델 검증 중...")
    print("=" * 70)

    # YOLO 검증
    yolo_path = "checkpoints/yolo_crosswalk/best.onnx"
    if Path(yolo_path).exists():
        yolo_model = onnx.load(yolo_path)
        onnx.checker.check_model(yolo_model)
        print(f"✓ YOLO 모델 검증 통과")
        print(f"  - 입력: {yolo_model.graph.input[0].type.tensor_type.shape}")
        print(f"  - 출력: {yolo_model.graph.output[0].type.tensor_type.shape}")

    # LaneATT 검증
    lane_path = "checkpoints/laneatt_fixed/best_model_fixed.onnx"
    if Path(lane_path).exists():
        lane_model = onnx.load(lane_path)
        onnx.checker.check_model(lane_model)
        print(f"✓ LaneATT 모델 검증 통과")
        print(f"  - 입력: {lane_model.graph.input[0].type.tensor_type.shape}")
        print(f"  - 출력: {lane_model.graph.output[0].type.tensor_type.shape}")


if __name__ == "__main__":
    convert_yolo()
    convert_laneatt()
    verify_onnx_models()

    print("\n" + "=" * 70)
    print("✅ 모든 모델 변환 완료!")
    print("=" * 70)
```

**실행 방법:**

```bash
cd S13P31A302/ai/v2
python scripts/convert_to_onnx.py
```

---

## 4. ONNX Runtime 추론 예제

### YOLO ONNX 추론

```python
import onnxruntime as ort
import cv2
import numpy as np

# 세션 생성
session = ort.InferenceSession(
    "checkpoints/yolo_crosswalk/best.onnx",
    providers=['CUDAExecutionProvider', 'CPUExecutionProvider']
)

# 입력 준비
image = cv2.imread("test.jpg")
image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
image_resized = cv2.resize(image_rgb, (640, 640))
image_normalized = image_resized.astype(np.float32) / 255.0
image_input = np.transpose(image_normalized, (2, 0, 1))[np.newaxis, ...]

# 추론
outputs = session.run(None, {"images": image_input})
predictions = outputs[0]  # shape: [1, 84, 8400]

# 후처리 (NMS 등)
# ...
```

### LaneATT ONNX 추론

```python
import onnxruntime as ort
import cv2
import numpy as np

# 세션 생성
session = ort.InferenceSession(
    "checkpoints/laneatt_fixed/best_model_fixed.onnx",
    providers=['CUDAExecutionProvider', 'CPUExecutionProvider']
)

# 입력 준비
image = cv2.imread("test.jpg")
image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
image_resized = cv2.resize(image_rgb, (640, 360))
image_normalized = image_resized.astype(np.float32) / 255.0
image_transposed = np.transpose(image_normalized, (2, 0, 1))
image_batched = np.expand_dims(image_transposed, 0)

# ImageNet 정규화
mean = np.array([0.485, 0.456, 0.406]).reshape(1, 3, 1, 1)
std = np.array([0.229, 0.224, 0.225]).reshape(1, 3, 1, 1)
image_input = (image_batched - mean) / std

# 추론
outputs = session.run(None, {"input": image_input.astype(np.float32)})
predictions = outputs[0]  # shape: [1, 7, 73]

# 후처리 (sigmoid, 좌표 변환 등)
# ...
```

---

## 5. 요약표

| 항목              | YOLO                         | LaneATT                       |
| ----------------- | ---------------------------- | ----------------------------- |
| **원본 모델**     | `best.pt`                    | `best_model_fixed.pth`        |
| **ONNX 출력**     | `best.onnx`                  | `best_model_fixed.onnx`       |
| **입력 Shape**    | `[1, 3, 640, 640]`           | `[1, 3, 360, 640]`            |
| **입력 Range**    | `[0.0, 1.0]`                 | `[-2.5, 2.5]` (ImageNet norm) |
| **출력 Shape**    | `[1, 84, 8400]`              | `[1, 7, 73]`                  |
| **출력 Type**     | 정규화된 bbox + 클래스 확률  | Raw logits (sigmoid 필요)     |
| **클래스 수**     | 81개 (COCO 80 + crosswalk 1) | N/A                           |
| **OPSET 버전**    | 12                           | 12                            |
| **Dynamic Batch** | No                           | Yes (옵션)                    |

---

## 6. 검증 체크리스트

변환 후 반드시 확인해야 할 사항:

- [ ] ONNX 파일이 정상적으로 생성되었는가?
- [ ] `onnx.checker.check_model()` 통과하는가?
- [ ] 입력/출력 Shape가 스펙과 일치하는가?
- [ ] ONNX Runtime으로 추론이 가능한가?
- [ ] PyTorch와 ONNX 추론 결과가 동일한가? (오차 < 1e-5)
- [ ] GPU/CPU 모드 모두 정상 작동하는가?
- [ ] Jetson Nano에서 테스트했는가?

---

## 7. 문의 사항

ONNX 변환 관련 문의:

- PyTorch 버전: 2.0.0+
- ONNX 버전: 1.14.0+
- ONNX Runtime 버전: 1.15.0+

**주의사항:**

- LaneATT는 **Raw logit 출력**이므로 반드시 **sigmoid 적용** 필요!
- YOLO는 Ultralytics 공식 export 사용 권장
- 배치 크기는 1로 고정 권장 (메모리 효율)
