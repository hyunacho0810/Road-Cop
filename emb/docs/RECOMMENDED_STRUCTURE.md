(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python -m emb.ai.v5.run_integrated_service
/home/roadcop/workspace/S13P31A302/venv/lib/python3.10/site-packages/matplotlib/projections/__init__.py:63: UserWarning: Unable to import Axes3D. This may be due to multiple versions of Matplotlib being installed (e.g. as a system package and as a pip package). As a result, the 3D projection is not available.
  warnings.warn("Unable to import Axes3D. This may be due to multiple versions of "
======================================================================
🚗 Road-Cop v5 통합 서비스 시작
======================================================================
======================================================================
🚗 Road-Cop v3 초기화
======================================================================
MQTT 연결 실패: timed out
⚠️ MQTT 연결 실패 - 브로커에 접근할 수 없습니다
🔧 BackendClient 초기화 중...
🌐 BackendClient 초기화:
  - API URL: https://roadcop.store/api/v1
  - Device Token: ✅ 설정됨
  - Device ID: 12889
🔧 S3Uploader 초기화 중...
✓ S3 업로드 초기화 완료

[video_test] 카메라 초기화...

======================================================================
🚗 Road-Cop Pipeline 초기화
======================================================================

[1/8] YOLO 검출기 초기화...
차량 모델 로드: emb/ai/v5/checkpoints/car_detect/best_car.engine  (runtime=TensorRT)
횡단보도/정지선 모델 로드: emb/ai/v5/checkpoints/yolo_crosswalk/best.engine  (runtime=TensorRT)
YOLO 듀얼 모델 초기화 완료
  - Device: cuda (arg=0)
  - Conf: 0.3, IoU: 0.5
  - Vehicle classes: {2: 'car', 3: 'motorcycle', 5: 'bus', 7: 'truck'}
  - Crosswalk ID: 4, Stopline ID: 5
  - Every N frames for crosswalk: 5
  - imgsz (vehicle/crosswalk): 640/640

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net 차선 검출기 초기화...
🛣️ TensorRT LaneSeg 모델 로드: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
🛣️ Loading TensorRT U-Net engine: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
[11/19/2025-08:48:25] [TRT] [I] Loaded engine size: 60 MiB
[11/19/2025-08:48:25] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/19/2025-08:48:25] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +59, now: CPU 0, GPU 59 (MiB)
[11/19/2025-08:48:25] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +111, now: CPU 0, GPU 170 (MiB)
  - Input: [1, 3, 360, 640] (idx=0)
  - Output: [1, 5, 360, 640] (idx=1)
✓ TemporalLaneStabilizer 초기화
  - FPS: 15
  - Buffer: 2.0s (30 frames)
  - Confidence threshold: 0.6
✓ FixedCameraLaneStabilizer 초기화
  - Calibration frames: 20
  - Deviation threshold: 50.0px
✓ LaneDetector Ready

[4/8] 씬 분류기 초기화...

[5/8] 위반 핸들러 초기화...
🚦 IntersectionHandler 초기화
  - Dwell time: 5.0초
  - Overlap threshold: 0.3
  - Stopline overlap threshold: 0.1
  - Stopline dwell time: 3.0초
  - 위반 중복 방지 쿨다운: 5.0초
🛣️  NormalRoadHandler 초기화
  - Lane distance: 30.0px
  - Straddle time: 3.0초
  - Lane change window: 3.0초
  - Simultaneous window: 4.0초

[6/8] 위반 추적기 초기화...

[7/8] 프레임 버퍼, 미래 프레임 수집기, 산출물 생성기 초기화...
📦 FrameBuffer 초기화
  - Buffer: 3.0초 (45 프레임)
  - FPS: 15.0
✅ OCR 모델 로드 완료 (device: cuda, attention: False)
✅ LicensePlateDetector 초기화 완료 (device: cuda)
✓ 번호판 검출기 초기화 완료
📁 OutputGenerator 초기화
  - Output dir: outputs/violations

[8/8] 위반 감지 설정:
  - 최소 신뢰도: 0.8
  - 시각화: 활성화

======================================================================
✅ 초기화 완료!
======================================================================

[video_test] 카메라 초기화 중...
[video_test] ✓ 연결 성공
[video_test] ✓ 초기화 완료

▶️ 서비스 시작 (3-Thread 병렬 구조)
[video_test] Capture 스레드 시작
[video_test] Inference 스레드 시작
[video_test] Uploader 스레드 시작
Loading emb/ai/v5/checkpoints/car_detect/best_car.engine for TensorRT inference...
Loading emb/ai/v5/checkpoints/yolo_crosswalk/best.engine for TensorRT inference...
[11/19/2025-08:48:26] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/19/2025-08:48:26] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/19/2025-08:48:26] [TRT] [I] Loaded engine size: 9 MiB
[11/19/2025-08:48:26] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/19/2025-08:48:26] [TRT] [I] Loaded engine size: 8 MiB
[11/19/2025-08:48:26] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/19/2025-08:48:26] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 182 (MiB)
[11/19/2025-08:48:26] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +10, now: CPU 0, GPU 192 (MiB)
[11/19/2025-08:48:26] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +22, now: CPU 0, GPU 192 (MiB)
[11/19/2025-08:48:26] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +1, GPU +9, now: CPU 1, GPU 201 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/car_detect/best_car.engine'
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/yolo_crosswalk/best.engine'
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [32.0, 103.9375, 605.875, 357.625]

⚙️  현재 Pipeline 설정:
   YOLO conf_threshold: 0.3
   Tracker min_hits: 1
   Tracker max_age: 15
   Tracker iou_threshold: 0.2
   Violation min_confidence: 0.8
   Enable visualization: True
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [34.5, 93.875, 607.375, 358.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [35.5, 94.75, 607.0, 358.0]
🚨 꼬리물기 위반 감지!
  - Track ID: 1
  - Frame: 76
  - Dwell time: 5.0초
📹 Clip 생성: 45 past + 0 future = 45 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 96x97 (원본 bbox 대비 확장됨)
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 0)
  - 위반 이미지: violation_1_7_20251119_084829_violation.jpg
  - 4초 영상: violation_1_7_20251119_084829_clip.mp4
  - 차량 크롭: violation_1_7_20251119_084829_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_1_7_20251119_084829_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 1 | Violation ID: 0
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 0 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판: N/A
  - 탐지 시각: 2025-11-18T23:48:31Z
  - 파일 경로:
    ✅ video: violation_1_7_20251119_084829_clip.mp4 (571,882 bytes)
    ✅ sceneImage: violation_1_7_20251119_084829_violation.jpg (78,992 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_1_7_20251119_084829_vehicle_masked.jpg (6,013 bytes)

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 197,
    "status": "PENDING",
    "expiresAt": "2025-11-19T00:48:32.061968Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_197_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T234832Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=c8b85a66ba6cc92f631f339738908247571fa6e874300cdf52e5b2716b225616",
        "s3Key": "2025/12/18/violation_197_video.mp4",
        "fileId": 686,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_197_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T234832Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=58ba4039fe3bec9c4a87e6d56c05cc205324bb509950a3c37a9125881bb797cb",
        "s3Key": "2025/12/18/violation_197_scene.jpg",
        "fileId": 687,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_197_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T234832Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=7c661095b8f5d4a71f3b058997d2dc66c1a557582b09071f09437f7ca3794bc4",
        "s3Key": "2025/12/18/violation_197_plate.jpg",
        "fileId": 688,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_197_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T234832Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=265e0dc2a38ecf3f8159b3455b4d776e444654cf9f8c1b37c2330498a2ad81b7",
        "s3Key": "2025/12/18/violation_197_car.jpg",
        "fileId": 689,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-18T23:48:32.054874Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 197)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 197)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [34.5, 92.625, 608.25, 358.375]
[video_test] ✅ video 업로드 성공: violation_1_7_20251119_084829_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_1_7_20251119_084829_violation.jpg
[video_test] ⚠️  plateImage 파일 없음: None
[video_test] ✅ carImage 업로드 성공: violation_1_7_20251119_084829_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 197)
[video_test] 🎉 업로드 완료 (성공: 3/4)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [40.25, 92.5625, 613.625, 359.0]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [42.25, 89.0, 616.0, 359.375]
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 153
  - Dwell time: 5.1초
🚨 꼬리물기 위반 감지!
  - Track ID: 4
  - Frame: 153
  - Dwell time: 5.1초
📹 Clip 생성: 45 past + 0 future = 45 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 184x210 (원본 bbox 대비 확장됨)
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  저장할 번호판 이미지가 없습니다
📹 Clip 생성: 45 past + 0 future = 45 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 121x156 (원본 bbox 대비 확장됨)
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 1)
  - 위반 이미지: violation_3_7_20251119_084834_violation.jpg
  - 4초 영상: violation_3_7_20251119_084834_clip.mp4
  - 차량 크롭: violation_3_7_20251119_084834_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_3_7_20251119_084834_metadata.json

[video_test] 📦 5가지 산출물 완성 (Violation ID: 2)
  - 위반 이미지: violation_4_7_20251119_084834_violation.jpg
  - 4초 영상: violation_4_7_20251119_084834_clip.mp4
  - 차량 크롭: violation_4_7_20251119_084834_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_4_7_20251119_084834_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 1
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)

[video_test] 🚨 위반 감지 - Type 7 | Track 4 | Violation ID: 2
⏳ 위반 ID 1 산출물 생성 대기 중...
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판: N/A
  - 탐지 시각: 2025-11-18T23:48:35Z
  - 파일 경로:
    ✅ video: violation_3_7_20251119_084834_clip.mp4 (737,251 bytes)
    ✅ sceneImage: violation_3_7_20251119_084834_violation.jpg (82,850 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_3_7_20251119_084834_vehicle_masked.jpg (10,572 bytes)
⚠️  시도 1/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 690, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
⏳ 위반 ID 2 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판: N/A
  - 탐지 시각: 2025-11-18T23:48:35Z
  - 파일 경로:
    ✅ video: violation_4_7_20251119_084834_clip.mp4 (737,251 bytes)
    ✅ sceneImage: violation_4_7_20251119_084834_violation.jpg (83,213 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_4_7_20251119_084834_vehicle_masked.jpg (8,812 bytes)
⚠️  시도 1/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 690, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 764
  처리 프레임: 176
  처리 FPS: 17.58
  입력 FPS: 76.31
  큐 상태
    - frame_queue: 1/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 195
    - FPS 제한: 0
    - 총 드롭: 195
  추론 성능
    - 평균 추론시간: 58.7ms
    - 최대 추론시간: 1586.4ms
  업로드
    - 성공: 3
    - 실패: 2
  위반 감지: 3건
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [46.75, 87.0, 625.25, 359.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [43.0, 83.75, 582.5, 355.875]

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 865
  처리 프레임: 223
  처리 FPS: 11.14
  입력 FPS: 43.20
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 214
    - FPS 제한: 0
    - 총 드롭: 214
  추론 성능
    - 평균 추론시간: 40.7ms
    - 최대 추론시간: 1586.4ms
  업로드
    - 성공: 3
    - 실패: 2
  위반 감지: 3건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 865
  처리 프레임: 223
  처리 FPS: 7.43
  입력 FPS: 28.80
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 214
    - FPS 제한: 0
    - 총 드롭: 214
  추론 성능
    - 평균 추론시간: 40.7ms
    - 최대 추론시간: 1586.4ms
  업로드
    - 성공: 3
    - 실패: 2
  위반 감지: 3건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 865
  처리 프레임: 223
  처리 FPS: 5.57
  입력 FPS: 21.60
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 214
    - FPS 제한: 0
    - 총 드롭: 214
  추론 성능
    - 평균 추론시간: 40.7ms
    - 최대 추론시간: 1586.4ms
  업로드
    - 성공: 3
    - 실패: 2
  위반 감지: 3건
======================================================================

^C
⚠️ Ctrl+C 종료

🛑 서비스 종료 중...
✅ 서비스 종료 완료

 `
