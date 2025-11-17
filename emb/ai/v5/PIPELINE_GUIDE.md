# 🚗 Road-Cop 파이프라인 가이드

## 📊 전체 플로우

```
[입력] 비디오 프레임
        ↓
[1] YOLO 검출
    ├─ 차량 (car, truck, bus, motorcycle)
    ├─ 횡단보도 (crosswalk)
    └─ 정지선 (stopline)
        ↓
[2] ByteTrack 추적
    └─ 차량별 track_id 부여
        ↓
[3] 씬 분류 (횡단보도 개수로 판단)
        ↓
        ├──────────────────┬──────────────────┐
        ↓                  ↓                  ↓
    [교차로]            [일반도로]       [일반도로+횡단보도]
  (횡단보도 2개+직교)  (횡단보도 0개)    (횡단보도 1개 or 평행)
        ↓                  ↓                  ↓
  Type 6, 7          Type 1~5         Type 1~5 + Type 6
   (정지선+꼬리물기)    (차선위반)        (차선위반+정지선)
        ↓                  ↓                  ↓
        └──────────────────┴──────────────────┘
                         ↓
             [4] 위반 추적 & 중복 제거
                         ↓
             [5] 번호판 인식 + 산출물 생성
```

---

## 🎯 위반 타입 (7가지)

### 📍 **교차로 (Intersection)** - 횡단보도가 직교 패턴
| Type | 위반명 | 조건 |
|------|--------|------|
| **Type 6** | 정지선 침범 | 정지선 overlap 10% 이상 |
| **Type 7** | 꼬리물기 | 횡단보도 내 5초 이상 체류 |

**교차로 판단 기준:**
- 횡단보도 2개: 서로 직교
- 횡단보도 3개: 2개가 평행하고 1개가 직교
- 횡단보도 4개+: 2개씩 2그룹으로 나뉘고 서로 직교

### 📍 **일반도로 (Normal Road)** - 교차로가 아닌 경우
| Type | 위반명 | 조건 |
|------|--------|------|
| **Type 1** | 실선구간 차선변경 | 실선을 넘어 차선 변경 |
| **Type 2** | 동시 차로변경 | 4초 이내 2대 이상 같은 차선으로 |
| **Type 3** | 차선 물기 | 차선 위 3초 이상 주행 |
| **Type 4** | 2개 차로 연속변경 | 3초 이내 2번 차선 변경 |
| **Type 5** | 중앙선 침범 | 노란선 침범, 차량의 1/3 이상 |
| **Type 6*** | 정지선 침범 | 횡단보도 1개 이상일 때 체크 |

*Type 6은 횡단보도가 1개 이상이면 일반도로에서도 체크됩니다.

---

## 📁 프로젝트 구조

```
S13P31A302/ai/v2/
├── 📂 models/                      # 모델 모듈
│   ├── yolo_detector.py            # YOLO 검출 (차량+횡단보도+정지선)
│   ├── lane_detector.py            # 차선 검출 (LaneATT)
│   ├── tracker.py                  # ByteTrack 추적
│   └── best.pt  # 학습된 YOLO 모델 ⭐
│
├── 📂 pipeline/                    # 파이프라인 모듈
│   ├── main_pipeline.py            # 메인 파이프라인 (전체 통합)
│   ├── scene_classifier.py         # 씬 분류 (교차로 vs 일반도로)
│   ├── intersection_handler.py     # 교차로 핸들러 (Type 6, 7)
│   ├── normal_road_handler.py      # 일반도로 핸들러 (Type 1~5)
│   ├── violation_types.py          # 위반 타입 정의 & 추적
│   ├── frame_buffer.py             # 프레임 버퍼 (위반 전후 저장)
│   └── output_generator.py         # 산출물 생성 (이미지/영상/JSON)
│
├── 📂 utils/                       # 유틸리티
│   ├── geometry.py                 # 기하학 계산 (IoU, overlap 등)
│   └── visualization.py            # 시각화 (bbox, 차선 그리기)
│
├── 📂 config/                      # 설정 파일
│   ├── model_config.yaml           # 모델 경로 및 파라미터
│   ├── pipeline_config.yaml        # 파이프라인 설정
│   └── violation_rules.yaml        # 위반 규칙 설정
│
├── 📂 scripts/                     # 실행 스크립트
│   ├── test_pipeline.py            # 파이프라인 테스트
│   └── run_simple.py               # 간단 실행 스크립트
│
└── 📄 VIOLATION_LOGIC.md           # 위반 판단 로직 상세 가이드 ⭐
```

---

## 🔧 핵심 모듈 설명

### 1️⃣ **models/yolo_detector.py**
**역할**: YOLO를 사용한 객체 검출

**클래스 구조**:
```python
0: car
1: truck
2: bus
3: motorcycle
4: crosswalk
5: stopline
```

**반환값**:
```python
vehicles, crosswalks, stoplines = yolo.detect(frame)
```

---

### 2️⃣ **pipeline/main_pipeline.py**
**역할**: 전체 파이프라인 통합 및 실행

**주요 흐름**:
1. YOLO로 검출
2. ByteTrack으로 추적
3. 씬 분류 (교차로 vs 일반도로)
4. 위반 감지
   - 교차로 → `intersection_handler` (Type 7)
   - 일반도로 → `normal_road_handler` (Type 1~6)
5. 위반 추적 & 중복 제거
6. 산출물 생성

---

### 3️⃣ **pipeline/scene_classifier.py**
**역할**: 교차로 vs 일반도로 판단

**판단 기준**:
- 횡단보도 2개: 서로 직교 → 교차로
- 횡단보도 3개: 2개가 평행하고 1개가 직교 → 교차로
- 횡단보도 4개 이상: 2개씩 2그룹으로 나뉘고 서로 직교 → 교차로
- 나머지 → 일반도로

---

### 4️⃣ **pipeline/intersection_handler.py**
**역할**: 교차로 위반 감지 (Type 6: 정지선 침범, Type 7: 꼬리물기)

**Type 6 감지 조건**:
- 횡단보도 1개 이상 (일반도로에서도 체크)
- 정지선과 overlap ≥ 10%

**Type 7 감지 조건**:
- 교차로 (횡단보도 직교 패턴)
- 차량이 횡단보도 영역(intersection_zone) 내에 있음
- overlap_ratio ≥ 30%
- 체류 시간 ≥ 5초

---

### 5️⃣ **pipeline/normal_road_handler.py**
**역할**: 일반도로 위반 감지 (Type 1~5)

**Type 1**: 실선구간 차선변경
- 차량이 실선을 넘어 차선 변경

**Type 2**: 동시 차로변경
- 4초 이내 2대 이상 같은 차선으로 진입

**Type 3**: 차선 물기
- 차선 위 3초 이상 주행

**Type 4**: 2개 차로 연속변경
- 3초 이내 2번 차선 변경

**Type 5**: 중앙선 침범
- 노란 이중선 침범, 차량의 1/3 이상

---

### 6️⃣ **pipeline/violation_types.py**
**역할**: 위반 타입 정의 및 상태 관리

**주요 클래스**:
- `ViolationType`: 위반 타입 Enum (1~7)
- `ViolationEvent`: 위반 이벤트 데이터 클래스
- `ViolationTracker`: 차량별 위반 상태 추적 및 중복 제거

**중복 제거**: 같은 차량, 같은 위반 타입은 5초 이내 중복 무시

---

### 7️⃣ **pipeline/output_generator.py**
**역할**: 위반 산출물 생성

**생성 파일**:
1. 위반 순간 이미지 (위반 차량 외 블러 처리)
2. 10초 영상 클립 (위반 전후 5초, 위반 차량 외 블러 처리)
3. 차량 확대 이미지 (왼쪽 위 1/4 동승자 마스킹)
4. 번호판 확대 이미지 (YOLO 검출 후 crop)
5. JSON 메타데이터 (번호판 번호 포함)

**번호판 인식 프로세스**:
1. 차량 확대 이미지에서 YOLO로 번호판 영역 검출
2. 검출된 번호판 영역 crop
3. CRNN 기반 커스텀 OCR 모델로 번호판 문자 인식
4. 번호판 이미지 저장 + JSON에 번호 기록

---

## 🛠️ 설정 파일

### **config/model_config.yaml**
```yaml
yolo:
  vehicle_model_path: "checkpoints/car_detect_best_car.pt"  # 차량 검출 (COCO)
  crosswalk_model_path: "checkpoints/yolo_crosswalk/best.pt"  # 횡단보도/정지선
  device: "cuda"
  conf_threshold: 0.3

lane:
  model_path: "checkpoints/line_detect/lane_seg_epoch40.pt"
  device: "cuda"

license_plate:
  model_path: "checkpoints/license_plate_detect/kr_license_plate_detector.pt"
  device: "cuda"
  conf_threshold: 0.25

tracker:
  iou_threshold: 0.3
  max_age: 30
  min_hits: 3

video:
  fps: 15.0
```

---

## 🚀 실행 방법

### 1️⃣ **파이프라인 테스트**
```bash
cd S13P31A302/ai/v4
python scripts/test_pipeline.py
```

### 2️⃣ **영상 처리**
```python
from pipeline.main_pipeline import RoadCopPipeline

# 파이프라인 초기화
pipeline = RoadCopPipeline(config_path="config/model_config.yaml")

# 비디오 처리
video_path = "test_video.mp4"
violations = pipeline.process_video(video_path)

print(f"감지된 위반: {len(violations)}건")
```

---

## 📝 주요 데이터 흐름

### **YOLO → Pipeline**
```python
# models/yolo_detector.py
vehicles, crosswalks, stoplines = yolo.detect(frame)

# pipeline/main_pipeline.py
result['vehicles'] = vehicles      # 차량 리스트
result['crosswalks'] = crosswalks  # 횡단보도 리스트
result['stoplines'] = stoplines    # 정지선 리스트
```

### **Pipeline → Handlers**
```python
# 교차로 모드
if scene_type == "intersection":
    viols = intersection_handler.process_frame(tracks, intersection_zone, frame_idx)

# 일반도로 모드
else:
    viols = normal_road_handler.process_frame(tracks, lanes, frame_idx, stoplines)
```

### **Handlers → Violation Tracker**
```python
# pipeline/violation_types.py
for viol in violations:
    violation_tracker.add_violation(
        track_id=viol['track_id'],
        violation_type=viol['violation_type'],
        frame_idx=viol['frame_idx'],
        bbox=viol['bbox']
    )
```

---

## 📚 상세 문서

### 🔍 **위반 판단 로직 상세 가이드**
각 위반 타입별 상세한 판단 로직, 알고리즘, 파라미터는 **[VIOLATION_LOGIC.md](VIOLATION_LOGIC.md)**를 참고하세요.

**포함 내용**:
- Type 1~7 각각의 상세 판단 조건
- 핵심 알고리즘 (차선 변경 감지, 상태 추적 등)
- 주요 유틸리티 함수 설명
- 파라미터 요약표

---

## ✅ 체크리스트

### 필수 파일
- [x] `checkpoints/car_detect_best_car.pt` - 차량 검출 YOLO 모델 (COCO)
- [x] `checkpoints/yolo_crosswalk/best.pt` - 횡단보도/정지선 검출 YOLO 모델
- [x] `checkpoints/line_detect/lane_seg_epoch40.pt` - 차선 검출 모델 (U-Net Segmentation)
- [x] `checkpoints/license_plate_detect/kr_license_plate_detector.pt` - 번호판 검출 YOLO 모델
- [x] `config/model_config.yaml` - 설정 파일

### 구현 완료
- [x] Type 1: 실선구간 차선변경
- [x] Type 2: 동시 차로변경
- [x] Type 3: 차선 물기
- [x] Type 4: 2개 차로 연속변경
- [x] Type 5: 중앙선 침범
- [x] Type 6: 정지선 침범
- [x] Type 7: 꼬리물기

---

## 🎉 정리

**Road-Cop 파이프라인은 7가지 위반 타입을 모두 감지합니다:**

- **교차로** (횡단보도 직교 패턴): Type 6 (정지선 침범) + Type 7 (꼬리물기)
- **일반도로** (교차로 아닌 경우): Type 1~5 (차선 위반)
  - 횡단보도 1개 이상이면 Type 6 (정지선 침범)도 체크

모든 모듈이 통합되어 있으며, 새로 학습한 YOLO 모델(crosswalk + stopline)을 사용하여 정확한 위반 감지가 가능합니다.

---

**작성 일시**: 2025-11-11
**버전**: 2.0
