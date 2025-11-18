(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ ls -lh emb/ai/v5/checkpoints/line_detect/
total 535M
-rw-rw-r-- 1 roadcop roadcop  61M Nov 18 18:57 lane_seg_epoch40.engine
-rw-rw-r-- 1 roadcop roadcop 119M Nov 17 00:46 lane_seg_epoch40.onnx
-rw-rw-r-- 1 roadcop roadcop 356M Nov 17 00:46 lane_seg_epoch40.pt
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
  - Every N frames for crosswalk: 3
  - imgsz (vehicle/crosswalk): 640/640

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net 차선 검출기 초기화...
🛣️ TensorRT LaneSeg 모델 로드: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
🛣️ Loading TensorRT U-Net engine: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
[11/18/2025-19:06:01] [TRT] [I] Loaded engine size: 60 MiB
[11/18/2025-19:06:01] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +59, now: CPU 0, GPU 59 (MiB)
[11/18/2025-19:06:01] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +111, now: CPU 0, GPU 170 (MiB)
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
🛣️  NormalRoadHandler 초기화
  - Lane distance: 30.0px
  - Straddle time: 3.0초
  - Lane change window: 3.0초
  - Simultaneous window: 4.0초

[6/8] 위반 추적기 초기화...

[7/8] 프레임 버퍼, 미래 프레임 수집기, 산출물 생성기 초기화...
📦 FrameBuffer 초기화
  - Buffer: 2.0초 (30 프레임)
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
Loading emb/ai/v5/checkpoints/yolo_crosswalk/best.engine for TensorRT inference...
Loading emb/ai/v5/checkpoints/car_detect/best_car.engine for TensorRT inference...
[11/18/2025-19:06:04] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/18/2025-19:06:04] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/18/2025-19:06:04] [TRT] [I] Loaded engine size: 8 MiB
[11/18/2025-19:06:04] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 176 (MiB)
[11/18/2025-19:06:04] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +10, now: CPU 0, GPU 186 (MiB)
[11/18/2025-19:06:04] [TRT] [I] Loaded engine size: 8 MiB
[11/18/2025-19:06:04] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 192 (MiB)
[11/18/2025-19:06:04] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +1, GPU +9, now: CPU 1, GPU 201 (MiB)
[Scene] crosswalk count = 1
[Scene] → Normal road (횡단보도 1개)

⚙️  현재 Pipeline 설정:
   YOLO conf_threshold: 0.3
   Tracker min_hits: 1
   Tracker max_age: 15
   Tracker iou_threshold: 0.2
   Violation min_confidence: 0.8
   Enable visualization: True
[Scene] crosswalk count = 1
[Scene] → Normal road (횡단보도 1개)
  🔄 차선 변경: Track 1, Lane 0 → 3
  🔄 차선 변경: Track 2, Lane 2 → 1
  🔄 차선 변경: Track 3, Lane 7 → 0
🚨 실선구간 차선변경 위반!
  - Track ID: 5
  - Lane 1 → 0 (white_solid 넘김)
  🔄 차선 변경: Track 5, Lane 1 → 0
📹 Clip 생성: 2 past + 0 future = 2 total
🎬 영상 생성 중...
  📐 차량 crop 크기: 33x32 (원본 bbox 대비 확장됨)
  ⚠️  번호판 검출 실패 (탐지되지 않음)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 0)
  - 위반 이미지: violation_5_1_20251118_190606_violation.jpg
  - 4초 영상: violation_5_1_20251118_190606_clip.mp4
  - 차량 크롭: violation_5_1_20251118_190606_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_5_1_20251118_190606_metadata.json

[video_test] 🚨 위반 감지 - Type 1 | Track 5 | Violation ID: 0
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 0 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)
[video_test] ⚠️ MQTT 클라이언트 없음 - 메시지 발행 불가

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: SOLID_LINE_CHANGE (Type 1)
  - 번호판: N/A
  - 탐지 시각: 2025-11-18T10:06:10Z
  - 파일 경로:
    ✅ video: violation_5_1_20251118_190606_clip.mp4 (38,463 bytes)
    ✅ sceneImage: violation_5_1_20251118_190606_violation.jpg (90,836 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_5_1_20251118_190606_vehicle_masked.jpg (1,250 bytes)
[Scene] crosswalk count = 1
[Scene] → Normal road (횡단보도 1개)
  🔄 차선 변경: Track 2, Lane 2 → 0
  🔄 차선 변경: Track 3, Lane 7 → 0
  🔄 차선 변경: Track 4, Lane 1 → 0
  🔄 차선 변경: Track 5, Lane 1 → 0
  🔄 차선 변경: Track 7, Lane 5 → 0
  🔄 차선 변경: Track 8, Lane 1 → 0
  🔄 차선 변경: Track 9, Lane 2 → 0

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 192,
    "status": "PENDING",
    "expiresAt": "2025-11-18T11:06:11.333798Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_192_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T100611Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=bab966777daf4540b764e6ea3b798af05da3661dace32e60fcee1148727ec6e8",
        "s3Key": "2025/12/18/violation_192_video.mp4",
        "fileId": 666,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_192_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T100611Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=b77102f233e7ee73c3d8aad79bde5b3f453b9a6bf37a8c916548bb547da9b2f9",
        "s3Key": "2025/12/18/violation_192_scene.jpg",
        "fileId": 667,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_192_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T100611Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=c793c140b41fd0217c204868ff22668ab8dfbc8678afff7d453d6f8f9fed2f76",
        "s3Key": "2025/12/18/violation_192_plate.jpg",
        "fileId": 668,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/12/18/violation_192_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251118%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251118T100611Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=e44d2bb714d24db0ec7cb9e27c6f1f5001e427c59c3cb8dbc2261fa723409b79",
        "s3Key": "2025/12/18/violation_192_car.jpg",
        "fileId": 669,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "실선구간 차선변경",
      "fineAmount": 30000
    },
    "createdAt": "2025-11-18T10:06:11.326900Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: 192)
🔍 [DEBUG] result_data keys: ['violationId', 'status', 'expiresAt', 'uploads', 'violation', 'createdAt', 'eventId']
[video_test] 📤 S3 업로드 시작 (Event ID: 192)
[video_test] ✅ video 업로드 성공: violation_5_1_20251118_190606_clip.mp4
[video_test] ✅ sceneImage 업로드 성공: violation_5_1_20251118_190606_violation.jpg
[video_test] ⚠️  plateImage 파일 없음: None
[video_test] ✅ carImage 업로드 성공: violation_5_1_20251118_190606_vehicle_masked.jpg
[video_test] ⚠️ MQTT 클라이언트 없음 - 업로드 완료 메시지 발행 불가
[video_test] 🎉 업로드 완료 (성공: 3/4)

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 570
  처리 프레임: 3
  처리 FPS: 0.30
  입력 FPS: 56.97
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 189
    - FPS 제한: 0
    - 총 드롭: 189
  추론 성능
    - 평균 추론시간: 1994.8ms
    - 최대 추론시간: 4045.2ms
  업로드
    - 성공: 3
    - 실패: 0
  위반 감지: 1건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 570
  처리 프레임: 3
  처리 FPS: 0.15
  입력 FPS: 28.49
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 189
    - FPS 제한: 0
    - 총 드롭: 189
  추론 성능
    - 평균 추론시간: 1994.8ms
    - 최대 추론시간: 4045.2ms
  업로드
    - 성공: 3
    - 실패: 0
  위반 감지: 1건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 570
  처리 프레임: 3
  처리 FPS: 0.10
  입력 FPS: 18.99
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 189
    - FPS 제한: 0
    - 총 드롭: 189
  추론 성능
    - 평균 추론시간: 1994.8ms
    - 최대 추론시간: 4045.2ms
  업로드
    - 성공: 3
    - 실패: 0
  위반 감지: 1건
======================================================================

^C
⚠️ Ctrl+C 종료

🛑 서비스 종료 중...
✅ 서비스 종료 완료

🛑 서비스 종료 중...
✅ 서비스 종료 완료
QObject::killTimer: Timers cannot be stopped from another thread
QObject::~QObject: Timers cannot be stopped from another thread
(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ 


