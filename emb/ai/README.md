# Road-Cop AI 시스템

CCTV 기반 실시간 교통 위반 자동 탐지 시스템

---

## 1. 모델 아키텍처

Road-Cop AI는 5개의 딥러닝 모델을 파이프라인 방식으로 연결하여 교통 위반을 탐지합니다.

### 1.1 차량 검출 (Vehicle Detection)

**모델**: YOLOv8 기반 객체 검출

**클래스**: COCO 사전학습 모델 활용

- car
- motorcycle
- bus
- truck
- **toy_car** (커스텀 라벨)

**특징**:

- COCO 데이터셋 기반 사전학습 모델에 우리 프로젝트의 모형 차량을 새로운 라벨로 등록
- 실시간 처리를 위한 YOLOv8 경량화 모델 활용
- Confidence threshold: 0.3

**파일**: [yolo_detector.py](v5/models/yolo_detector.py)

---

### 1.2 차선 검출 (Lane Detection)

**모델**: U-Net 기반 Segmentation

**배경 및 문제점**:

- 기존 차선 인식 모델(LaneATT)은 블랙박스 영상으로 학습되어 있음
- CCTV 시점에서는 차선 검출 정확도가 현저히 낮음
- CCTV의 높은 시점(bird's eye view)과 블랙박스의 낮은 시점(driver's view) 차이

**해결 방안**:

#### 1️⃣ IPM (Inverse Perspective Mapping) 시점 변환

- 데이터셋에 IPM을 적용하여 CCTV 시점으로 변환
- 상단 카메라 시점을 시뮬레이션

#### 2️⃣ U-Net Segmentation 모델 학습

- Encoder-Decoder 구조로 차선 픽셀 단위 분류
- 5개 클래스: background, white_solid, white_dotted, yellow_solid, yellow_dotted
- **성능 개선**: LaneATT 대비 Centerline ALE **52% 개선** (111.859px → 53.659px)

#### 3️⃣ Mask to Polyline 변환

- Segmentation 결과를 polyline으로 변환
- Column-wise centerline 샘플링
- Y축 기준 다항식 피팅 (x = f(y))
- 연속 점 사이 기울기 제한으로 노이즈 제거

---

**문제점**:

- 매 프레임마다 모델을 실행하면 차량, 그림자 등이 횡단보도를 가려 차선이 떨림
- CCTV는 고정되어 있으므로 차선 위치는 변하지 않아야 함

**해결책**:

**a) 시간적 안정화 모듈** ([lane_stabilizer.py](v5/utils/lane_stabilizer.py:17-262))

- 여러 프레임의 차선 정보를 버퍼링
- 영상 길이에 따라 **적응적 버퍼 크기** 설정:
  - 10초 미만 영상: 2초 버퍼 (30 프레임)
  - 1분 미만 영상: 3초 버퍼 (45 프레임)
  - 긴 영상: 5초 버퍼 (75 프레임)
- 공간적 클러스터링으로 같은 차선끼리 그룹화 후 평균화

**b) 고정 CCTV 기준 차선** ([lane_stabilizer.py](v5/utils/lane_stabilizer.py:265-444))

- 영상 초반 20프레임으로 **자동 캘리브레이션**
- 차량이 차선을 가려도 기준 차선 활용
- 편차가 50픽셀 이상이면 기준 차선 사용
- **적응형 캐싱**: 캘리브레이션 완료 후 검증 주기(10프레임)마다만 모델 호출
  - **GPU 사용량 90% 감소** (매 프레임 → 10프레임당 1회)

**파일**: [lane_detector.py](v5/models/lane_detector.py)

---

### 1.3 횡단보도 & 정지선 검출 (Crosswalk & Stopline Detection)

**모델**: YOLOv8 기반 객체 검출

**클래스**: 커스텀 학습

- crosswalk (횡단보도)
- stopline (정지선)

**데이터셋**:

- 3,000개 이미지 수동 라벨링
- 새로운 라벨로 등록하여 학습

**특징**:

- 교차로/일반도로 판별을 위한 횡단보도 검출
- 정지선 침범 위반 감지를 위한 정지선 검출
- Confidence threshold: 0.3

**파일**: [yolo_detector.py](v5/models/yolo_detector.py)

---

### 1.4 번호판 검출 (License Plate Detection)

**모델**: YOLOv8 기반 객체 검출

**데이터셋**: [CCTV 기반 차량정보 및 교통정보 계측 데이터](https://aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&dataSetSn=71573)

**기능**: 위반 차량의 번호판 영역 탐지 후 Crop 하여 저장

**문제점**: 

- 학습 데이터와 실데이터 불일치로 인한 성능 저하

- 현재 번호판 탐지 모델은 CCTV 시점처럼 멀리 떨어진 차량 이미지를 중심으로 학습하였으나 실제 서비스 환경에서는 차량 영역이 Crop 된 근거리 이미지가 입력 
- 이로 인해 멀리 있는 번호판은 잘 잡지만, 근거리 차량 번호판은 탐지를 실패하는 현상이 발생.

**개선**:
    
- 차량 번호판 Crop 이미지 데이터를 활용한 모델 파인튜닝
  1. 실제 처리 데이터(차량 Crop 이미지) 기반으로 추가 파인튜닝 진행

  2. 모델이 근거리 번호판 특징까지 학습할 수 있도록 도메인 보정(domain adaptation)

  3. Crop 기반 학습 비중을 늘려 실제 서비스 환경에 대한 적응력 강화

- 근거리 번호판 탐지 Recall 상승

---

### 1.5 번호판 OCR (License Plate OCR)

**모델**: CRNN (Convolutional Recurrent Neural Network)

**데이터셋**: [자동차 차종/연식/번호판 인식용 영상](https://aihub.or.kr/aihubdata/data/view.do?currMenu=115&topMenu=100&aihubDataSe=data&dataSetSn=172)

**기능**: 한국 번호판 이미지에서 텍스트 인식

**학습 과정**:

- 한국 번호판에 적합한 모델을 위해 문자 클래스를 맞추어 정의하여 학습을 진행했습니다. 
    ```
    입력 이미지 (128x64)
        ↓
    [CNN] VGG-style (특징 추출)
        ↓
    [RNN] Bidirectional LSTM (시퀀스 학습)
        ↓
    [FC] Fully Connected + CTC Loss
        ↓
    출력 텍스트 (예: "12가3456")
    ```

**성능 개선**:

데이터 증강을 추가로 진행하여 성능을 높였습니다.

```
정확도: 87.18%  → 88.51%  ⬆️
문자 단위 정확도: 95.13%  → 96.36% ⬆️
```



---

## 2. 파이프라인 구조

Road-Cop AI 파이프라인은 다음 순서로 동작합니다.

```
[입력 프레임]
    ↓
[1] YOLO 차량 검출
    ↓
[2] YOLO 횡단보도/정지선 검출
    ↓
[3] ByteTrack 차량 추적
    ↓
[4] 씬 분류 (교차로 vs 일반도로)
    ├─ 교차로 (횡단보도 4개 이상)
    │   ↓
    │  [5-A] Type 6: 정지선 침범 탐지
    │   ↓
    │  [6-A] Type 7: 꼬리물기 탐지
    │
    └─ 일반도로 (횡단보도 3개 이하)
        ↓
       [5-B] U-Net 차선 검출
        ↓
       [6-B] Type 1~5: 차선 위반 탐지
        ↓
       [7-B] Type 6: 정지선 침범 탐지 (횡단보도 1개 이상)

[위반 감지 시]
    ↓
[8] 번호판 검출 + OCR
    ↓
[9] 산출물 생성 (이미지, 영상, JSON)
```

**파일**: [main_pipeline.py](v5/pipeline/main_pipeline.py)

---

## 3. 위반 감지 로직

도로교통법 및 실제 CCTV 환경을 고려하여 7가지 위반 유형을 정의하고 탐지합니다.

### 3.1 Type 1: 실선구간 차선변경

**법령 근거**: 도로교통법 제19조 (차로 통행)

**탐지 로직**:

1. 차량의 하단 중심점을 기준으로 현재 차로 판별
2. 이전 프레임과 비교하여 차선 변경 감지
3. 넘은 차선이 실선(white_solid, yellow_solid)인지 확인
4. 실선을 넘었다면 위반으로 판정

**신뢰도**: 0.95

**파일**: [normal_road_handler.py](v5/pipeline/normal_road_handler.py:138-160)

---

### 3.2 Type 2: 동시 차로변경

**법령 근거**: 도로교통법 제19조 제3항 (안전거리 확보)

**탐지 로직**:

1. 모든 차선 변경 이벤트를 시간순으로 기록
2. 4초 이내에 2대 이상의 차량이 같은 차선으로 변경했는지 확인
3. `from_lane`과 `to_lane`이 동일한 경우 위반으로 판정

**신뢰도**: 0.85

**시간 윈도우**: 4초

**파일**: [normal_road_handler.py](v5/pipeline/normal_road_handler.py)

---

### 3.3 Type 3: 차선 물기

**법령 근거**: 도로교통법 제13조 (차마의 통행)

**탐지 로직**:

1. 차량 중심점과 가장 가까운 차선까지의 거리 계산
2. 거리가 임계값(30px) 이하이면 "차선 위"로 판단
3. 차선 위 상태가 3초 이상 지속되면 위반으로 판정
4. 지속 시간이 경과할 때마다 위반 이벤트 생성 (중복 가능)

**신뢰도**: 0.90

**거리 임계값**: 30px  
**시간 임계값**: 3초

**파일**: [normal_road_handler.py](v5/pipeline/normal_road_handler.py:178-215)

---

### 3.4 Type 4: 2개 차로 연속변경

**법령 근거**: 도로교통법 시행규칙 제6조 (방법 및 신호)

**탐지 로직**:

1. 차량의 차선 변경 이력 추적
2. 3초 이내에 2번의 차선 변경이 발생했는지 확인
3. 두 차선 변경의 `to_lane`이 서로 다른 경우 위반으로 판정
   - 예: Lane 1 → Lane 2 → Lane 3

**신뢰도**: 0.90

**시간 윈도우**: 3초

**파일**: [normal_road_handler.py](v5/pipeline/normal_road_handler.py)

---

### 3.5 Type 5: 중앙선 침범

**법령 근거**: 도로교통법 제13조 (차마의 통행)

**탐지 로직**:

1. 검출된 차선 중 황색 실선(yellow_solid) 탐색
2. 차량 bbox와 황색 실선의 교차 여부 확인
3. 차량 너비의 1/3 이상이 황색 실선을 넘었는지 계산
4. 침범 비율이 임계값 이상이면 위반으로 판정

**신뢰도**: 0.95

**침범 비율 임계값**: 0.33 (차량 너비의 1/3)

**파일**: [normal_road_handler.py](v5/pipeline/normal_road_handler.py)

---

### 3.6 Type 6: 정지선 침범

**법령 근거**: 도로교통법 제5조 (신호기가 표시하는 신호 또는 지시)

**탐지 로직**:

1. 정지선(stopline) 검출 결과 확인
2. 차량 bbox와 정지선 bbox의 overlap 비율 계산
3. Overlap이 10% 이상이면 침범으로 판정
4. 횡단보도 1개 이상: 일반도로에서도 체크
5. 횡단보도 4개 이상(교차로): 교차로 모드에서 체크

**신뢰도**: 0.90

**Overlap 임계값**: 0.1 (10%)

**파일**: [intersection_handler.py](v5/pipeline/intersection_handler.py:167-200)

---

### 3.7 Type 7: 꼬리물기

**법령 근거**: 도로교통법 제24조 (교차로 통행방법)

**탐지 로직**:

1. 횡단보도 4개 이상 검출 시 교차로로 분류
2. 횡단보도 bbox들의 평행/수직 관계 분석하여 교차로 영역 추정
3. 차량이 교차로 영역 내부에 진입한 시간 기록
4. 교차로 내부 체류 시간이 5초 이상이면 위반으로 판정
5. 체류 시간이 경과할 때마다 위반 이벤트 생성 (중복 가능)

**신뢰도**: 0.95

**체류 시간 임계값**: 5초  
**Overlap 임계값**: 0.3 (30%)

**파일**: [intersection_handler.py](v5/pipeline/intersection_handler.py:103-165)

---

## 4. 주요 기술 특징

### 4.1 CCTV 최적화

- **IPM 시점 변환**: 블랙박스 데이터셋을 CCTV 시점으로 변환
- **고정 카메라 안정화**: 캘리브레이션 후 기준 차선 캐싱
- **적응형 캐싱**: 검증 주기마다만 모델 호출 (GPU 사용량 90% 감소)

### 4.2 실시간 처리

- **ByteTrack**: 빠르고 정확한 차량 추적
- **경량화 모델**: YOLOv8 Small 모델 활용
- **병렬 처리**: 듀얼 YOLO 모델 동시 실행

### 4.3 법령 기반 탐지

- **도로교통법 준수**: 법령 근거를 바탕으로 한 위반 정의
- **실무 적용 가능**: CCTV 환경 특성을 고려한 임계값 설정
- **중복 탐지 방지**: 5초 이내 동일 위반 필터링

### 4.4 커스텀 데이터셋

- **모형 차량**: 프로젝트 환경에 맞는 toy_car 라벨 추가
- **횡단보도/정지선**: 3,000개 이미지 수동 라벨링
- **차선 Segmentation**: IPM 시점 변환 데이터셋 구축

---

## 5. 파일 구조

```
ai/v5/
├── models/
│   ├── yolo_detector.py          # 차량 + 횡단보도/정지선 검출
│   ├── lane_detector.py          # U-Net 차선 검출
│   └── tracker.py                # ByteTrack 추적기
├── pipeline/
│   ├── main_pipeline.py          # 메인 파이프라인
│   ├── scene_classifier.py       # 씬 분류 (교차로/일반도로)
│   ├── normal_road_handler.py    # 일반도로 위반 탐지 (Type 1~5)
│   ├── intersection_handler.py   # 교차로 위반 탐지 (Type 6~7)
│   ├── violation_types.py        # 위반 타입 정의
│   ├── frame_buffer.py           # 프레임 버퍼
│   ├── output_generator.py       # 산출물 생성
│   └── detection_ocr.py          # 번호판 검출 + OCR
├── utils/
│   ├── geometry.py               # 기하학 유틸리티
│   ├── lane_stabilizer.py        # 차선 안정화
│   └── polyline_converter.py     # Mask to Polyline 변환
└── config/
    └── model_config.yaml         # 모델 설정
```

---

## 6. 성능 지표

- **차량 검출 정확도**: mAP 0.85+
- **차선 검출 정확도**: IoU 0.864
- **번호판 인식 정확도**: mAP50 0.8972
- **번호판 인식 정확도**: Accuracy 88.51%

---

## 7. 산출물

위반 감지 시 다음 산출물이 자동 생성됩니다:

1. **위반 순간 이미지** (violation_image.jpg)

   - 위반 차량 강조 표시

2. **4초 영상 클립** (video_clip.mp4)

   - 위반 전 2초 + 위반 후 2초
   - 프레임 버퍼 활용

3. **JSON 메타데이터** (violation_data.json)

   - 위반 정보 (유형, 시간, 신뢰도)
   - 차량 정보 (번호판, bbox)
   - 증거 프레임 인덱스

4. **차량 확대 이미지** (vehicle_crop.jpg)

   - 위반 차량 crop

5. **번호판 확대 이미지** (plate_crop.jpg)
   - 번호판 crop

---

## 8. 사용 방법

### 8.1 환경 설정

```bash
cd ai/v5
pip install -r requirements.txt
```

### 8.2 모델 다운로드

체크포인트 파일을 다음 경로에 배치:

- `checkpoints/yolo/vehicle_detect/yolov8s.pt`
- `checkpoints/yolo/crosswalk_stopline/best.pt`
- `checkpoints/lane_detect/lane_seg_epoch40.pt`
- `checkpoints/license_plate_detect/kr_license_plate_detector.pt`
- `checkpoints/ocr/crnn_ocr_model.pth`

### 8.3 실행

```bash
python scripts/run_simple.py --input <video_path>
```

---

## 9. 참고 자료

- **도로교통법**: [국가법령정보센터](https://law.go.kr)
- **YOLOv8**: [Ultralytics](https://github.com/ultralytics/ultralytics)
- **U-Net**: [Original Paper](https://arxiv.org/abs/1505.04597)
- **ByteTrack**: [Original Paper](https://arxiv.org/abs/2110.06864)
- **IPM**: [Inverse Perspective Mapping](https://en.wikipedia.org/wiki/Inverse_perspective_mapping)
- **한국 자동차 번호판 체계**: [관련 법률](https://m.blog.naver.com/mumasa/223014415268)



---

**© 2025 Road-Cop Team**
