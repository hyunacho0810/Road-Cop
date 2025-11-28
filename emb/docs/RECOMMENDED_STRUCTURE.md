roadcop@roadcop-desktop:~$ cd workspace/S13P31A302/
roadcop@roadcop-desktop:~/workspace/S13P31A302$ source venv/bin/activate
(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python -m emb.ai.v5.run_cctv_12889
/home/roadcop/workspace/S13P31A302/venv/lib/python3.10/site-packages/matplotlib/projections/__init__.py:63: UserWarning: Unable to import Axes3D. This may be due to multiple versions of Matplotlib being installed (e.g. as a system package and as a pip package). As a result, the 3D projection is not available.
  warnings.warn("Unable to import Axes3D. This may be due to multiple versions of "
======================================================================
🚗 Road-Cop v5 - CCTV 12889 (남강전화국 사거리)
======================================================================
📹 CCTV ID: 12889
🎬 Video Path: /home/roadcop/workspace/S13P31A302/emb/tests/fixtures/new2.mp4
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

🔍 [DEBUG] 세션 기본 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json"
}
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
  - Vehicle Conf: 0.35, Crosswalk Conf: 0.2, IoU: 0.5
  - Vehicle classes: {2: 'car', 3: 'motorcycle', 5: 'bus', 7: 'truck'}
  - Crosswalk ID: 4, Stopline ID: 5
  - Every N frames for crosswalk: 5
  - imgsz (vehicle/crosswalk): 640/640

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net 차선 검출기 초기화...
🛣️ TensorRT LaneSeg 모델 로드: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
🛣️ Loading TensorRT U-Net engine: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
[11/28/2025-13:17:13] [TRT] [I] Loaded engine size: 60 MiB
[11/28/2025-13:17:13] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/28/2025-13:17:13] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +59, now: CPU 0, GPU 59 (MiB)
[11/28/2025-13:17:13] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +111, now: CPU 0, GPU 170 (MiB)
  - Input: [1, 3, 360, 640] (idx=0)
  - Output: [1, 5, 360, 640] (idx=1)
✓ FixedCameraLaneStabilizer 초기화
  - Calibration frames: 15
  - Deviation threshold: 80.0px
  - Min lane count: 2 (차량 간섭 필터)
✓ LaneDetector Ready

[4/8] 씬 분류기 초기화...

[5/8] 위반 핸들러 초기화...
🚦 IntersectionHandler 초기화
  - Dwell time: 3.0초
  - Overlap threshold: 0.2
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
  - Buffer: 5.0초 (75 프레임)
  - FPS: 15.0
✅ OCR 모델 로드 완료 (device: cuda, attention: False)
✅ LicensePlateDetector 초기화 완료 (device: cuda)
✓ 번호판 검출기 초기화 완료
📁 OutputGenerator 초기화
  - Output dir: outputs/violations

[8/8] 위반 감지 설정:
  - 최소 신뢰도: 0.8
  - 시각화: 활성화
  - 차선 검출 주기: 3프레임마다 (약 0.20초)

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
[11/28/2025-13:17:16] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/28/2025-13:17:16] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/28/2025-13:17:16] [TRT] [I] Loaded engine size: 8 MiB
[11/28/2025-13:17:16] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/28/2025-13:17:16] [TRT] [I] Loaded engine size: 9 MiB
[11/28/2025-13:17:16] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/28/2025-13:17:16] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +12, now: CPU 0, GPU 182 (MiB)
[11/28/2025-13:17:16] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +10, now: CPU 0, GPU 192 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/car_detect/best_car.engine'
[11/28/2025-13:17:16] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +16, now: CPU 0, GPU 192 (MiB)
[11/28/2025-13:17:16] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +1, GPU +9, now: CPU 1, GPU 201 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/yolo_crosswalk/best.engine'
🔒 [Scene] 교차로 모드 확정! (횡단보도 2개 검출)
🔄 Scene 전환: normal_road → intersection (frame=0)
  ⚠️  교차로 진입: 차선 정보 초기화

⚙️  현재 Pipeline 설정:
   YOLO conf_threshold: N/A
   Tracker min_hits: 3
   Tracker max_age: 20
   Tracker iou_threshold: 0.3
   Violation min_confidence: 0.8
   Enable visualization: True
🎯 횡단보도/정지선 고정 완료 (frame=90)
  - 횡단보도: 2개
  - 정지선: 1개

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 516
  처리 프레임: 129
  처리 FPS: 12.89
  입력 FPS: 51.54
  큐 상태
    - frame_queue: 2/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 128
    - FPS 제한: 0
    - 총 드롭: 128
  추론 성능
    - 평균 추론시간: 30.4ms
    - 최대 추론시간: 1809.3ms
  업로드
    - 성공: 0
    - 실패: 0
  위반 감지: 0건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 1040
  처리 프레임: 400
  처리 FPS: 19.98
  입력 FPS: 51.95
  큐 상태
    - frame_queue: 2/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 212
    - FPS 제한: 0
    - 총 드롭: 212
  추론 성능
    - 평균 추론시간: 32.1ms
    - 최대 추론시간: 1809.3ms
  업로드
    - 성공: 0
    - 실패: 0
  위반 감지: 0건
======================================================================

🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 506
  - Dwell time: 3.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 208x264 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131740_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (264, 208, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 1
    ✅ 번호판 검출됨 - Conf: 0.425, BBox: [87, 172, 123, 190]
  🔍 검출된 번호판 개수: 1
  📋 번호판 검출 성공
    - 검출 신뢰도: 42.51%
    - 인식 결과: '39가750'
    - OCR 신뢰도: 47.40%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 0)
  - 위반 이미지: violation_3_7_20251128_131740_violation.jpg
  - 4초 영상: violation_3_7_20251128_131740_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131740_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131740_plate.jpg
  - JSON: violation_3_7_20251128_131740_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 0
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 0 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 39가750
  - 탐지 시각: 2025-11-28T04:17:45Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131740_clip.mp4 (1,221,887 bytes)
    ✅ sceneImage: violation_3_7_20251128_131740_violation.jpg (234,523 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131740_plate.jpg (1,068 bytes)
    ✅ plateImage: violation_3_7_20251128_131740_plate.jpg (1,068 bytes)
    ✅ carImage: violation_3_7_20251128_131740_vehicle_masked.jpg (14,111 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "283"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 549,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:17:36.919564Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_549_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041736Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=6ebddc7f8e41e8d0a19b01b71512f689d803f22fb1cd5d8a4e386e4626ff9000",
        "s3Key": "2025/12/28/violation_549_video.mp4",
        "fileId": 2094,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_549_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041736Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=31951da952b89d4dd1cfe60600dad6486ce6c57fdf8e6e0b79d760df5131fe1d",
        "s3Key": "2025/12/28/violation_549_scene.jpg",
        "fileId": 2095,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_549_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041736Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=f4d51c2b574c19e7532fa50237e0a49cb40360323522c2daa2a02c608c2c151d",
        "s3Key": "2025/12/28/violation_549_plate.jpg",
        "fileId": 2096,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_549_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041736Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=0bc2459126ed165d52fcdf7ba8d666e9ecf75bddb3d952134450812f69943868",
        "s3Key": "2025/12/28/violation_549_car.jpg",
        "fileId": 2097,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:17:36.912276Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 549)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 549)
[video_test] ✅ video 업로드 성공: violation_3_7_20251128_131740_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_3_7_20251128_131740_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_3_7_20251128_131740_plate.jpg

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 1565
  처리 프레임: 531
  처리 FPS: 17.68
  입력 FPS: 52.12
  큐 상태
    - frame_queue: 3/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 343
    - FPS 제한: 0
    - 총 드롭: 343
  추론 성능
    - 평균 추론시간: 83.2ms
    - 최대 추론시간: 5004.2ms
  업로드
    - 성공: 3
    - 실패: 0
  위반 감지: 1건
======================================================================

[video_test] ✅ carImage 업로드 성공: violation_3_7_20251128_131740_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 549)
[video_test] 🎉 업로드 완료 (성공: 4/4)
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 554
  - Dwell time: 3.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 325x373 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_8_7_20251128_131747_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (373, 325, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 1
    ✅ 번호판 검출됨 - Conf: 0.645, BBox: [175, 248, 225, 279]
  🔍 검출된 번호판 개수: 1
  📋 번호판 검출 성공
    - 검출 신뢰도: 64.49%
    - 인식 결과: '57조7704'
    - OCR 신뢰도: 72.35%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 1)
  - 위반 이미지: violation_8_7_20251128_131747_violation.jpg
  - 4초 영상: violation_8_7_20251128_131747_clip.mp4
  - 차량 크롭: violation_8_7_20251128_131747_vehicle_masked.jpg
  - 번호판 크롭: violation_8_7_20251128_131747_plate.jpg
  - JSON: violation_8_7_20251128_131747_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 1
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 1 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 57조7704
  - 탐지 시각: 2025-11-28T04:17:48Z
  - 파일 경로:
    ✅ video: violation_8_7_20251128_131747_clip.mp4 (1,412,501 bytes)
    ✅ sceneImage: violation_8_7_20251128_131747_violation.jpg (231,618 bytes)
    ✅ licensePlateImage: violation_8_7_20251128_131747_plate.jpg (1,561 bytes)
    ✅ plateImage: violation_8_7_20251128_131747_plate.jpg (1,561 bytes)
    ✅ carImage: violation_8_7_20251128_131747_vehicle_masked.jpg (20,571 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "284"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 550,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:17:40.282495Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_550_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041740Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=160c639a3158b52997f711716d975cf5855dd2ead2aa0755003bf26fce7496eb",
        "s3Key": "2025/12/28/violation_550_video.mp4",
        "fileId": 2098,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_550_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041740Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=ba270c6c1f06c35f44985464be103b161af96559825a25be41f26794235deae9",
        "s3Key": "2025/12/28/violation_550_scene.jpg",
        "fileId": 2099,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_550_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041740Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=0056bfe15f5d1ecd48d46c174bd910665c8e8d9839b6f357d78fbf759000dd11",
        "s3Key": "2025/12/28/violation_550_plate.jpg",
        "fileId": 2100,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_550_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041740Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=7dfcb92f6d5be934d090793cc4db21b4a0bc3363ed1fcd70de0691ba8187c602",
        "s3Key": "2025/12/28/violation_550_car.jpg",
        "fileId": 2101,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:17:40.273032Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 550)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 550)
[video_test] ✅ video 업로드 성공: violation_8_7_20251128_131747_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_8_7_20251128_131747_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_8_7_20251128_131747_plate.jpg
[video_test] ✅ carImage 업로드 성공: violation_8_7_20251128_131747_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 581
  - Dwell time: 8.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 550)
[video_test] 🎉 업로드 완료 (성공: 4/4)
  📐 차량 crop 크기: 241x313 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131749_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (313, 241, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 0
  🔍 검출된 번호판 개수: 0
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용
  ✅ Fallback 번호판 이미지 저장: violation_3_7_20251128_131749_plate.jpg

[video_test] 📦 5가지 산출물 완성 (Violation ID: 2)
  - 위반 이미지: violation_3_7_20251128_131749_violation.jpg
  - 4초 영상: violation_3_7_20251128_131749_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131749_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131749_plate.jpg
  - JSON: violation_3_7_20251128_131749_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 2
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 2 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): N/A
  - 탐지 시각: 2025-11-28T04:17:50Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131749_clip.mp4 (1,380,207 bytes)
    ✅ sceneImage: violation_3_7_20251128_131749_violation.jpg (238,538 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131749_plate.jpg (9,987 bytes)
    ✅ plateImage: violation_3_7_20251128_131749_plate.jpg (9,987 bytes)
    ✅ carImage: violation_3_7_20251128_131749_vehicle_masked.jpg (20,491 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "252"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST
⚠️  시도 1/3: HTTP 오류: 422
   상세: {'success': False, 'error': {'message': 'licensePlate: 필수 입력값입니다', 'details': {'field': 'licensePlate', 'value': {'cctvId': 12889, 'violationTypeCode': 'TAILGATING', 'detectedAt': '2025-11-28T04:17:50Z', 'videoSize': 1380207, 'sceneImageSize': 238538, 'plateImageSize': 9987, 'carImageSize': 20491, 'metadata': {'track_id': 3, 'confidence': 0.95, 'frame_idx': 581}}, 'validation_errors': None}}}
[video_test] ❌ 업로드 오류: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 693, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 178, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 629
  - Dwell time: 8.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 324x369 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_8_7_20251128_131752_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (369, 324, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 1
    ✅ 번호판 검출됨 - Conf: 0.701, BBox: [175, 244, 227, 273]
  🔍 검출된 번호판 개수: 1
  📋 번호판 검출 성공
    - 검출 신뢰도: 70.06%
    - 인식 결과: '59고7254'
    - OCR 신뢰도: 96.66%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 3)
  - 위반 이미지: violation_8_7_20251128_131752_violation.jpg
  - 4초 영상: violation_8_7_20251128_131752_clip.mp4
  - 차량 크롭: violation_8_7_20251128_131752_vehicle_masked.jpg
  - 번호판 크롭: violation_8_7_20251128_131752_plate.jpg
  - JSON: violation_8_7_20251128_131752_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 3
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 3 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 59고7254
  - 탐지 시각: 2025-11-28T04:17:53Z
  - 파일 경로:
    ✅ video: violation_8_7_20251128_131752_clip.mp4 (1,544,254 bytes)
    ✅ sceneImage: violation_8_7_20251128_131752_violation.jpg (230,678 bytes)
    ✅ licensePlateImage: violation_8_7_20251128_131752_plate.jpg (1,654 bytes)
    ✅ plateImage: violation_8_7_20251128_131752_plate.jpg (1,654 bytes)
    ✅ carImage: violation_8_7_20251128_131752_vehicle_masked.jpg (19,997 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "284"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 551,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:17:45.649415Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_551_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041745Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=1e414c3b231e46410d9dfd44294af2cdc4e8c04e302734847f91e664cd8ec669",
        "s3Key": "2025/12/28/violation_551_video.mp4",
        "fileId": 2102,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_551_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041745Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=8dc202871c24887a34e260ddb5984fd1b8c8e16d0670787ab7d5d15103fe76a9",
        "s3Key": "2025/12/28/violation_551_scene.jpg",
        "fileId": 2103,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_551_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041745Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=7210646e4714491edf418edb2a4436a268798a0d9cd7a2fe64481d9e958a4b01",
        "s3Key": "2025/12/28/violation_551_plate.jpg",
        "fileId": 2104,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_551_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041745Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=56fb2fe1413229601a231c478b4fef4ee9d91705ce43191820fb7dc15bf128fa",
        "s3Key": "2025/12/28/violation_551_car.jpg",
        "fileId": 2105,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:17:45.642387Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 551)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 551)
[video_test] ✅ video 업로드 성공: violation_8_7_20251128_131752_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_8_7_20251128_131752_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_8_7_20251128_131752_plate.jpg
[video_test] ✅ carImage 업로드 성공: violation_8_7_20251128_131752_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 656
  - Dwell time: 13.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 551)
[video_test] 🎉 업로드 완료 (성공: 4/4)
  📐 차량 crop 크기: 241x301 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131755_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (301, 241, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 0
  🔍 검출된 번호판 개수: 0
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용
  ✅ Fallback 번호판 이미지 저장: violation_3_7_20251128_131755_plate.jpg

[video_test] 📦 5가지 산출물 완성 (Violation ID: 4)
  - 위반 이미지: violation_3_7_20251128_131755_violation.jpg
  - 4초 영상: violation_3_7_20251128_131755_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131755_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131755_plate.jpg
  - JSON: violation_3_7_20251128_131755_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 4
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 4 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): N/A
  - 탐지 시각: 2025-11-28T04:17:56Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131755_clip.mp4 (1,438,957 bytes)
    ✅ sceneImage: violation_3_7_20251128_131755_violation.jpg (233,293 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131755_plate.jpg (9,255 bytes)
    ✅ plateImage: violation_3_7_20251128_131755_plate.jpg (9,255 bytes)
    ✅ carImage: violation_3_7_20251128_131755_vehicle_masked.jpg (19,697 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "252"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST
⚠️  시도 1/3: HTTP 오류: 422
   상세: {'success': False, 'error': {'message': 'licensePlate: 필수 입력값입니다', 'details': {'field': 'licensePlate', 'value': {'cctvId': 12889, 'violationTypeCode': 'TAILGATING', 'detectedAt': '2025-11-28T04:17:56Z', 'videoSize': 1438957, 'sceneImageSize': 233293, 'plateImageSize': 9255, 'carImageSize': 19697, 'metadata': {'track_id': 3, 'confidence': 0.95, 'frame_idx': 656}}, 'validation_errors': None}}}
[video_test] ❌ 업로드 오류: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 693, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 178, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 2087
  처리 프레임: 657
  처리 FPS: 16.41
  입력 FPS: 52.13
  큐 상태
    - frame_queue: 3/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 475
    - FPS 제한: 0
    - 총 드롭: 475
  추론 성능
    - 평균 추론시간: 68.8ms
    - 최대 추론시간: 5004.2ms
  업로드
    - 성공: 12
    - 실패: 2
  위반 감지: 5건
======================================================================

🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 704
  - Dwell time: 13.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 333x369 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_8_7_20251128_131758_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (369, 333, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 2
    ✅ 번호판 검출됨 - Conf: 0.700, BBox: [176, 245, 227, 273]
    ✅ 번호판 검출됨 - Conf: 0.115, BBox: [112, 81, 143, 96]
  🔍 검출된 번호판 개수: 2
  📋 번호판 검출 성공
    - 검출 신뢰도: 69.98%
    - 인식 결과: '53노7704'
    - OCR 신뢰도: 94.20%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 5)
  - 위반 이미지: violation_8_7_20251128_131758_violation.jpg
  - 4초 영상: violation_8_7_20251128_131758_clip.mp4
  - 차량 크롭: violation_8_7_20251128_131758_vehicle_masked.jpg
  - 번호판 크롭: violation_8_7_20251128_131758_plate.jpg
  - JSON: violation_8_7_20251128_131758_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 5
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 5 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 53노7704
  - 탐지 시각: 2025-11-28T04:17:59Z
  - 파일 경로:
    ✅ video: violation_8_7_20251128_131758_clip.mp4 (1,290,158 bytes)
    ✅ sceneImage: violation_8_7_20251128_131758_violation.jpg (244,089 bytes)
    ✅ licensePlateImage: violation_8_7_20251128_131758_plate.jpg (1,595 bytes)
    ✅ plateImage: violation_8_7_20251128_131758_plate.jpg (1,595 bytes)
    ✅ carImage: violation_8_7_20251128_131758_vehicle_masked.jpg (22,057 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "284"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 552,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:17:50.931926Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_552_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041750Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=2b44c7fea270e60d26664410afa3d1e544eca68b5d493f344f1668af7c889922",
        "s3Key": "2025/12/28/violation_552_video.mp4",
        "fileId": 2106,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_552_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041750Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=022b59634620d4b885e2cb64b436af789bfdea84ffa15406365cbffba5cb1f2b",
        "s3Key": "2025/12/28/violation_552_scene.jpg",
        "fileId": 2107,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_552_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041750Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=6764aa0b076bcb225da8fd33eadaec1d1a1405c0a2d6e69243a44fc17130157b",
        "s3Key": "2025/12/28/violation_552_plate.jpg",
        "fileId": 2108,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_552_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041750Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=f6d7c4e1838a6a56de6b3210fea32a1eeff4a7de8a82a09fab333d894232fe84",
        "s3Key": "2025/12/28/violation_552_car.jpg",
        "fileId": 2109,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:17:50.924055Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 552)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 552)
[video_test] ✅ video 업로드 성공: violation_8_7_20251128_131758_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_8_7_20251128_131758_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_8_7_20251128_131758_plate.jpg
[video_test] ✅ carImage 업로드 성공: violation_8_7_20251128_131758_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 731
  - Dwell time: 18.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 552)
[video_test] 🎉 업로드 완료 (성공: 4/4)
  📐 차량 crop 크기: 229x301 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131800_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (301, 229, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 0
  🔍 검출된 번호판 개수: 0
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용
  ✅ Fallback 번호판 이미지 저장: violation_3_7_20251128_131800_plate.jpg

[video_test] 📦 5가지 산출물 완성 (Violation ID: 6)
  - 위반 이미지: violation_3_7_20251128_131800_violation.jpg
  - 4초 영상: violation_3_7_20251128_131800_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131800_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131800_plate.jpg
  - JSON: violation_3_7_20251128_131800_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 6
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 6 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): N/A
  - 탐지 시각: 2025-11-28T04:18:01Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131800_clip.mp4 (1,275,385 bytes)
    ✅ sceneImage: violation_3_7_20251128_131800_violation.jpg (240,242 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131800_plate.jpg (9,417 bytes)
    ✅ plateImage: violation_3_7_20251128_131800_plate.jpg (9,417 bytes)
    ✅ carImage: violation_3_7_20251128_131800_vehicle_masked.jpg (19,924 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "252"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST
⚠️  시도 1/3: HTTP 오류: 422
   상세: {'success': False, 'error': {'message': 'licensePlate: 필수 입력값입니다', 'details': {'field': 'licensePlate', 'value': {'cctvId': 12889, 'violationTypeCode': 'TAILGATING', 'detectedAt': '2025-11-28T04:18:01Z', 'videoSize': 1275385, 'sceneImageSize': 240242, 'plateImageSize': 9417, 'carImageSize': 19924, 'metadata': {'track_id': 3, 'confidence': 0.95, 'frame_idx': 731}}, 'validation_errors': None}}}
[video_test] ❌ 업로드 오류: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 693, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 178, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 779
  - Dwell time: 18.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 325x376 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_8_7_20251128_131803_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (376, 325, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 1
    ✅ 번호판 검출됨 - Conf: 0.717, BBox: [174, 250, 224, 278]
  🔍 검출된 번호판 개수: 1
  📋 번호판 검출 성공
    - 검출 신뢰도: 71.66%
    - 인식 결과: '59주7754'
    - OCR 신뢰도: 87.97%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 7)
  - 위반 이미지: violation_8_7_20251128_131803_violation.jpg
  - 4초 영상: violation_8_7_20251128_131803_clip.mp4
  - 차량 크롭: violation_8_7_20251128_131803_vehicle_masked.jpg
  - 번호판 크롭: violation_8_7_20251128_131803_plate.jpg
  - JSON: violation_8_7_20251128_131803_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 7
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 7 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 59주7754
  - 탐지 시각: 2025-11-28T04:18:04Z
  - 파일 경로:
    ✅ video: violation_8_7_20251128_131803_clip.mp4 (1,224,898 bytes)
    ✅ sceneImage: violation_8_7_20251128_131803_violation.jpg (237,788 bytes)
    ✅ licensePlateImage: violation_8_7_20251128_131803_plate.jpg (1,612 bytes)
    ✅ plateImage: violation_8_7_20251128_131803_plate.jpg (1,612 bytes)
    ✅ carImage: violation_8_7_20251128_131803_vehicle_masked.jpg (20,683 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "284"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 553,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:17:55.975779Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_553_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041755Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=63286ccbc25a06518d749657a75a0e73975b0b3edbdad48248b30dd5e6b95d5c",
        "s3Key": "2025/12/28/violation_553_video.mp4",
        "fileId": 2110,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_553_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041755Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=0ddf957dfff9f8a67e826db88af26866186df4aa8ab2398211a306aacdd5a23b",
        "s3Key": "2025/12/28/violation_553_scene.jpg",
        "fileId": 2111,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_553_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041755Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=6361bb41ac1ed736d770c1ea12daaa06863686a39914d0d17d1c64dfe2393758",
        "s3Key": "2025/12/28/violation_553_plate.jpg",
        "fileId": 2112,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_553_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041755Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=373f2c28a666a22806779f730f98053268eded16e5da33c1772b33fed4a5b354",
        "s3Key": "2025/12/28/violation_553_car.jpg",
        "fileId": 2113,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:17:55.968635Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 553)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 553)
[video_test] ✅ video 업로드 성공: violation_8_7_20251128_131803_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_8_7_20251128_131803_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_8_7_20251128_131803_plate.jpg
[video_test] ✅ carImage 업로드 성공: violation_8_7_20251128_131803_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 806
  - Dwell time: 23.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 553)
[video_test] 🎉 업로드 완료 (성공: 4/4)

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 2605
  처리 프레임: 806
  처리 FPS: 16.11
  입력 FPS: 52.05
  큐 상태
    - frame_queue: 1/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 599
    - FPS 제한: 0
    - 총 드롭: 599
  추론 성능
    - 평균 추론시간: 56.0ms
    - 최대 추론시간: 5004.2ms
  업로드
    - 성공: 20
    - 실패: 3
  위반 감지: 8건
======================================================================

  📐 차량 crop 크기: 229x305 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131805_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (305, 229, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 0
  🔍 검출된 번호판 개수: 0
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용
  ✅ Fallback 번호판 이미지 저장: violation_3_7_20251128_131805_plate.jpg

[video_test] 📦 5가지 산출물 완성 (Violation ID: 8)
  - 위반 이미지: violation_3_7_20251128_131805_violation.jpg
  - 4초 영상: violation_3_7_20251128_131805_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131805_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131805_plate.jpg
  - JSON: violation_3_7_20251128_131805_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 8
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 8 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): N/A
  - 탐지 시각: 2025-11-28T04:18:06Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131805_clip.mp4 (1,205,763 bytes)
    ✅ sceneImage: violation_3_7_20251128_131805_violation.jpg (228,386 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131805_plate.jpg (9,115 bytes)
    ✅ plateImage: violation_3_7_20251128_131805_plate.jpg (9,115 bytes)
    ✅ carImage: violation_3_7_20251128_131805_vehicle_masked.jpg (19,255 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "252"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST
⚠️  시도 1/3: HTTP 오류: 422
   상세: {'success': False, 'error': {'message': 'licensePlate: 필수 입력값입니다', 'details': {'field': 'licensePlate', 'value': {'cctvId': 12889, 'violationTypeCode': 'TAILGATING', 'detectedAt': '2025-11-28T04:18:06Z', 'videoSize': 1205763, 'sceneImageSize': 228386, 'plateImageSize': 9115, 'carImageSize': 19255, 'metadata': {'track_id': 3, 'confidence': 0.95, 'frame_idx': 806}}, 'validation_errors': None}}}
[video_test] ❌ 업로드 오류: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 693, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 178, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 854
  - Dwell time: 23.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 328x369 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_8_7_20251128_131808_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (369, 328, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 1
    ✅ 번호판 검출됨 - Conf: 0.712, BBox: [173, 246, 223, 273]
  🔍 검출된 번호판 개수: 1
  📋 번호판 검출 성공
    - 검출 신뢰도: 71.19%
    - 인식 결과: '59로7704'
    - OCR 신뢰도: 91.39%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 9)
  - 위반 이미지: violation_8_7_20251128_131808_violation.jpg
  - 4초 영상: violation_8_7_20251128_131808_clip.mp4
  - 차량 크롭: violation_8_7_20251128_131808_vehicle_masked.jpg
  - 번호판 크롭: violation_8_7_20251128_131808_plate.jpg
  - JSON: violation_8_7_20251128_131808_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 9
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 9 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 59로7704
  - 탐지 시각: 2025-11-28T04:18:09Z
  - 파일 경로:
    ✅ video: violation_8_7_20251128_131808_clip.mp4 (1,219,471 bytes)
    ✅ sceneImage: violation_8_7_20251128_131808_violation.jpg (241,099 bytes)
    ✅ licensePlateImage: violation_8_7_20251128_131808_plate.jpg (1,624 bytes)
    ✅ plateImage: violation_8_7_20251128_131808_plate.jpg (1,624 bytes)
    ✅ carImage: violation_8_7_20251128_131808_vehicle_masked.jpg (20,985 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "284"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 554,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:18:01.172494Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_554_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041801Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=42db4f752524777a5ae37899be2352a6c6cdbc7c222c4b32de434ceb85b9a58a",
        "s3Key": "2025/12/28/violation_554_video.mp4",
        "fileId": 2114,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_554_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041801Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=46d98879181832bc837a63d394997a30ac2fe6093946cd006f753b677cf79f83",
        "s3Key": "2025/12/28/violation_554_scene.jpg",
        "fileId": 2115,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_554_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041801Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=2347fb63dd984b4fceee08ae30ee2a903ff04805de73485ae63f0168856e969a",
        "s3Key": "2025/12/28/violation_554_plate.jpg",
        "fileId": 2116,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_554_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041801Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=1dce88c1d99aa27b88365acdc50fba8ceb0bce6f9312f94e33ee87365e4f9eb9",
        "s3Key": "2025/12/28/violation_554_car.jpg",
        "fileId": 2117,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:18:01.165001Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 554)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 554)
[video_test] ✅ video 업로드 성공: violation_8_7_20251128_131808_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_8_7_20251128_131808_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_8_7_20251128_131808_plate.jpg
[video_test] ✅ carImage 업로드 성공: violation_8_7_20251128_131808_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 881
  - Dwell time: 28.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 554)
[video_test] 🎉 업로드 완료 (성공: 4/4)
  📐 차량 crop 크기: 237x305 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131810_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (305, 237, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 0
  🔍 검출된 번호판 개수: 0
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용
  ✅ Fallback 번호판 이미지 저장: violation_3_7_20251128_131810_plate.jpg

[video_test] 📦 5가지 산출물 완성 (Violation ID: 10)
  - 위반 이미지: violation_3_7_20251128_131810_violation.jpg
  - 4초 영상: violation_3_7_20251128_131810_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131810_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131810_plate.jpg
  - JSON: violation_3_7_20251128_131810_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 10
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 10 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): N/A
  - 탐지 시각: 2025-11-28T04:18:11Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131810_clip.mp4 (1,205,930 bytes)
    ✅ sceneImage: violation_3_7_20251128_131810_violation.jpg (232,273 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131810_plate.jpg (9,257 bytes)
    ✅ plateImage: violation_3_7_20251128_131810_plate.jpg (9,257 bytes)
    ✅ carImage: violation_3_7_20251128_131810_vehicle_masked.jpg (19,726 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "252"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST
⚠️  시도 1/3: HTTP 오류: 422
   상세: {'success': False, 'error': {'message': 'licensePlate: 필수 입력값입니다', 'details': {'field': 'licensePlate', 'value': {'cctvId': 12889, 'violationTypeCode': 'TAILGATING', 'detectedAt': '2025-11-28T04:18:11Z', 'videoSize': 1205930, 'sceneImageSize': 232273, 'plateImageSize': 9257, 'carImageSize': 19726, 'metadata': {'track_id': 3, 'confidence': 0.95, 'frame_idx': 881}}, 'validation_errors': None}}}
[video_test] ❌ 업로드 오류: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 693, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 178, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 929
  - Dwell time: 28.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 453x130 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_8_7_20251128_131813_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (130, 453, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 0
  🔍 검출된 번호판 개수: 0
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용
  ✅ Fallback 번호판 이미지 저장: violation_8_7_20251128_131813_plate.jpg

[video_test] 📦 5가지 산출물 완성 (Violation ID: 11)
  - 위반 이미지: violation_8_7_20251128_131813_violation.jpg
  - 4초 영상: violation_8_7_20251128_131813_clip.mp4
  - 차량 크롭: violation_8_7_20251128_131813_vehicle_masked.jpg
  - 번호판 크롭: violation_8_7_20251128_131813_plate.jpg
  - JSON: violation_8_7_20251128_131813_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 11
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 11 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): N/A
  - 탐지 시각: 2025-11-28T04:18:15Z
  - 파일 경로:
    ✅ video: violation_8_7_20251128_131813_clip.mp4 (1,414,965 bytes)
    ✅ sceneImage: violation_8_7_20251128_131813_violation.jpg (228,088 bytes)
    ✅ licensePlateImage: violation_8_7_20251128_131813_plate.jpg (6,011 bytes)
    ✅ plateImage: violation_8_7_20251128_131813_plate.jpg (6,011 bytes)
    ✅ carImage: violation_8_7_20251128_131813_vehicle_masked.jpg (12,163 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "252"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST
⚠️  시도 1/3: HTTP 오류: 422
   상세: {'success': False, 'error': {'message': 'licensePlate: 필수 입력값입니다', 'details': {'field': 'licensePlate', 'value': {'cctvId': 12889, 'violationTypeCode': 'TAILGATING', 'detectedAt': '2025-11-28T04:18:15Z', 'videoSize': 1414965, 'sceneImageSize': 228088, 'plateImageSize': 6011, 'carImageSize': 12163, 'metadata': {'track_id': 8, 'confidence': 0.95, 'frame_idx': 929}}, 'validation_errors': None}}}
[video_test] ❌ 업로드 오류: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 693, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 178, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 422 Client Error: Unprocessable Entity for url: https://roadcop.store/api/v1/violations
🚨 꼬리물기 위반 감지!
  - Track ID: 3
  - Frame: 956
  - Dwell time: 33.1초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 3125
  처리 프레임: 956
  처리 FPS: 15.92
  입력 FPS: 52.04
  큐 상태
    - frame_queue: 1/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 722
    - FPS 제한: 0
    - 총 드롭: 722
  추론 성능
    - 평균 추론시간: 59.7ms
    - 최대 추론시간: 5004.2ms
  업로드
    - 성공: 24
    - 실패: 6
  위반 감지: 12건
======================================================================

  📐 차량 crop 크기: 392x377 (원본 bbox 대비 확장됨)
  🔍 디버그: 차량 crop 저장됨 -> outputs/violations/crops/debug/violation_3_7_20251128_131816_vehicle_for_plate.jpg
  🔍 번호판 검출기 confidence threshold: 0.1
    🔍 LicensePlateDetector.detect() 시작
    📐 입력 이미지 크기: (377, 392, 3)
    ⚙️  conf_threshold: 0.1
    📦 YOLO 결과 개수: 1
    📦 검출된 박스 개수: 1
    ✅ 번호판 검출됨 - Conf: 0.222, BBox: [0, 0, 392, 82]
  🔍 검출된 번호판 개수: 1
  📋 번호판 검출 성공
    - 검출 신뢰도: 22.19%
    - 인식 결과: '37가111'
    - OCR 신뢰도: 79.41%

[video_test] 📦 5가지 산출물 완성 (Violation ID: 12)
  - 위반 이미지: violation_3_7_20251128_131816_violation.jpg
  - 4초 영상: violation_3_7_20251128_131816_clip.mp4
  - 차량 크롭: violation_3_7_20251128_131816_vehicle_masked.jpg
  - 번호판 크롭: violation_3_7_20251128_131816_plate.jpg
  - JSON: violation_3_7_20251128_131816_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 3 | Violation ID: 12
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 12 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판 (OCR): 37가111
  - 탐지 시각: 2025-11-28T04:18:17Z
  - 파일 경로:
    ✅ video: violation_3_7_20251128_131816_clip.mp4 (1,266,134 bytes)
    ✅ sceneImage: violation_3_7_20251128_131816_violation.jpg (233,070 bytes)
    ✅ licensePlateImage: violation_3_7_20251128_131816_plate.jpg (11,175 bytes)
    ✅ plateImage: violation_3_7_20251128_131816_plate.jpg (11,175 bytes)
    ✅ carImage: violation_3_7_20251128_131816_vehicle_masked.jpg (23,796 bytes)

🔍 [DEBUG] POST 요청 헤더:
{
  "User-Agent": "python-requests/2.25.1",
  "Accept-Encoding": "gzip, deflate",
  "Accept": "*/*",
  "Connection": "keep-alive",
  "X-Device-Token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjY3R2X2lkIjoxMjg4OSwic3RhdGlvbl9mayI6NywiaWF0IjoxNzYzMTIxNjg0LCJleHAiOjE3NjU3MTM2ODQsInR5cGUiOiJjY3R2In0.-Lx6gbkxTagp-nF-O5dDH4Fw7K6IxWt8ynbkLG0OT4g",
  "Content-Type": "application/json",
  "Content-Length": "284"
}
🔍 [DEBUG] 요청 URL: https://roadcop.store/api/v1/violations
🔍 [DEBUG] 요청 메서드: POST

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 555,
    "status": "PENDING",
    "expiresAt": "2025-11-28T05:18:08.846442Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_555_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041808Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=c65e225ff2b63dd72ad5a1b6ecf57b691f9a4e463157a70887727601d4a77f7f",
        "s3Key": "2025/12/28/violation_555_video.mp4",
        "fileId": 2118,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_555_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041808Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=d7c6bfdfcd6152162d4d7384255a744376274e2360628fd16d298ee412a120d0",
        "s3Key": "2025/12/28/violation_555_scene.jpg",
        "fileId": 2119,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_555_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041808Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=142fc79f3f5f18bdbc4466c40bbaa2f0272190134a82911c9d13aad8d2af396c",
        "s3Key": "2025/12/28/violation_555_plate.jpg",
        "fileId": 2120,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/28/violation_555_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251128%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251128T041808Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=f22858e1d9fd5a4127ae1ced08842102b86bad76175808a5a9cd4adfcd6c0150",
        "s3Key": "2025/12/28/violation_555_car.jpg",
        "fileId": 2121,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "꼬리물기",
      "fineAmount": 40000
    },
    "createdAt": "2025-11-28T04:18:08.838970Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 555)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 555)
[video_test] ✅ video 업로드 성공: violation_3_7_20251128_131816_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_3_7_20251128_131816_violation.jpg
[video_test] ✅ plateImage 업로드 성공: violation_3_7_20251128_131816_plate.jpg
[video_test] ✅ carImage 업로드 성공: violation_3_7_20251128_131816_vehicle_masked.jpg
[video_test] 📤 백엔드 API: 업로드 완료 상태 변경 중...
🚨 꼬리물기 위반 감지!
  - Track ID: 11
  - Frame: 1004
  - Dwell time: 3.0초
📹 Clip 생성: 75 past + 0 future = 75 total
🎬 영상 생성 중...
✅ 위반 이벤트 업로드 완료 처리 성공 (ID: 555)
[video_test] 🎉 업로드 완료 (성공: 4/4)
^C
⚠️ Ctrl+C 종료

🛑 서비스 종료 중...
✅ 서비스 종료 완료

🛑 서비스 종료 중...
✅ 서비스 종료 완료
terminate called without an active exception
Aborted (core dumped)

