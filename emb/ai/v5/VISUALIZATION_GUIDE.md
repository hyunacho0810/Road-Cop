# 🎨 실시간 모니터링 시각화 가이드

Road-Cop v3의 실시간 모니터링 시각화 기능 설명서입니다.

## 📋 목차
- [시각화 기능 개요](#시각화-기능-개요)
- [시각화 요소](#시각화-요소)
- [사용 방법](#사용-방법)
- [코드 통합 방법](#코드-통합-방법)

---

## 시각화 기능 개요

### 매 프레임마다 표시되는 정보

1. **차량 (Vehicles)**
   - 일반 차량: **초록색 bbox** + Track ID
   - 위반 차량: **빨간색 bbox** + 한국어 위반 사항

2. **횡단보도 (Crosswalks)**
   - **파란색 bbox** + "Crosswalk" 레이블

3. **정지선 (Stoplines)**
   - **노란색 bbox** + "Stopline" 레이블

4. **차선 (Lanes)**
   - **Polyline 형태**로 표시
   - 백색선: **하늘색** (BGR: 255, 255, 0)
   - 황색선: **노란색** (BGR: 0, 255, 255)
   - 실선: 두께 3px
   - 점선: 두께 2px

---

## 시각화 요소

### 1. 일반 차량 (초록색)
```
┌─────────────────┐
│  ID:123         │  ← 초록색 텍스트
│                 │
│   🚗 차량       │
│                 │
└─────────────────┘
  초록색 bbox (2px)
```

### 2. 위반 차량 (빨간색)
```
┌─────────────────────────┐
│ 실선구간 차선변경       │  ← 빨간 배경 + 흰색 텍스트
├─────────────────────────┤
│                         │
│      🚗 위반 차량       │
│                         │
└─────────────────────────┘
     빨간색 bbox (3px)
```

### 3. 위반 유형 한국어 표시

| Type | 표시 텍스트             |
|------|------------------------|
| 1    | 실선구간 차선변경       |
| 2    | 동시 차로변경           |
| 3    | 차선 물기               |
| 4    | 2개 차로 연속변경       |
| 5    | 중앙선 침범             |
| 6    | 정지선 침범             |
| 7    | 꼬리물기                |

---

## 사용 방법

### 1. 비디오 파일로 테스트

```bash
cd ai/v3

# 기본 실행 (화면 표시)
python scripts/test_realtime_visualization.py --video test_data/sample.mp4

# 출력 비디오 저장
python scripts/test_realtime_visualization.py \
  --video test_data/sample.mp4 \
  --output output_visualization.mp4

# 서버 환경 (화면 표시 없이)
python scripts/test_realtime_visualization.py \
  --video test_data/sample.mp4 \
  --output output_visualization.mp4 \
  --no-display
```

### 2. 키보드 컨트롤

- **ESC**: 프로그램 종료
- **SPACE**: 일시정지/재생

---

## 코드 통합 방법

### Python에서 직접 사용

```python
from pipeline.main_pipeline import RoadCopPipeline
import cv2

# Pipeline 초기화
pipeline = RoadCopPipeline(config_path="config/model_config.yaml")

# 비디오 캡처
cap = cv2.VideoCapture("video.mp4")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 프레임 처리
    result = pipeline.process_frame(frame)

    # 시각화 프레임 가져오기
    vis_frame = result.get('visualization', frame)

    # 화면 표시
    cv2.imshow('Monitoring', vis_frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
```

### 웹캠으로 실시간 모니터링

```python
from pipeline.main_pipeline import RoadCopPipeline
import cv2

pipeline = RoadCopPipeline()
cap = cv2.VideoCapture(0)  # 웹캠

while True:
    ret, frame = cap.read()
    if not ret:
        break

    result = pipeline.process_frame(frame)
    vis_frame = result.get('visualization', frame)

    cv2.imshow('Real-time Monitoring', vis_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

### 프레임 스트림 처리 (Jetson용)

```python
from pipeline.main_pipeline import RoadCopPipeline
import cv2

# Pipeline 초기화 (CUDA 사용)
pipeline = RoadCopPipeline(config_path="config/model_config.yaml")

# CSI 카메라 설정 (Jetson)
gst_pipeline = (
    "nvarguscamerasrc ! "
    "video/x-raw(memory:NVMM), width=1280, height=720, framerate=30/1 ! "
    "nvvidconv ! video/x-raw, format=BGRx ! "
    "videoconvert ! video/x-raw, format=BGR ! appsink"
)

cap = cv2.VideoCapture(gst_pipeline, cv2.CAP_GSTREAMER)

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    # 프레임 처리
    result = pipeline.process_frame(frame)

    # 시각화 프레임
    vis_frame = result.get('visualization', frame)

    # 네트워크로 전송하거나 HDMI로 출력
    # ...

cap.release()
```

---

## 시각화 비활성화

시각화가 필요 없는 경우 (성능 향상):

```yaml
# config/model_config.yaml
violation:
  enable_visualization: false  # 시각화 비활성화
```

또는 코드에서:

```python
pipeline = RoadCopPipeline()
pipeline.enable_visualization = False
```

---

## 성능 최적화 팁

### 1. 프레임 스킵
```python
frame_count = 0
skip_frames = 2  # 2프레임마다 1번만 처리

while True:
    ret, frame = cap.read()
    frame_count += 1

    if frame_count % (skip_frames + 1) != 0:
        continue  # 스킵

    result = pipeline.process_frame(frame)
    # ...
```

### 2. 해상도 조정
```python
# 입력 프레임 리사이즈 (처리 속도 향상)
frame_resized = cv2.resize(frame, (1280, 720))
result = pipeline.process_frame(frame_resized)
```

### 3. GPU 가속 활성화
```yaml
# config/model_config.yaml
yolo:
  device: "cuda"  # GPU 사용

lane:
  device: "cuda"  # GPU 사용
```

---

## 커스터마이징

### 색상 변경

[pipeline/main_pipeline.py:484-493](pipeline/main_pipeline.py#L484-L493)에서 색상 수정:

```python
# 차선 색상 변경 예시
if line_color == "황색":
    color = (0, 255, 255)  # 노란색 (BGR)
else:
    color = (255, 255, 0)  # 하늘색 (BGR)
```

### 텍스트 크기/폰트 변경

[pipeline/main_pipeline.py:527-529](pipeline/main_pipeline.py#L527-L529):

```python
font = cv2.FONT_HERSHEY_SIMPLEX
font_scale = 0.7  # 크기 조정
text_thickness = 2  # 두께 조정
```

---

## 문제 해결

### 1. 시각화 프레임이 None인 경우
```python
vis_frame = result.get('visualization')
if vis_frame is None:
    print("시각화가 비활성화되어 있습니다.")
    print("config/model_config.yaml에서 enable_visualization: true로 설정하세요.")
```

### 2. 화면이 표시되지 않는 경우
- GUI 환경이 없는 서버: `--no-display` 옵션 사용
- X11 포워딩 필요: `export DISPLAY=:0`

### 3. FPS가 낮은 경우
- TensorRT 변환 권장 (YOLO, U-Net 모두)
- 해상도 낮추기
- 프레임 스킵 적용

---

## 관련 파일

- **시각화 코드**: [pipeline/main_pipeline.py:432-552](pipeline/main_pipeline.py#L432-L552)
- **테스트 스크립트**: [scripts/test_realtime_visualization.py](scripts/test_realtime_visualization.py)
- **설정 파일**: [config/model_config.yaml](config/model_config.yaml)

---

## 라이선스

MIT License - Road-Cop Project
