# AI 모델 통합 가이드

---

## 📋 목차
1. [현재 아키텍처 개요](#현재-아키텍처-개요)
2. [모델 통합 체크리스트](#모델-통합-체크리스트)
3. [단계별 통합 가이드](#단계별-통합-가이드)
4. [PlateDetector 예제 코드](#platedetector-예제-코드)
5. [테스트 및 검증](#테스트-및-검증)
6. [성능 최적화 가이드](#성능-최적화-가이드)
7. [문제 해결](#문제-해결)

---

## 현재 아키텍처 개요

### 디렉토리 구조
```
emb/
├── ai_models/              # AI 모델 레이어
│   ├── base.py            # BaseDetector 추상 클래스 ⭐
│   ├── vehicle_detector.py   # YOLOv8 차량 탐지
│   ├── lane_detector_laneatt.py  # LaneATT 차선 탐지
│   └── weights/           # 모델 가중치 파일
│       ├── yolov8n.pt
│       └── laneatt_r34_culane.pt
├── src/
│   ├── camera/            # 카메라 입력
│   │   └── csi_capture.py
│   └── core/              # 추론 파이프라인
│       └── pipeline.py    # InferencePipeline 클래스
└── scripts/               # 실행 스크립트
    └── run_capture_infer.py
```

### 현재 파이프라인 플로우
```
CSI Camera (1280x720@15fps)
    ↓
CsiCapture (GStreamer)
    ↓
Queue (max_size=5)
    ↓
InferencePipeline.infer_loop()
    ├─> VehicleDetector.detect(frame)
    └─> LaneATTDetector.detect(frame)
```

### BaseDetector 인터페이스 (필수 준수)
```python
# emb/ai_models/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any
import numpy as np

class BaseDetector(ABC):
    @abstractmethod
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        모든 detector는 이 메서드를 구현해야 함

        Args:
            frame: BGR uint8 numpy array, shape (H, W, 3)

        Returns:
            Dict with model-specific keys
            예: {"vehicles": [...]} 또는 {"plates": [...]}
        """
        raise NotImplementedError
```

---

## 모델 통합 체크리스트

### 1. 모델 파일 준비
- [ ] `.pt` 가중치 파일 (`emb/ai_models/weights/`에 배치)
- [ ] Detector 클래스 파이썬 파일 (`emb/ai_models/`에 배치)
- [ ] `BaseDetector` 클래스 상속
- [ ] `detect(frame) -> Dict` 메서드 구현

### 2. 입출력 명세
- [ ] 입력 형식: BGR numpy array (H, W, 3)
- [ ] 출력 형식: Dict with fixed keys
- [ ] 전처리 로직 (resize, normalize 등) 명시
- [ ] 후처리 로직 (NMS, threshold 등) 명시

### 3. 의존성 관리
- [ ] 필요한 패키지 `emb/ai_models/requirements.txt`에 추가
- [ ] 버전 명시 (예: `torch>=2.0.0`)
- [ ] Jetson 호환성 확인 (CUDA 11.4, JetPack 5.x)

### 4. 테스트 코드
- [ ] 단위 테스트 (더미 이미지로 추론 가능한지)
- [ ] 성능 테스트 (추론 시간, 메모리 사용량)
- [ ] 예상 FPS 제공

---

## 단계별 통합 가이드

### Phase 1: 독립 모듈 개발 (AI 팀 작업)

#### 1-1. Detector 클래스 작성
```python
# emb/ai_models/plate_detector.py
from typing import Dict, Any
import torch
import numpy as np
from .base import BaseDetector

class PlateDetector(BaseDetector):
    def __init__(
        self,
        model_path: str = "emb/ai_models/weights/plate_detector.pt",
        conf_threshold: float = 0.5,
    ):
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.conf_threshold = conf_threshold

        # 모델 로드
        self.model = self._load_model(model_path)
        self.model.to(self.device)
        self.model.eval()

    def _load_model(self, path):
        # 모델 로딩 로직
        return torch.load(path, map_location=self.device)

    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        번호판 탐지

        Returns:
            {
                "plates": [
                    {
                        "bbox": [x1, y1, x2, y2],
                        "conf": 0.95,
                        "cls": 0  # 0: plate
                    }
                ]
            }
        """
        # 전처리
        input_tensor = self._preprocess(frame)

        # 추론
        with torch.no_grad():
            output = self.model(input_tensor)

        # 후처리
        results = self._postprocess(output, frame.shape)

        return {"plates": results}

    def _preprocess(self, frame):
        # RGB 변환, resize, normalize, to tensor
        pass

    def _postprocess(self, output, orig_shape):
        # NMS, bbox scaling, filtering
        pass
```

#### 1-2. 단위 테스트 작성
```python
# emb/ai_models/test_plate_detector.py
import numpy as np
from plate_detector import PlateDetector

def test_basic_inference():
    detector = PlateDetector()
    dummy_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    result = detector.detect(dummy_frame)

    assert "plates" in result
    assert isinstance(result["plates"], list)
    print(f"✅ 추론 성공: {len(result['plates'])} plates detected")

if __name__ == "__main__":
    test_basic_inference()
```

### Phase 2: 파이프라인 통합 (EMB 팀 작업)

#### 2-1. 파이프라인에 모델 추가
```python
# emb/src/core/pipeline.py (수정)
from emb.ai_models.vehicle_detector import VehicleDetector
from emb.ai_models.lane_detector_laneatt import LaneATTDetector
from emb.ai_models.plate_detector import PlateDetector  # 추가

class InferencePipeline:
    def __init__(self, cfg: CsiConfig, max_queue: int = 5):
        # 기존 모델
        self.veh_model = VehicleDetector()
        self.lane_model = LaneATTDetector()

        # 새 모델 추가
        self.plate_model = PlateDetector()
```

#### 2-2. 조건부 실행 (최적화)
```python
def infer_loop(self):
    while not self.stop_event.is_set():
        try:
            frame = self.q.get(timeout=0.5)
        except queue.Empty:
            continue

        # 항상 실행
        veh_result = self.veh_model.detect(frame)
        lane_result = self.lane_model.detect(frame)

        # 위반 판단 (규칙 기반, GPU 안 씀)
        violation = self._check_violation(veh_result, lane_result)

        # 위반 시에만 번호판 탐지 (조건부 실행)
        if violation:
            crop = self._extract_vehicle_crop(frame, violation['bbox'])
            plate_result = self.plate_model.detect(crop)
            print(f"위반 차량 번호판: {plate_result}")
```

### Phase 3: 테스트 및 검증 (협업)

#### 3-1. 성능 측정
```python
# emb/scripts/benchmark_model.py
import time
import numpy as np
from emb.ai_models.plate_detector import PlateDetector

detector = PlateDetector()
dummy_frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)

# Warmup
for _ in range(10):
    detector.detect(dummy_frame)

# Benchmark
times = []
for _ in range(100):
    start = time.perf_counter()
    result = detector.detect(dummy_frame)
    end = time.perf_counter()
    times.append((end - start) * 1000)  # ms

print(f"평균 추론 시간: {np.mean(times):.2f} ms")
print(f"FPS: {1000 / np.mean(times):.1f}")
```

---

## PlateDetector 예제 코드

### 전체 구현 예시
```python
# emb/ai_models/plate_detector.py
from typing import Dict, Any, List
import torch
import cv2
import numpy as np
from ultralytics import YOLO
from .base import BaseDetector


class PlateDetector(BaseDetector):
    """YOLOv8 기반 번호판 탐지기"""

    def __init__(
        self,
        model_path: str = "emb/ai_models/weights/plate_yolov8.pt",
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45,
    ):
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold

        print(f"PlateDetector init (device={self.device})")

        # YOLOv8 모델 로드
        self.model = YOLO(model_path)
        self.model.to(self.device)

        # GPU Warmup
        if self.device.startswith("cuda"):
            dummy = np.zeros((416, 416, 3), dtype=np.uint8)
            _ = self.model.predict(dummy, device=self.device, verbose=False)

    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        번호판 탐지

        Args:
            frame: BGR numpy array (H, W, 3)

        Returns:
            {
                "plates": [
                    {"bbox": [x1, y1, x2, y2], "conf": float}
                ]
            }
        """
        results = self.model.predict(
            frame,
            device=self.device,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            verbose=False,
        )[0]

        plates = []
        if results.boxes is not None:
            for box in results.boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0])
                plates.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "conf": conf
                })

        return {"plates": plates}

    def visualize(self, frame: np.ndarray, result: Dict[str, Any]) -> np.ndarray:
        """번호판 시각화"""
        vis = frame.copy()
        for plate in result.get("plates", []):
            x1, y1, x2, y2 = plate["bbox"]
            conf = plate["conf"]
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(
                vis, f"Plate {conf:.2f}", (x1, max(0, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2
            )
        return vis
```

---

## 테스트 및 검증

### 1. 메모리 사용량 측정

#### Jetson에서 실시간 모니터링
```bash
# 터미널 1: tegrastats 실행
tegrastats --interval 1000

# 터미널 2: 파이프라인 실행
python -m emb.scripts.run_capture_infer
```

**확인 사항**:
- GPU 메모리 사용량
- CPU 메모리 사용량
- GPU utilization (%)

#### Python에서 메모리 체크
```python
import torch

# GPU 메모리
if torch.cuda.is_available():
    print(f"GPU Memory Allocated: {torch.cuda.memory_allocated() / 1024**2:.2f} MB")
    print(f"GPU Memory Reserved: {torch.cuda.memory_reserved() / 1024**2:.2f} MB")
```

### 2. FPS 측정
```python
# emb/scripts/test_fps.py
import time
from emb.src.core.pipeline import InferencePipeline
from emb.src.camera.csi_capture import CsiConfig

cfg = CsiConfig(sensor_id=0, width=1280, height=720, fps=15)
pipeline = InferencePipeline(cfg)

# 카운터 추가
frame_count = 0
start_time = time.time()

# 30초 동안 측정
while (time.time() - start_time) < 30:
    # 파이프라인 실행
    frame_count += 1

fps = frame_count / 30
print(f"실측 FPS: {fps:.2f}")
```

### 3. 통합 테스트 체크리스트

- [ ] 모델 로딩 성공
- [ ] 추론 정상 작동 (에러 없음)
- [ ] FPS 15 이상 달성
- [ ] GPU 메모리 4GB 이하 (Jetson Nano 기준)
- [ ] 결과 형식 올바름 (Dict with expected keys)
- [ ] 시각화 정상 작동 (선택 사항)

---

## 성능 최적화 가이드

### 1. 모델 최적화

#### TensorRT 변환 (추후 적용)
```python
# emb/scripts/export_to_trt.py
from ultralytics import YOLO

model = YOLO("emb/ai_models/weights/yolov8n.pt")
model.export(format="engine", half=True, device=0)
# → yolov8n.engine 생성
```

#### FP16 사용 (현재 적용 가능)
```python
# VehicleDetector.__init__에서
self.use_half = True  # CUDA에서 FP16 사용
```

### 2. 파이프라인 최적화

#### 조건부 실행
```python
# 모든 프레임에 실행 (필수 모델)
vehicle_result = self.veh_model.detect(frame)
lane_result = self.lane_model.detect(frame)

# 조건부 실행 (위반 시에만)
if violation_detected:
    plate_result = self.plate_model.detect(vehicle_crop)
    ocr_result = self.ocr_model.detect(plate_crop)
```

#### 프레임 스킵
```python
# 일부 모델은 매 프레임이 아닌 N 프레임마다 실행
if frame_count % 5 == 0:  # 5프레임마다
    lane_result = self.lane_model.detect(frame)
```

### 3. 배치 처리 (고급)
```python
# 여러 프레임 동시 처리
frames = [frame1, frame2, frame3]
results = self.model.detect_batch(frames)
```

---

## 문제 해결

### 문제 1: GPU 메모리 부족
**증상**: `RuntimeError: CUDA out of memory`

**해결책**:
1. FP16 사용: `use_half=True`
2. 입력 해상도 감소: 1280x720 → 640x480
3. 배치 크기 감소
4. 불필요한 중간 텐서 삭제: `del tensor; torch.cuda.empty_cache()`

### 문제 2: FPS 낮음 (목표 15fps 미달)
**증상**: 실측 FPS < 10

**해결책**:
1. 조건부 실행 도입 (위반 시에만)
2. 프레임 스킵 (N 프레임마다 실행)
3. TensorRT 변환
4. 모델 경량화 (YOLOv8n → YOLOv8n6)

### 문제 3: ImportError
**증상**: `ModuleNotFoundError: No module named 'ultralytics'`

**해결책**:
```bash
cd /home/roadcop/workspace/roadcop/emb
source ai_models/venv/bin/activate
pip install -r ai_models/requirements.txt
```

### 문제 4: 모델 출력 형식 불일치
**증상**: `KeyError: 'vehicles'`

**해결책**:
- BaseDetector 인터페이스 준수 확인
- `detect()` 메서드가 Dict 반환하는지 확인
- 키 이름 일관성 유지 (`"plates"`, `"vehicles"` 등)

---

## 문의

### EMB 팀 담당자
- 파이프라인 통합 문의
- 성능 최적화 문의
- 디바이스 제약사항 문의

### AI 팀 담당자
- 모델 아키텍처 문의
- 입출력 형식 문의
- 학습 데이터셋 문의

---

## 참고 자료

### 현재 구현 예제
- [vehicle_detector.py](../ai_models/vehicle_detector.py) - YOLOv8 기반 detector 예제
- [base.py](../ai_models/base.py) - BaseDetector 인터페이스
- [pipeline.py](../src/core/pipeline.py) - 파이프라인 구조

### 외부 문서
- [Ultralytics YOLOv8 Docs](https://docs.ultralytics.com/)
- [Jetson Orin 성능 가이드](https://developer.nvidia.com/embedded/jetson-orin)
- [TensorRT 최적화 가이드](https://docs.nvidia.com/deeplearning/tensorrt/)

---

**마지막 업데이트**: 2025-11-04
**버전**: 1.0
