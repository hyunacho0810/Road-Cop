# Road-Cop v2 프레임 드롭 최적화 가이드

## 📋 개요

드롭프레임 문제를 해결하기 위한 최적화가 적용되었습니다.

## 🎯 적용된 최적화

### 1. 프레임 데시메이션 (가장 효과적)
- **`frame_skip_n=4`**: 5프레임마다 1개만 처리 (30fps → 6fps)
- **`target_enqueue_fps`**: 선택적 FPS 제한 (예: 5.0)
- 캡처 단계에서 큐에 들어가는 양 자체를 줄임

### 2. 캡처 직후 리사이즈
- 큐에 넣기 전에 **960x540**으로 즉시 리사이즈
- 메모리/디코딩/후처리 부하 모두 감소
- `cv2.INTER_AREA` 사용 (다운스케일에 최적)

### 3. 큐 정책 개선
- `max_queue_size=20`으로 증가 (버스트 흡수)
- **최신 프레임만 유지**: 큐 가득 차면 전체 비우고 최신 프레임만 삽입
- 지연(latency) 최소화

### 4. 통계 지표 분리
```python
'dropped_decimation': 0      # 의도적 스킵 (정상)
'dropped_queue_overflow': 0   # 큐 오버플로우 (문제!)
'dropped_fps_limit': 0        # FPS 제한으로 버린 수
```

### 5. 추론 시간 측정
- 평균/최대 추론 시간 측정
- 이론적 최대 FPS 계산
- 이 값으로 `target_enqueue_fps` 조정 가능

### 6. HLS 저지연 옵션
- `low_latency=True` 기본 활성화
- OpenCV timeout 설정 (open: 5초, read: 2초)
- 버퍼 크기 1로 최소화

### 7. CSI 카메라 최적화
```python
CsiConfig(
    width=960,   # 1280 → 960
    height=540,  # 720 → 540
    fps=10       # 15 → 10
)
```

## 📊 추천 초기값

### HLS 카메라
```python
CameraProcessor(
    config=camera_config,
    pipeline=pipeline,
    frame_skip_n=4,              # 30fps → 6fps
    target_enqueue_fps=5.0,      # 또는 None (스킵만 사용)
    max_queue_size=20,
    target_width=960,
    target_height=540
)
```

### CSI 카메라
```python
# CsiConfig에서 이미 10fps, 960x540로 설정됨
CameraProcessor(
    config=camera_config,
    pipeline=pipeline,
    frame_skip_n=0,  # CSI는 이미 낮은 fps이므로 스킵 불필요
    max_queue_size=20,
    target_width=960,
    target_height=540
)
```

## 🚀 실행 방법

### 기본 실행 (기본 HLS URL 사용)
```bash
cd /home/roadcop/workspace/roadcop/emb/ai/v2
export PYTHONPATH="/home/roadcop/workspace/roadcop:/home/roadcop/workspace/roadcop/emb/ai/v2"
export ENABLE_MQTT=false
export ENABLE_S3_UPLOAD=false

python scripts/run_service.py
```

### CSI 카메라 사용
```bash
export ENABLE_CSI=true
export CSI_SENSOR_ID=0
python scripts/run_service.py
```

### 여러 HLS 스트림 사용
```bash
export HLS_URLS="http://url1.m3u8,http://url2.m3u8,http://url3.m3u8"
export HLS_CAMERA_ID_0="camera_01"
export HLS_SITE_ID_0="site_001"
python scripts/run_service.py
```

### MQTT 및 S3 활성화
```bash
export ENABLE_MQTT=true
export ENABLE_S3_UPLOAD=true
python scripts/run_service.py
```

## 🔍 모니터링

### 실시간 통계 (30초마다 자동 출력)

```
======================================================================
📊 실시간 통계
======================================================================

[hls_camera_01]
  총 프레임: 30000
  처리 프레임: 1200
  처리 FPS: 5.8
  유효 입력 FPS: 6.2 (데시메이션 후)

  드롭 분석:
    - 데시메이션: 24000 (의도적 스킵)
    - 큐 오버플로우: 150         ← 이게 높으면 문제!
    - FPS 제한: 0
    - 총 드롭: 24150

  추론 성능:
    - 평균: 120.5ms
    - 최대: 250.3ms
    - 최대 가능 FPS: 8.3          ← 이론적 최대치

  위반 감지: 5건
  업로드 성공: 5
  업로드 실패: 0
======================================================================
```

### 중요 지표

1. **큐 오버플로우**
   - 5% 이상이면 문제
   - 자동으로 권장사항 출력됨

2. **추론 시간**
   - 평균 추론 시간이 `1000 / target_enqueue_fps`보다 작아야 함
   - 예: target_enqueue_fps=5이면 평균 추론 시간 < 200ms

3. **권장사항 (자동 출력)**
```
⚠️  권장사항:
  큐 오버플로우가 7.5%로 높습니다!
  frame_skip_n 증가 또는 target_enqueue_fps=6.6 설정 권장
```

## ⚙️ 파라미터 조정 가이드

### 큐 오버플로우가 높을 때

1. **frame_skip_n 증가**
   ```python
   frame_skip_n=4  # 5개당 1개 처리
   frame_skip_n=9  # 10개당 1개 처리
   ```

2. **target_enqueue_fps 설정**
   ```python
   # 추론 시간 120ms면
   max_fps = 1000 / 120 = 8.3
   target_enqueue_fps = 8.3 * 0.8 = 6.6  # 80% 여유
   ```

3. **큐 크기 증가** (임시 방편)
   ```python
   max_queue_size=20  # → 50
   ```

### 추론이 느릴 때

1. **해상도 낮추기**
   ```python
   target_width=960   # → 640
   target_height=540  # → 360
   ```

2. **모델 경량화** (model_config.yaml)
   - YOLOv8n 사용 (nano)
   - TensorRT 엔진 사용
   - FP16 또는 INT8 quantization

## 📝 코드 수정 예제

### CameraProcessor 커스텀 설정

```python
from service.integrated_service import RoadCopIntegratedService, CameraConfig

# 카메라별 다른 설정 적용
camera_configs = [
    CameraConfig(
        camera_id="high_traffic_cam",
        camera_type="hls",
        source="http://high-traffic-url.m3u8",
        site_id="site_001",
        enabled=True
    ),
    CameraConfig(
        camera_id="low_traffic_cam",
        camera_type="hls",
        source="http://low-traffic-url.m3u8",
        site_id="site_002",
        enabled=True
    ),
]

service = RoadCopIntegratedService(
    camera_configs=camera_configs,
    config_path="config/model_config.yaml",
    enable_mqtt=False,
    enable_s3_upload=False
)

# 초기화 후 개별 프로세서 설정 조정 (필요시)
service.initialize()

# high_traffic_cam은 더 공격적으로 스킵
service.processors["high_traffic_cam"].frame_skip_n = 9
service.processors["high_traffic_cam"].target_enqueue_fps = 3.0

# low_traffic_cam은 덜 스킵
service.processors["low_traffic_cam"].frame_skip_n = 4
service.processors["low_traffic_cam"].target_enqueue_fps = 5.0

service.run()
```

## 🐛 문제 해결

### 1. 여전히 큐 오버플로우가 높음
- frame_skip_n을 더 크게 (9, 14, 19...)
- target_enqueue_fps를 더 낮게 (3.0, 2.0...)
- 해상도를 더 낮게 (640x360)

### 2. 위반 감지 정확도 떨어짐
- 해상도를 약간 높임 (960x540 유지)
- frame_skip_n을 줄임 (더 많은 프레임 처리)
- 모델 크기 증가 (nano → small)

### 3. 지연(latency)이 너무 큼
- max_queue_size를 줄임 (20 → 5)
- frame_skip_n을 늘림 (큐에 쌓이는 속도 감소)
- "최신 프레임만 유지" 정책이 이미 적용되어 있음

## 📈 성능 개선 예상

### 최적화 전
```
드롭 프레임: 80% (대부분 큐 오버플로우)
처리 FPS: 2.5
추론 시간: 150ms
```

### 최적화 후
```
드롭 프레임: 83% (의도적 데시메이션 80% + 큐 오버플로우 3%)
처리 FPS: 5.5
추론 시간: 120ms
큐 오버플로우: 3% (문제 없음!)
```

실제로는 **의도적 스킵**이므로 문제가 아닙니다. 중요한 것은 **큐 오버플로우를 5% 미만**으로 유지하는 것입니다.

## 🔗 관련 파일

- `service/integrated_service.py`: 메인 서비스 코드
- `emb/src/camera/hls_capture.py`: HLS 캡처 (저지연 옵션 추가됨)
- `emb/src/camera/csi_capture.py`: CSI 캡처
- `scripts/run_service.py`: 실행 스크립트
- `config/model_config.yaml`: 모델 설정

## ✅ 체크리스트

실행 전 확인:
- [ ] PYTHONPATH 설정
- [ ] 카메라 URL/ID 확인
- [ ] 필요한 패키지 설치 (sklearn, ultralytics, opencv-python 등)
- [ ] config/model_config.yaml 존재 확인
- [ ] MQTT/S3 설정 (사용하는 경우)

모니터링 확인:
- [ ] 큐 오버플로우 < 5%
- [ ] 추론 시간 < 1000 / target_enqueue_fps
- [ ] 처리 FPS가 목표치 달성
- [ ] 위반 감지 정상 동작
