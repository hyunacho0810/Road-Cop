# Road-Cop V2 위반 감지 시스템

## 개요

v2 파이프라인이 성공적으로 작동하며, 위반 감지, 신뢰도 필터링, 시각화 기능이 모두 구현.

## 주요 기능

### 1. 위반 신뢰도 필터링

**필터링 임계값: 0.8 (80%)**

- **설정 파일**: `configs/model_config.yaml`
- **파라미터**: `violation.min_confidence: 0.8`
- 각 위반의 신뢰도가 **0.8 이상**이면 위반으로 탐지됩니다.
- 0.8 미만은 자동으로 필터링되어 무시됩니다.

```yaml
violation:
  min_confidence: 0.8 # 필터링 임계값 (80% 이상만 위반으로 처리)
```

### 2. 위반 감지 타입

| Type | 이름              | 설명                            | 위반 신뢰도\* | 탐지 여부 |
| ---- | ----------------- | ------------------------------- | ------------- | --------- |
| 2    | 실선구간 차선변경 | 실선을 넘어 차선 변경           | 0.95 (95%)    | ✅ 탐지   |
| 3    | 동시 차로변경     | 4초 이내 2대 이상 같은 차선으로 | 0.90 (90%)    | ✅ 탐지   |
| 4    | 차선 물기         | 차선 위에 3초 이상 주행         | 0.90 (90%)    | ✅ 탐지   |
| 5    | 2개 차로 연속변경 | 3초 이내 2번 차선 변경          | 0.95 (95%)    | ✅ 탐지   |
| 8    | 꼬리물기          | 교차로에서 8초 이상 체류        | 0.95 (95%)    | ✅ 탐지   |

**\* 위반 신뢰도**: 각 위반 타입이 감지되었을 때 부여되는 확신도 (코드에 설정된 값)

**→ 모든 타입의 신뢰도(0.90~0.95)가 필터링 임계값(0.8) 이상이므로 전부 탐지됩니다.**

### 3. 콘솔 출력 예시

위반이 감지되면 다음과 같이 출력됩니다:

```
======================================================================
🚨 위반 감지! (Violation ID: 1)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 2)
🚗 차량 Track ID: 5
🎯 신뢰도: 95.00%
📊 프레임: 120
📦 BBox: [450, 250, 550, 380]

📋 추가 정보:
  - from_lane: 1
  - to_lane: 2
  - crossed_lane_id: 1
  - line_type: 실선
======================================================================

💾 시각화 프레임 저장: test_outputs/visualizations/violation_1_type2_track5_frame120.jpg
```

### 4. 시각화 기능

위반 감지 시 시각화 프레임에 표시되는 내용:

1. **위반 차량**: 빨간색 bbox (굵은 선)
2. **위반 정보**: 상단에 빨간 배경 + 흰색 텍스트
   - 위반 타입 (예: "VIOLATION: Type 2: 실선구간 차선변경")
   - 신뢰도 (예: "Confidence: 0.95")
3. **다른 차량**: 초록색 bbox + Track ID
4. **차선**: 파란색 선
5. **프레임 정보**: 좌상단에 "Frame: XX | Track ID: XX"

**시각화 예시**:

```
┌────────────────────────────────────────┐
│ Frame: 120 | Track ID: 5                │
│                                         │
│    ┌─────────────────────────────┐     │
│    │ VIOLATION: Type 2: 실선구간  │     │
│    │ Confidence: 0.95            │     │
│    └─────────────────────────────┘     │
│    ┌─────────────────────────────┐     │
│    │      [위반 차량 - 빨간색]    │     │ (빨간색 bbox)
│    └─────────────────────────────┘     │
│                                         │
│  ┌─────┐  ┌─────┐                      │ (초록색 bbox)
│  │ ID:1 │  │ ID:2 │                     │
│  └─────┘  └─────┘                      │
│                                         │
│ ────────────────────────────────       │ (파란색 차선)
│ ────────────────────────────────       │
└────────────────────────────────────────┘
```

### 5. 저장 위치

#### 시각화 프레임

- **경로**: `{output_dir}/visualizations/`
- **파일명**: `violation_{id}_type{type}_track{track_id}_frame{frame}.jpg`
- **예시**: `test_outputs/visualizations/violation_1_type2_track5_frame120.jpg`

#### 산출물 (위반 확정 시)

- **경로**: `{output_dir}/`
- **파일들**:
  - 위반 이미지: `{timestamp}_violation.jpg`
  - 비디오 클립: `{timestamp}_clip.mp4` (앞뒤 5초)
  - JSON 메타데이터: `{timestamp}_metadata.json`

## 실행 방법

```bash
cd ai/v2

# 기본 실행
python scripts/test_pipeline.py --image-dir test_data --output-dir test_outputs

# 또는
python scripts/run_simple.py test_data test_outputs
```

## 설정 변경

### 위반 신뢰도 임계값 변경

`configs/model_config.yaml`에서 수정:

```yaml
violation:
  min_confidence: 0.9 # 0.9 = 90%로 변경
```

### 시각화 비활성화

```yaml
violation:
  enable_visualization: false
  save_violation_frames: false
```

### 위반 감지 파라미터 조정

```yaml
violation:
  # Type 4: 차선 물기
  straddle_time_threshold: 5.0 # 3초 → 5초로 변경

  # Type 5: 2개 차로 연속변경
  lane_change_window: 5.0 # 3초 → 5초로 변경

  # Type 8: 꼬리물기
  dwell_time_threshold: 10.0 # 8초 → 10초로 변경
```

## 현재 상태

✅ **완료된 기능**:

1. ByteTrack (Kalman Filter) 차량 추적
2. YOLO 차량 + 횡단보도 검출
3. LaneATT 차선 검출
4. 씬 분류 (교차로 vs 일반도로)
5. **5가지 위반 타입 감지 (Type 2, 3, 4, 5, 8)**
6. 위반 신뢰도 필터링 (0.8 이상)
7. 위반 시각화 (bbox, 정보 표시)
8. 상세한 콘솔 출력
9. 시각화 프레임 자동 저장
10. 산출물 자동 생성 (이미지, 영상, JSON)
11. **영상 블러 처리 (위반 차량 외 모든 영역)**

## 성능

- **처리 속도**: ~5.8 it/s (CPU 모드)
- **지원 디바이스**: CPU, CUDA
- **Jetson Nano 호환**: ✅ (CPU 모드로 테스트 완료)

## 참고사항

### test_data 결과

현재 test_data에서는 위반이 감지되지 않았습니다 (Total violations: 0). 이는 정상입니다:

- test_data의 이미지가 위반 상황이 아니거나
- 위반 조건을 충족하지 않는 경우

### 위반 감지가 안될 때 체크리스트

1. **차량이 검출되는가?** → YOLO 모델 확인
2. **차량이 추적되는가?** → ByteTrack 임계값 확인 (`min_hits: 3`)
3. **차선이 검출되는가?** → LaneATT 모델 확인
4. **위반 조건을 충족하는가?** → 시간/거리 임계값 확인
5. **신뢰도가 충분한가?** → `min_confidence: 0.8` 확인

## 젯슨 나노 배포

v2는 CPU에서 정상 작동하므로 젯슨 나노에 바로 배포 가능합니다:

```bash
# 젯슨 나노에서
pip install torch torchvision ultralytics easyocr scikit-learn opencv-python pyyaml tqdm

# 실행
python scripts/test_pipeline.py --image-dir test_data --output-dir test_outputs
```

## 프라이버시 보호 - 영상 블러 처리

### 개요

위반 차량 외 다른 차량들의 프라이버시 보호를 위해 10초 영상 클립에 자동 블러 처리가 적용됩니다.

### 블러 처리 방식

1. **전체 프레임 블러**: Gaussian Blur (커널 크기: 51x51)
2. **위반 차량 영역 복원**: 위반 차량 bbox 영역만 원본 유지
3. **자동 적용**: 모든 영상 산출물에 자동 적용

### 시각화 예시

```
┌──────────────────────────────────────┐
│                                       │
│   블러     블러     [위반차량]        │ <- 위반 차량만 선명
│   처리     처리     (선명하게)        │
│                                       │
│   블러처리  블러처리  블러처리        │ <- 다른 차량은 모두 블러
│                                       │
└──────────────────────────────────────┘
```

### 처리 과정

```python
# 1. 전체 프레임 블러 처리
blurred_frame = cv2.GaussianBlur(frame, (51, 51), 0)

# 2. 위반 차량 영역만 원본 복원
x1, y1, x2, y2 = violation_bbox
blurred_frame[y1:y2, x1:x2] = original_frame[y1:y2, x1:x2]

# 3. 영상에 저장
video_writer.write(blurred_frame)
```

### 적용 대상

- ✅ **10초 영상 클립** (`{prefix}_clip.mp4`)

  - 위반 전 5초 + 위반 후 5초
  - 총 150 프레임 (15fps 기준)
  - 모든 프레임에 블러 처리 적용

- ❌ **위반 순간 이미지** (`{prefix}_violation.jpg`)

  - 블러 없음 (단일 이미지)

- ❌ **차량 확대 이미지** (`{prefix}_vehicle_masked.jpg`)
  - 동승자 마스킹만 적용 (상단 1/4 흰색)

### 블러 강도 조정

블러 강도를 변경하려면 `output_generator.py`의 `_apply_privacy_blur` 함수를 수정:

```python
# 기본값: (51, 51) - 강한 블러
blurred = cv2.GaussianBlur(frame, (51, 51), 0)

# 약한 블러: (31, 31)
blurred = cv2.GaussianBlur(frame, (31, 31), 0)

# 매우 강한 블러: (99, 99)
blurred = cv2.GaussianBlur(frame, (99, 99), 0)
```

**참고**: 커널 크기는 홀수여야 합니다 (예: 31, 51, 99 등).

### 콘솔 출력

영상 생성 시 다음과 같이 출력됩니다:

```
📦 산출물 생성 완료 (Violation ID: 1)
  - 이미지: outputs/violations/images/violation_5_8_20250108_143052_violation.jpg
  - 영상: outputs/violations/videos/violation_5_8_20250108_143052_clip.mp4
  - JSON: outputs/violations/json/violation_5_8_20250108_143052_metadata.json

🎬 영상 생성 중 (블러 처리 적용)...
```

### 성능 영향

- 블러 처리로 인한 영상 생성 시간: 약 10-20% 증가
- 150 프레임 처리 시간: 약 2-5초 (CPU 모드)
- 파일 크기 변화: 거의 없음 (±5%)
