# 비정상 주행 탐지 모델 학습

YOLOv8-s 기반 비정상 주행 탐지 모델 학습 프로젝트

## 목차

1. [환경 설정](#환경-설정)
2. [데이터 준비](#데이터-준비)
3. [Baseline 학습](#baseline-학습)
4. [전처리 실험](#전처리-실험)
5. [WandB 연동](#wandb-연동)

---

## 환경 설정

### 필수 패키지 설치

```bash
cd ai
pip install -r requirements.txt
```

### 추가 패키지 (전처리용)

```bash
pip install albumentations opencv-python-headless
```

### WandB 설정

```bash
# WandB 로그인
wandb login

# 또는 API 키 직접 설정
export WANDB_API_KEY="your-api-key"
```

---

## 데이터 준비

### 1. 데이터 구조 확인

원본 데이터 구조:
```
D:\aihub_download\splitted_data\
├── test/  (학습용)
│   ├── data/
│   │   ├── Abnormal/
│   │   │   ├── 01.type1/
│   │   │   ├── 02.type2/
│   │   │   └── ...
│   │   └── Normal/
│   │       ├── 01.type1/
│   │       └── ...
│   └── label/
│       ├── Abnormal/
│       └── Normal/
└── valid/  (검증용)
    ├── data/
    └── label/
```

### 2. YOLO 형식으로 변환

```bash
cd ai/training/scripts
python dataset_converter.py
```

변환 후 구조:
```
D:\aihub_download\yolo_format\
├── train/
│   ├── images/
│   └── labels/
├── valid/
│   ├── images/
│   └── labels/
└── abnormal_driving.yaml
```

---

## Baseline 학습

### 기본 학습 (전처리 없음)

```bash
cd ai/training/scripts
python train_abnormal.py
```

### 학습 파라미터 커스터마이징

`train_abnormal.py`의 `CONFIG` 변수를 수정:

```python
CONFIG = {
    'model_size': 's',      # YOLOv8 크기: n, s, m, l, x
    'epochs': 100,          # 에포크 수
    'batch': 16,            # 배치 크기 (GPU 메모리에 따라 조정)
    'imgsz': 640,           # 이미지 크기
    'lr0': 0.01,            # 초기 학습률
    'patience': 50,         # Early stopping
    'augment': True,        # 데이터 증강
}
```

---

## 전처리 실험

### 사용 가능한 전처리 프리셋

| 프리셋 | 설명 | 적용 기법 |
|--------|------|-----------|
| `none` | 전처리 없음 (Baseline) | - |
| `clahe_only` | CLAHE만 적용 | 대비 향상 |
| `denoise_only` | 노이즈 제거만 적용 | FastNlMeans |
| `sharpen_only` | 선명화만 적용 | Unsharp Mask |
| `night_enhancement` | 야간 영상 개선 | CLAHE + Gamma |
| `rain_fog_enhancement` | 우천/안개 개선 | Dehazing + CLAHE |
| `full_enhancement` | 종합 개선 | CLAHE + Denoise + Sharpen + Gamma |
| `aggressive_enhancement` | 강한 개선 | 모든 기법 강하게 적용 |

### 단일 전처리 실험

```bash
python run_experiments.py --mode single --preset clahe_only --epochs 100
```

### 모든 전처리 프리셋 실험

```bash
python run_experiments.py --mode all --epochs 100 --batch 16
```

### 특정 프리셋들만 실험

```bash
python run_experiments.py --mode custom \
    --presets none clahe_only night_enhancement full_enhancement \
    --epochs 100
```

### 실험 옵션

```bash
python run_experiments.py \
    --mode all \                          # single, all, custom
    --preset none \                       # single 모드에서 사용할 프리셋
    --presets none clahe_only \           # custom 모드에서 사용할 프리셋 목록
    --model-size s \                      # n, s, m, l, x
    --epochs 100 \
    --batch 16 \
    --imgsz 640 \
    --lr0 0.01 \
    --patience 50 \
    --project-name abnormal-driving \
    --no-wandb                            # WandB 비활성화
```

---

## WandB 연동

### 자동 로깅 항목

학습 중 자동으로 WandB에 로깅되는 정보:

- **메트릭**: mAP50, mAP50-95, Precision, Recall, Loss
- **학습 곡선**: 에포크별 성능 변화
- **이미지**: 예측 결과 샘플
- **모델**: Best 모델 가중치
- **설정**: 하이퍼파라미터, 전처리 설정

### WandB 프로젝트 확인

1. https://wandb.ai 접속
2. 프로젝트: `abnormal-driving-detection`
3. 각 실험별 성능 비교 가능

### 실험 비교 방법

1. WandB 대시보드에서 여러 실험 선택
2. "Compare" 버튼 클릭
3. 메트릭 비교 차트 확인
4. 최적의 전처리 조합 선택

---

## 커스텀 전처리 추가

### 새로운 전처리 기법 추가

`preprocessing.py`의 `PreprocessingPipeline` 클래스에 메서드 추가:

```python
@staticmethod
def apply_custom_method(image: np.ndarray, param1: float = 1.0) -> np.ndarray:
    """커스텀 전처리 메서드"""
    # 전처리 로직 구현
    processed = ...
    return processed
```

### 새로운 프리셋 추가

`preprocessing.py`의 `PreprocessingConfig.PRESETS`에 추가:

```python
PRESETS = {
    # ... 기존 프리셋 ...

    'my_custom_preset': {
        'clahe': {'enabled': True, 'clip_limit': 3.0},
        'custom_method': {'enabled': True, 'param1': 1.5},
    },
}
```

---

## 학습 결과 분석

### 모델 저장 위치

```
runs/abnormal-driving-detection/
└── {experiment_name}/
    ├── weights/
    │   ├── best.pt      # 최고 성능 모델
    │   └── last.pt      # 마지막 에포크 모델
    ├── results.png      # 학습 결과 그래프
    ├── confusion_matrix.png
    └── ...
```

### 모델 검증

```python
from ultralytics import YOLO

# 모델 로드
model = YOLO('runs/abnormal-driving-detection/best.pt')

# 검증 실행
metrics = model.val()

print(f"mAP50: {metrics.box.map50}")
print(f"mAP50-95: {metrics.box.map}")
```

### 모델 추론

```python
# 이미지 추론
results = model.predict('path/to/image.jpg', conf=0.25)

# 비디오 추론
results = model.predict('path/to/video.mp4', save=True)
```

---

## 문제 해결

### CUDA Out of Memory

배치 크기 감소:
```bash
python run_experiments.py --batch 8  # 또는 4
```

### 학습 속도가 느림

- 이미지 크기 감소: `--imgsz 416`
- 워커 수 조정: `--workers 4`
- 캐싱 활성화 (메모리 충분 시)

### WandB 연결 오류

```bash
# WandB 재로그인
wandb login --relogin

# 또는 오프라인 모드
export WANDB_MODE=offline
```

---

## 고급 활용

### 다중 GPU 학습

```python
# train_abnormal.py에서 device 설정
device = [0, 1, 2, 3]  # 사용할 GPU ID
```

### 학습 재개

```python
# train_abnormal.py에서 resume 설정
train_args = {
    'resume': True,  # 마지막 체크포인트에서 재개
    # 또는
    'resume': 'runs/abnormal-driving/experiment/weights/last.pt'
}
```

### 하이퍼파라미터 튜닝

```bash
# YOLOv8의 자동 하이퍼파라미터 튜닝
yolo tune model=yolov8s.pt data=abnormal_driving.yaml epochs=100 iterations=300
```

---

## 참고 자료

- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [WandB Documentation](https://docs.wandb.ai/)
- [Albumentations Documentation](https://albumentations.ai/docs/)

---

## 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.
