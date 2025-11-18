# 권장 폴더 구조 및 통합 로드맵

---

## 목차
1. [현재 상태 vs 목표 상태](#현재-상태-vs-목표-상태)
2. [최종 폴더 구조](#최종-폴더-구조)
3. [통합 우선순위](#통합-우선순위)
4. [모델별 통합 계획](#모델별-통합-계획)
5. [설정 파일 관리](#설정-파일-관리)
6. [실행 플로우](#실행-플로우)

---

## 현재 상태 vs 목표 상태

### 현재 상태 (Phase 1)
```
emb/
├── ai_models/
│   ├── base.py                      ✅
│   ├── vehicle_detector.py          ✅
│   ├── lane_detector_laneatt.py     ✅
│   └── weights/
│       ├── yolov8n.pt               ✅
│       └── laneatt_r34_culane.pt    ✅
├── src/
│   ├── camera/
│   │   └── csi_capture.py           ✅
│   └── core/
│       └── pipeline.py              ✅
└── scripts/
    ├── run_capture_infer.py         ✅
    └── test_infer_pipeline.py       ✅
```

**현재 기능**:
- ✅ 차량 탐지 (YOLOv8)
- ✅ 차선 탐지 (LaneATT/OpenCV fallback)
- ✅ CSI 카메라 캡처
- ✅ Producer-Consumer 파이프라인

**부족한 기능**:
- ❌ 번호판 탐지
- ❌ 번호판 OCR
- ❌ 차량 추적 (ByteTrack)
- ❌ 위반 판단 로직
- ❌ 영상 클립 저장
- ❌ 블러 처리
- ❌ 설정 파일 시스템

---

### 목표 상태 (Phase 4 - 완전 통합)
```
emb/
├── ai_models/                    # AI 모델 레이어
│   ├── base.py                   # 추상 인터페이스
│   ├── vehicle_detector.py       # 차량 탐지
│   ├── lane_detector.py          # 차선 탐지
│   ├── plate_detector.py         # 번호판 탐지 🆕
│   ├── ocr_processor.py          # 번호판 OCR 🆕
│   ├── weights/
│   │   ├── yolov8n.pt
│   │   ├── yolov8n.engine        # TensorRT 최적화 🆕
│   │   ├── laneatt_r34_culane.pt
│   │   ├── plate_yolov8.pt       # 번호판 모델 🆕
│   │   └── plate_yolov8.engine   # TensorRT 🆕
│   └── README.md
│
├── src/
│   ├── camera/
│   │   ├── csi_capture.py
│   │   └── camera_manager.py     # 다중 카메라 지원 🆕
│   │
│   ├── core/
│   │   ├── pipeline.py           # 메인 추론 파이프라인
│   │   └── pipeline_optimized.py # 최적화된 버전 🆕
│   │
│   ├── tracking/                 # 차량 추적 🆕
│   │   ├── byte_tracker.py
│   │   └── track_manager.py
│   │
│   ├── violation/                # 위반 판단 🆕
│   │   ├── checker.py            # 규칙 기반 판단
│   │   ├── rules.py              # 위반 규칙 정의
│   │   └── recorder.py           # 위반 기록
│   │
│   ├── processing/               # 후처리 🆕
│   │   ├── clip_extractor.py    # 영상 클립 저장
│   │   ├── masking.py            # 블러/마스킹
│   │   └── roi_manager.py        # 관심 영역
│   │
│   ├── storage/                  # 데이터 저장 🆕
│   │   ├── file_handler.py      # 파일 저장
│   │   └── db_handler.py         # 메타데이터 저장
│   │
│   ├── communication/            # 통신 🆕
│   │   ├── mqtt_client.py       # MQTT 전송
│   │   └── http_client.py        # REST API
│   │
│   ├── monitoring/               # 모니터링 🆕
│   │   ├── metrics.py           # 성능 메트릭
│   │   └── logger.py             # 구조화된 로깅
│   │
│   └── utils/                    # 유틸리티
│       ├── image_utils.py
│       ├── video_utils.py
│       └── config_loader.py
│
├── config/                       # 설정 파일 🆕
│   ├── models.yaml              # 모델 설정
│   ├── pipeline.yaml            # 파이프라인 설정
│   ├── camera.yaml              # 카메라 설정
│   ├── violation_rules.yaml     # 위반 규칙
│   └── classes.json             # 클래스 매핑
│
├── scripts/                      # 실행 스크립트
│   ├── run_main.py              # 메인 실행 🆕
│   ├── run_capture_infer.py     # 기본 추론
│   ├── test_infer_pipeline.py
│   ├── benchmark_models.py      # 벤치마크 🆕
│   ├── export_tensorrt.py       # TRT 변환 🆕
│   └── verify_installation.py   # 설치 검증 🆕
│
├── data/
│   ├── logs/                     # 로그
│   ├── outputs/
│   │   ├── images/              # 스냅샷
│   │   ├── videos/              # 영상 클립
│   │   └── violations/          # 위반 데이터
│   └── temp/                     # 임시 파일
│
├── tests/                        # 테스트 🆕
│   ├── test_detectors.py
│   ├── test_pipeline.py
│   ├── test_tracking.py
│   └── fixtures/
│       └── sample_videos/
│
├── docs/
│   ├── AI_INTEGRATION_GUIDE.md
│   ├── RECOMMENDED_STRUCTURE.md
│   ├── API_REFERENCE.md         # API 문서 🆕
│   └── DEPLOYMENT.md             # 배포 가이드 🆕
│
├── requirements.txt
├── setup.py                      # 패키지 설치 🆕
└── README.md
```

---

## 통합 우선순위

### Priority 1 (필수 - 즉시 통합)
**목표**: 기본 위반 탐지 파이프라인 완성

```
1. PlateDetector (번호판 탐지)
2. ViolationChecker (위반 판단 로직)
3. config/models.yaml (모델 설정)
```

**예상 작업 시간**: 2-3일
**예상 FPS**: 10-12 (최적화 전)

---

### Priority 2 (중요 - 1주일 내)
**목표**: 추적 및 결과 저장

```
4. ByteTracker (차량 추적)
5. ClipExtractor (영상 클립 저장)
6. FileHandler (파일 저장 시스템)
7. OCRProcessor (번호판 OCR)
```

**예상 작업 시간**: 1주
**예상 FPS**: 8-10 (모든 기능 활성화 시)

---

### Priority 3 (개선 - 2주일 내)
**목표**: 성능 최적화 및 안정화

```
8. TensorRT 변환 (모든 모델)
9. Pipeline 최적화 (병렬화)
10. Monitoring 시스템
11. MQTT/HTTP 통신
```

**예상 작업 시간**: 1-2주
**목표 FPS**: 15+ (TensorRT 적용 후)

---

### Priority 4 (선택 - 향후)
**목표**: 고급 기능 및 편의성

```
12. Masking (블러 처리)
13. Multi-camera 지원
14. Web UI/Dashboard
15. 테스트 코드 작성
```

---

## 모델별 통합 계획

### 1. PlateDetector (번호판 탐지)

#### 파일 위치
```
emb/ai_models/plate_detector.py
emb/ai_models/weights/plate_yolov8.pt
```

#### 통합 방법
```python
# pipeline.py에 추가
from emb.ai_models.plate_detector import PlateDetector

class InferencePipeline:
    def __init__(self, cfg):
        self.veh_model = VehicleDetector()
        self.lane_model = LaneATTDetector()
        self.plate_model = PlateDetector()  # 추가

    def infer_loop(self):
        veh_result = self.veh_model.detect(frame)
        lane_result = self.lane_model.detect(frame)

        # 위반 차량이 있을 때만 번호판 탐지
        violation = self._check_violation(veh_result, lane_result)
        if violation:
            crop = frame[y1:y2, x1:x2]  # 차량 영역 크롭
            plate_result = self.plate_model.detect(crop)
```

#### 예상 성능
- 추론 시간: ~20ms (GPU)
- 메모리: +100MB
- FPS 영향: -1 ~ -2 (조건부 실행 시)

---

### 2. ViolationChecker (위반 판단)

#### 파일 위치
```
emb/src/violation/checker.py
emb/config/violation_rules.yaml
```

#### 구현 예시
```python
# emb/src/violation/checker.py
class ViolationChecker:
    def __init__(self, rules_path="emb/config/violation_rules.yaml"):
        self.rules = self._load_rules(rules_path)

    def check(self, vehicle_result, lane_result):
        """
        Returns:
            {
                "violated": bool,
                "type": "lane_change_solid_line" | "speeding" | ...,
                "vehicle_id": int,
                "bbox": [x1, y1, x2, y2],
                "confidence": float
            }
        """
        violations = []

        for vehicle in vehicle_result['vehicles']:
            # 차선 침범 체크
            if self._is_crossing_solid_line(vehicle, lane_result):
                violations.append({
                    "violated": True,
                    "type": "lane_change_solid_line",
                    "vehicle": vehicle,
                    "confidence": 0.9
                })

        return violations

    def _is_crossing_solid_line(self, vehicle, lanes):
        # 규칙 기반 로직 (GPU 안 씀, 빠름)
        pass
```

#### 설정 파일
```yaml
# emb/config/violation_rules.yaml
rules:
  lane_change_solid_line:
    enabled: true
    confidence_threshold: 0.8

  speeding:
    enabled: false  # 추후 구현
    speed_limit_kmh: 60

  wrong_way:
    enabled: false  # 추후 구현
```

---

### 3. ByteTracker (차량 추적)

#### 파일 위치
```
emb/src/tracking/byte_tracker.py
```

#### 통합 방법
```python
# pipeline.py
from emb.src.tracking.byte_tracker import ByteTracker

class InferencePipeline:
    def __init__(self, cfg):
        self.tracker = ByteTracker(fps=15)

    def infer_loop(self):
        veh_result = self.veh_model.detect(frame)

        # 추적 업데이트
        tracked_objects = self.tracker.update(veh_result['vehicles'])
        # tracked_objects: [{"id": 1, "bbox": [...], "conf": 0.9}, ...]

        # 이후 위반 판단 시 vehicle_id 사용
```

#### 예상 성능
- 추론 시간: ~5ms (CPU)
- 메모리: +50MB
- FPS 영향: 거의 없음 (CPU 로직)

---

### 4. OCRProcessor (번호판 OCR)

#### 파일 위치
```
emb/ai_models/ocr_processor.py
```

#### 통합 방법
```python
# emb/ai_models/ocr_processor.py
import easyocr

class OCRProcessor:
    def __init__(self, lang=['ko', 'en']):
        self.reader = easyocr.Reader(lang, gpu=True)

    def detect(self, plate_crop):
        """
        Args:
            plate_crop: 번호판 영역만 크롭된 이미지

        Returns:
            {
                "text": "123가4567",
                "confidence": 0.95
            }
        """
        results = self.reader.readtext(plate_crop)
        if results:
            text = ''.join([r[1] for r in results])
            conf = sum([r[2] for r in results]) / len(results)
            return {"text": text, "confidence": conf}
        return {"text": "", "confidence": 0.0}
```

#### 주의사항
- EasyOCR은 무거움 (~100ms)
- **위반 확정 후에만** 실행 (조건부)
- 별도 스레드에서 비동기 실행 권장

---

### 5. ClipExtractor (영상 클립 저장)

#### 파일 위치
```
emb/src/processing/clip_extractor.py
```

#### 구현 예시
```python
# emb/src/processing/clip_extractor.py
import cv2
from collections import deque

class ClipExtractor:
    def __init__(self, buffer_sec=10, fps=15):
        self.buffer_size = buffer_sec * fps
        self.buffer = deque(maxlen=self.buffer_size)

    def add_frame(self, frame):
        """매 프레임 버퍼에 추가"""
        self.buffer.append(frame.copy())

    def save_clip(self, output_path, duration_sec=20):
        """
        위반 발생 시 호출
        전후 10초 (총 20초) 영상 저장
        """
        frames = list(self.buffer)
        if len(frames) == 0:
            return

        h, w = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(output_path, fourcc, 15, (w, h))

        for frame in frames:
            writer.write(frame)

        writer.release()
        print(f"✅ 클립 저장: {output_path}")
```

---

## 설정 파일 관리

### config/models.yaml
```yaml
# AI 모델 설정
models:
  vehicle_detector:
    type: "yolov8"
    weight_path: "emb/ai_models/weights/yolov8n.pt"
    conf_threshold: 0.5
    iou_threshold: 0.45
    device: "cuda:0"
    use_tensorrt: false  # Phase 3에서 true로 변경

  lane_detector:
    type: "laneatt"
    weight_path: "emb/ai_models/weights/laneatt_r34_culane.pt"
    device: "cuda:0"
    fallback_to_opencv: true

  plate_detector:
    type: "yolov8"
    weight_path: "emb/ai_models/weights/plate_yolov8.pt"
    conf_threshold: 0.6
    iou_threshold: 0.5
    device: "cuda:0"
    conditional_run: true  # 위반 시에만

  ocr_processor:
    type: "easyocr"
    languages: ["ko", "en"]
    device: "cuda:0"
    conditional_run: true
```

### config/pipeline.yaml
```yaml
# 파이프라인 설정
pipeline:
  mode: "realtime"  # realtime | batch | test
  target_fps: 15
  queue_size: 5
  num_threads: 2

camera:
  sensor_id: 0
  width: 1280
  height: 720
  fps: 15
  flip_method: 0

violation:
  rules_path: "emb/config/violation_rules.yaml"
  save_clips: true
  clip_duration_sec: 20
  save_snapshots: true

storage:
  base_path: "emb/data/outputs"
  max_disk_usage_gb: 100
  auto_cleanup: true

monitoring:
  enable_metrics: true
  log_level: "INFO"
  log_to_file: true
```

### config/classes.json
```json
{
  "vehicle_classes": {
    "2": "car",
    "3": "motorcycle",
    "5": "bus",
    "7": "truck"
  },
  "lane_types": {
    "0": "SOLID",
    "1": "DASHED",
    "2": "UNKNOWN"
  },
  "violation_types": {
    "lane_change_solid_line": "실선 차선 변경",
    "speeding": "과속",
    "wrong_way": "역주행"
  }
}
```

---

## 실행 플로우

### Phase 1 (현재)
```python
# emb/scripts/run_capture_infer.py
from emb.src.camera.csi_capture import CsiConfig
from emb.src.core.pipeline import InferencePipeline

cfg = CsiConfig(sensor_id=0, width=1280, height=720, fps=15)
pipeline = InferencePipeline(cfg)
pipeline.run()
```

**기능**:
- 차량 탐지
- 차선 탐지
- 콘솔 출력

---

### Phase 2 (Priority 1-2 완료 후)
```python
# emb/scripts/run_main.py
from emb.src.core.pipeline import InferencePipeline
from emb.src.violation.checker import ViolationChecker
from emb.src.processing.clip_extractor import ClipExtractor
from emb.src.storage.file_handler import FileHandler
from emb.utils.config_loader import load_config

# 설정 로드
config = load_config("emb/config/pipeline.yaml")

# 컴포넌트 초기화
pipeline = InferencePipeline(config)
violation_checker = ViolationChecker(config['violation']['rules_path'])
clip_extractor = ClipExtractor(buffer_sec=10, fps=15)
file_handler = FileHandler(config['storage']['base_path'])

# 메인 루프
for frame in pipeline.run():
    # 프레임 버퍼에 추가
    clip_extractor.add_frame(frame['image'])

    # 위반 체크
    violations = violation_checker.check(
        frame['vehicle_result'],
        frame['lane_result']
    )

    # 위반 발생 시
    for v in violations:
        # 번호판 탐지
        plate_result = pipeline.plate_model.detect(v['crop'])

        # 클립 저장
        clip_path = file_handler.save_clip(
            clip_extractor.get_frames(),
            violation_id=v['id']
        )

        # 메타데이터 저장
        file_handler.save_metadata(v, plate_result)
```

**기능**:
- ✅ 위반 탐지
- ✅ 번호판 인식
- ✅ 영상 클립 저장
- ✅ 메타데이터 저장

---

### Phase 3 (최적화 완료 후)
```python
# emb/scripts/run_main.py (최적화 버전)
from emb.src.core.pipeline_optimized import OptimizedPipeline

# TensorRT 모델 사용
config['models']['vehicle_detector']['use_tensorrt'] = True
config['models']['plate_detector']['use_tensorrt'] = True

pipeline = OptimizedPipeline(config)
pipeline.run()  # 병렬 처리, 비동기 I/O
```

**기능**:
- ✅ TensorRT 가속
- ✅ 멀티스레드 파이프라인
- ✅ 비동기 파일 I/O
- ✅ 실시간 모니터링

---

## 통합 로드맵 타임라인

```
Week 1: Priority 1
├─ PlateDetector 통합
├─ ViolationChecker 구현
├─ config/models.yaml 작성
└─ 통합 테스트 (FPS 10-12)

Week 2: Priority 2
├─ ByteTracker 통합
├─ OCRProcessor 통합
├─ ClipExtractor 구현
├─ FileHandler 구현
└─ 통합 테스트 (FPS 8-10)

Week 3: Priority 3
├─ TensorRT 변환 (모든 모델)
├─ Pipeline 병렬화
├─ 비동기 I/O
└─ 성능 테스트 (목표 FPS 15+)

Week 4: 안정화 및 문서화
├─ 버그 수정
├─ 모니터링 시스템
├─ API 문서 작성
└─ 배포 가이드 작성
```

---

## 다음 액션 아이템

### EMB 팀 (지금 바로)
1. AI 팀에 우선순위 파일 요청
   - `plate_detector.py` + `plate_yolov8.pt`
   - `violation_checker.py` (규칙 로직)
   - `model_spec.yaml` (I/O 명세)

2. 테스트 환경 준비
   - 위반 시나리오 테스트 영상 확보
   - 벤치마크 스크립트 작성
   - 메모리/FPS 모니터링 설정

3. config 디렉토리 생성
   ```bash
   mkdir -p emb/config
   touch emb/config/models.yaml
   touch emb/config/violation_rules.yaml
   ```

### AI 팀 (요청 사항)
1. PlateDetector 전달
   - BaseDetector 상속
   - `detect(frame) -> Dict` 구현
   - 가중치 파일 포함

2. Violation 규칙 정의
   - 차선 침범 판단 로직
   - 입력/출력 형식 명세

3. OCRProcessor 전달
   - EasyOCR wrapper
   - 한글/영문 지원

---

**마지막 업데이트**: 2025-11-04
**버전**: 1.0
