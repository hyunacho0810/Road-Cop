# ONNX 변환 실패 시 대안

Windows 환경에서 PyTorch CUDA DLL 오류로 ONNX 변환이 불가능한 경우, 백엔드 팀이 직접 변환할 수 있도록 정보를 제공합니다.

## 상황

- **문제**: Windows에서 `caffe2_nvrtc.dll` 로딩 오류
- **원인**: PyTorch CPU 버전 설치 문제 또는 환경 충돌
- **해결**: Linux 환경(Ubuntu, Jetson)에서 변환 필요

## 백엔드 팀 변환 가이드

### 1. 환경 준비

```bash
# Ubuntu/Linux 환경에서
pip install torch torchvision ultralytics onnx

# 또는 requirements.txt 사용
cd S13P31A302/ai/v2
pip install -r requirements.txt
pip install onnx  # 추가 설치
```

### 2. 변환 스크립트 실행

```bash
# v2 디렉토리에서
python scripts/convert_to_onnx.py
```

**Linux에서는 DLL 문제 없이 정상 작동합니다.**

### 3. 수동 변환 (스크립트 실패 시)

#### YOLO 변환

```python
from ultralytics import YOLO

model = YOLO("checkpoints/yolo_crosswalk/best.pt")
model.export(
    format="onnx",
    imgsz=640,
    dynamic=False,
    simplify=True,
    opset=12
)
# 출력: checkpoints/yolo_crosswalk/best.onnx
```

#### LaneATT 변환

```python
import torch
import sys
sys.path.append('.')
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

checkpoint = torch.load(
    "checkpoints/laneatt_fixed/best_model_fixed.pth",
    map_location='cpu',
    weights_only=False
)
model.load_state_dict(checkpoint['model_state_dict'])
model.eval()

# ONNX 변환
dummy_input = torch.randn(1, 3, 360, 640)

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

print("✅ LaneATT ONNX 변환 완료!")
```

### 4. 변환 검증

```python
import onnx

# YOLO 검증
yolo_model = onnx.load("checkpoints/yolo_crosswalk/best.onnx")
onnx.checker.check_model(yolo_model)
print("✅ YOLO 검증 통과")

# LaneATT 검증
lane_model = onnx.load("checkpoints/laneatt_fixed/best_model_fixed.onnx")
onnx.checker.check_model(lane_model)
print("✅ LaneATT 검증 통과")
```

## 대안: PyTorch 모델 직접 사용

ONNX 변환이 불가능하면 PyTorch 모델을 그대로 사용할 수도 있습니다.

### 필요 파일

```
checkpoints/
├── yolo_crosswalk/
│   └── best.pt              # PyTorch 모델
└── laneatt_fixed/
    └── best_model_fixed.pth  # PyTorch 모델
```

### 백엔드에서 PyTorch 로딩

```python
import torch
from ultralytics import YOLO

# YOLO 로드
yolo_model = YOLO("checkpoints/yolo_crosswalk/best.pt")

# LaneATT 로드
from models.lane_detector import LaneDetector
lane_detector = LaneDetector(
    model_path="checkpoints/laneatt_fixed/best_model_fixed.pth",
    device='cpu'  # 또는 'cuda'
)
```

**장점:**
- 변환 없이 바로 사용 가능
- Python 코드만 있으면 됨

**단점:**
- PyTorch 런타임 필요 (용량 큼)
- ONNX보다 추론 속도 느림

## 결론

1. **최선**: Linux 환경에서 ONNX 변환
2. **차선**: PyTorch 모델 직접 사용
3. **참고**: `ONNX_CONVERSION_SPEC.md` 상세 스펙 확인

## 문의

- 변환 스펙: `ONNX_CONVERSION_SPEC.md` 참고
- 모델 사용법: `README_VIOLATION_DETECTION.md` 참고
