# RoadCop Embedded (EMB)

RoadCop의 EMB 파트는 Jetson Orin Nano 기반 실시간 교통 위반 자동 탐지 시스템입니다.  

CSI 카메라 또는 HLS 스트림, MP4 동영상을 입력받아 차량·횡단보도·정지선·차선 정보를 분석하고, 위반 발생 시 S3에 위반 장면 관련 미디어를 업로드하고 백엔드 서버로 메타데이터를 전송합니다.  

TensorRT 기반 최적화를 통해 엣지 디바이스에서 고성능 추론을 수행합니다.

---

## 의존성

- Jetson Orin Nano (JetPack 6.0)
- Ubuntu 22.04 (Jetson 기본 OS)
- Python 3.10
- OpenCV (GStreamer 빌드 포함)
- TensorRT 8.x
- PyTorch (Jetson용 aarch64 wheel)
- ultralytics (YOLOv8)
- MQTT (Eclipse Mosquitto)
- AWS S3 (Presigned URL 업로드)
- FastAPI Backend 연동

---

## 프로젝트 구조

```
emb/
├── ai/
│ ├── v5/ # 최신 AI 파이프라인 버전
│ │ ├── config/
│ │ │ └── model_config.yaml # 모델 및 파이프라인 설정
│ │ ├── models/ # YOLO, Lane, Tracker 모델
│ │ ├── pipeline/ # 주요 파이프라인 구성 요소
│ │ ├── service/
│ │ │ └── integrated_service.py # 통합 AI 서비스
│ │ ├── run_integrated_service.py # 실행 엔트리포인트
│ │ └── utils/ # 공용 유틸리티
│ └── ... # 과거 버전(v2, v3, v4)
├── src/
│ ├── api/
│ │ └── backend_client.py # FastAPI 서버 업로드 클라이언트
│ ├── camera/
│ │ ├── base_capture.py # 카메라 캡처 인터페이스
│ │ ├── csi_capture_gst.py # CSI 카메라 입력
│ │ └── hls_capture.py # HLS 스트림 입력
│ └── mqtt/
│ └── mqtt_client.py # MQTT 퍼블리셔
├── outputs/ # 테스트 결과 저장
├── .env # 환경 변수
└── requirements.txt
```

---


## 주요 기능

### 1. 실시간 교통 위반 탐지
- 차량 위치 기반 중앙선 침범, 신호위반, 교차로 꼬리물기 등 7가지 위반 주행 탐지
- 횡단보도 및 정지선 YOLO 분석
- LaneATT 기반 차선 인식
- ByteTrack 기반 차량 추적

### 2. 영상/이미지 산출물 생성
- 위반 순간 프레임 캡처
- 위반 전후 프레임 수집 후 클립 생성
- 위반 장면 동영상, 사진, 번호판 등 시각적 근거 생성

### 3. 백엔드 서버 연동
- Presigned URL 방식으로 S3 업로드
- 업로드 완료 시 백엔드에 알림 전송
- CCTV 상태, 헬스 체크 알림 전송 (MQTT)

### 4. CSI / HLS 입력 지원
- CSI(IMX219) 카메라 실시간 스트림
- HLS 네트워크 스트림 (CCTV)
- MP4 동영상 스트림

### 5. TensorRT 최적화
- YOLO 엔진 변환 및 FP16 추론
- GPU 메모리 관리 최적화
- 병렬 모델 추론(ThreadPool)

---

## 기술 스택

- **OpenCV + GStreamer**: 카메라/스트림 처리
- **YOLOv8 TRT Engine**: 차량·횡단보도·정지선 검출
- **LaneATT**: 차선 탐지
- **ByteTrack**: 차량 추적
- **TensorRT**: 고성능 추론 최적화
- **FastAPI**: 위반 업로드 API
- **AWS S3**: 산출물 저장
- **MQTT**: 실시간 장치 통신

---

## 실행 방법

### 1. 가상환경 생성

```
python3 -m venv venv
source venv/bin/activate
```

### 2. 라이브러리 설치
```
pip install -r requirements.txt
Jetson 환경 문제 발생 시 numpy, torch, opencv는 개별 wheel 설치 필요.
```

### 3. .env 파일 생성
```
BACKEND_API_URL=https://roadcop.store/api/v1
DEVICE_TOKEN=*****
DEVICE_ID=12889
MQTT_HOST=broker.emqx.io
MQTT_PORT=1883
AWS_REGION=ap-northeast-2
```

### 4. 통합 서비스 실행
프로젝트 루트에서:
```
python -m emb.ai.v5.run_integrated_service
```
또는

```
cd emb/ai/v5
python run_integrated_service.py
```

### 설정 파일 예시 (model_config.yaml)
```
vehicle_model: "checkpoints/car_detect/best_car.engine"
crosswalk_model: "checkpoints/crosswalk/best_cross.engine"
vehicle_imgsz: 960
crosswalk_imgsz: 640
use_csi_camera: false
hls_url: "http://localhost:8080/live/stream.m3u8"
```

### 개발 환경
* 빠른 테스트
```
python emb/ai/v5/run_integrated_service.py --video test.mp4
```
* 모델 엔진 재빌드
```
python emb/ai/v5/scripts/rebuild_yolo_engines.py
```
### 디버깅 방법
* CSI 카메라 연결 확인
```
sudo i2cdetect -y -r 7
ls /dev/video*
sudo dmesg | grep -i csi
```
* OpenCV GStreamer 파이프라인 테스트
```
gst-launch-1.0 nvarguscamerasrc ! nvoverlaysink
```
### 주의사항
* Jetson은 PyTorch, OpenCV를 공식 wheel로 설치해야 함

* TensorRT 엔진은 Jetson에서 변환해야 최적 성능 보장

* CSI 카메라는 입력 포트, 케이블 방향 필수로 확인

