# 빠른 시작 가이드

비정상 주행 탐지 모델 학습을 위한 단계별 가이드입니다.

---

## 1단계: 환경 설정 (최초 1회)

```bash
# 1. AI 폴더로 이동
cd ai

# 2. 필수 패키지 설치
pip install -r requirements.txt

# 3. WandB 로그인 (선택사항)
wandb login
# API 키를 입력하세요 (https://wandb.ai/authorize 에서 확인)
```

---

## 2단계: 데이터 변환

AIHub JSON 레이블을 YOLO 형식으로 변환합니다.

```bash
# training/scripts 폴더로 이동
cd training/scripts

# 데이터 변환 실행
python dataset_converter.py
```

**예상 출력:**
```
==================================================
AIHub to YOLO Dataset Converter
==================================================

train 데이터셋 변환 시작...
데이터 경로: D:\aihub_download\splitted_data\test\data
레이블 경로: D:\aihub_download\splitted_data\test\label
출력 경로: D:\aihub_download\yolo_format\train
총 XXXX개의 레이블 파일 발견
Converting train: 100%|████████████| XXXX/XXXX

변환 완료: XXXX/XXXX 파일
```

변환 후 데이터 구조:
```
D:\aihub_download\yolo_format\
├── train/
│   ├── images/
│   │   ├── p01_20221103_an1_036_03_0001.png
│   │   └── ...
│   └── labels/
│       ├── p01_20221103_an1_036_03_0001.txt
│       └── ...
├── valid/
│   ├── images/
│   └── labels/
└── abnormal_driving.yaml  ← 이 파일이 생성되어야 함
```

---

## 3단계: Baseline 모델 학습

전처리 없이 기본 성능을 먼저 측정합니다.

```bash
# 여전히 training/scripts 폴더에서
python train_abnormal.py
```

**학습 설정 (train_abnormal.py 내부):**
```python
CONFIG = {
    'model_size': 's',      # YOLOv8-s
    'epochs': 100,          # 100 에포크
    'batch': 16,            # 배치 크기 16 (GPU 메모리에 따라 조정)
    'imgsz': 640,           # 640x640 입력 크기
    'lr0': 0.01,            # 학습률
    'patience': 50,         # Early stopping
    'augment': True,        # YOLO 기본 증강 사용
}
```

**학습 진행 상황:**
```
======================================================================
학습 시작
======================================================================
데이터: D:\aihub_download\yolo_format\abnormal_driving.yaml
모델: YOLOv8-s
에포크: 100
배치 크기: 16
이미지 크기: 640
학습률: 0.01
증강: True
전처리: None (Baseline)
======================================================================

Epoch    GPU_mem   box_loss   cls_loss   dfl_loss  Instances       Size
  1/100      2.5G     1.234     1.567     1.123        123        640
  ...
```

**학습 완료 후:**
- 결과 위치: `runs/abnormal-driving-detection/baseline_yolov8s_YYYYMMDD_HHMMSS/`
- Best 모델: `weights/best.pt`
- WandB: https://wandb.ai/your-username/abnormal-driving-detection

---

## 4단계: 전처리 실험 (선택사항)

Baseline 학습 후, 다양한 전처리 기법을 적용하여 성능 향상을 시도합니다.

### 4-1. 단일 전처리 테스트

```bash
# CLAHE만 적용
python run_experiments.py --mode single --preset clahe_only --epochs 100

# 야간 영상 개선
python run_experiments.py --mode single --preset night_enhancement --epochs 100

# 종합 개선
python run_experiments.py --mode single --preset full_enhancement --epochs 100
```

### 4-2. 여러 전처리 비교

```bash
# 주요 프리셋만 실험 (추천)
python run_experiments.py --mode custom \
    --presets none clahe_only night_enhancement full_enhancement \
    --epochs 100 \
    --batch 16
```

### 4-3. 모든 전처리 프리셋 실험 (시간 소요 큼)

```bash
python run_experiments.py --mode all --epochs 100
```

**실험 진행 상황:**
```
================================================================================
전체 실험 시작 - 총 4개 실험
================================================================================
실험 목록: none, clahe_only, night_enhancement, full_enhancement
================================================================================

[1/4] none 실험 시작...
======================================================================
실험 시작: none_yolov8s_20251027_143000
======================================================================
전처리 프리셋: none
전처리 설정: {}
...

[1/4] none 실험 완료
[2/4] clahe_only 실험 시작...
...
```

**실험 완료 후 요약:**
```
================================================================================
전체 실험 결과 요약
================================================================================

순위  프리셋                     mAP50      mAP50-95   Precision  Recall
--------------------------------------------------------------------------------
1     full_enhancement           0.7856     0.6234     0.7123     0.6890
2     night_enhancement          0.7654     0.6012     0.6987     0.6756
3     clahe_only                 0.7432     0.5890     0.6845     0.6598
4     none                       0.7234     0.5678     0.6712     0.6345
================================================================================

최고 성능: full_enhancement (mAP50: 0.7856)
================================================================================
```

---

## 5단계: 결과 확인

### WandB에서 확인

1. https://wandb.ai 접속
2. 프로젝트: `abnormal-driving-detection` 선택
3. 각 실험의 메트릭 비교
4. 학습 곡선, 예측 결과 이미지 확인

### 로컬에서 확인

```bash
# 학습 결과 폴더 열기
explorer runs/abnormal-driving-detection/

# 또는
cd runs/abnormal-driving-detection/
ls -l
```

**확인할 파일들:**
- `weights/best.pt`: 최고 성능 모델
- `results.png`: 학습 곡선 (loss, mAP 등)
- `confusion_matrix.png`: 혼동 행렬
- `PR_curve.png`: Precision-Recall 곡선
- `val_batch*.jpg`: 검증 샘플 예측 결과

---

## 6단계: 모델 사용

### 이미지 추론

```python
from ultralytics import YOLO

# 모델 로드 (best 모델 경로로 변경)
model = YOLO('runs/abnormal-driving-detection/best_experiment/weights/best.pt')

# 단일 이미지 추론
results = model.predict('path/to/test_image.jpg', conf=0.25)

# 결과 확인
for result in results:
    boxes = result.boxes  # Boxes object
    for box in boxes:
        cls = int(box.cls[0])  # 클래스: 0=normal, 1=abnormal
        conf = float(box.conf[0])  # 신뢰도
        xyxy = box.xyxy[0].tolist()  # 좌표 [x1, y1, x2, y2]

        print(f"Class: {'abnormal' if cls == 1 else 'normal'}, "
              f"Confidence: {conf:.2f}, Box: {xyxy}")
```

### 검증 실행

```python
from ultralytics import YOLO

model = YOLO('runs/abnormal-driving-detection/best_experiment/weights/best.pt')

# 검증 데이터셋에 대해 성능 측정
metrics = model.val(data='D:/aihub_download/yolo_format/abnormal_driving.yaml')

print(f"mAP50: {metrics.box.map50:.4f}")
print(f"mAP50-95: {metrics.box.map:.4f}")
print(f"Precision: {metrics.box.mp:.4f}")
print(f"Recall: {metrics.box.mr:.4f}")
```

---

## 문제 해결

### GPU 메모리 부족

```bash
# 배치 크기 감소
python train_abnormal.py  # CONFIG의 'batch'를 8 또는 4로 변경

# 또는 실험 스크립트에서
python run_experiments.py --mode single --preset none --batch 8
```

### 데이터 경로 오류

`dataset_converter.py` 파일을 열어 경로를 확인하세요:

```python
# 이 경로들이 실제 데이터 위치와 일치하는지 확인
TRAIN_DATA_ROOT = r"D:\aihub_download\splitted_data\test"
VALID_DATA_ROOT = r"D:\aihub_download\splitted_data\valid"
OUTPUT_ROOT = r"D:\aihub_download\yolo_format"
```

### WandB 오류

```bash
# WandB 없이 학습
python run_experiments.py --mode single --preset none --no-wandb
```

### Python 경로 오류

```bash
# 현재 디렉토리를 Python 경로에 추가
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 또는 Windows에서
set PYTHONPATH=%PYTHONPATH%;%CD%
```

---

## 다음 단계

1. **성능 분석**: WandB에서 각 전처리의 효과 분석
2. **하이퍼파라미터 튜닝**: 학습률, 배치 크기, 증강 강도 조정
3. **커스텀 전처리**: `preprocessing.py`에 새로운 기법 추가
4. **앙상블**: 여러 모델의 예측 결합
5. **배포**: 최고 성능 모델을 실제 서비스에 적용

---

## 요약 (TL;DR)

```bash
# 1. 환경 설정
cd ai
pip install -r requirements.txt
wandb login

# 2. 데이터 변환
cd training/scripts
python dataset_converter.py

# 3. Baseline 학습
python train_abnormal.py

# 4. 전처리 실험 (선택)
python run_experiments.py --mode custom \
    --presets none clahe_only full_enhancement \
    --epochs 100

# 5. WandB에서 결과 확인
# https://wandb.ai/your-username/abnormal-driving-detection
```

---

문의사항이나 문제가 있으면 이슈를 등록해주세요!
