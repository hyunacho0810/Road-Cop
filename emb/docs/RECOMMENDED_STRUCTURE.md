venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python -m emb.ai.v4.run_integrated_service
2025-11-16 21:59:54.654397536 [W:onnxruntime:Default, device_discovery.cc:164 DiscoverDevicesForPlatform] GPU device discovery failed: device_discovery.cc:89 ReadFileContents Failed to open file: "/sys/class/drm/card0/device/vendor"
/home/roadcop/workspace/S13P31A302/venv/lib/python3.10/site-packages/matplotlib/projections/__init__.py:63: UserWarning: Unable to import Axes3D. This may be due to multiple versions of Matplotlib being installed (e.g. as a system package and as a pip package). As a result, the 3D projection is not available.
  warnings.warn("Unable to import Axes3D. This may be due to multiple versions of "
======================================================================
🚗 Road-Cop v4 통합 서비스 시작
======================================================================
======================================================================
🚗 Road-Cop v3 초기화
======================================================================
✓ MQTT 연결 성공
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
🚗 차량 검출 YOLO 모델 로드 중: emb/ai/v4/checkpoints/car_detect/best_car.engine
WARNING ⚠️ Unable to automatically guess model task, assuming 'task=detect'. Explicitly define task for your model, i.e. 'task=detect', 'segment', 'classify','pose' or 'obb'.
✓ 차량 모델 초기화 완료
  - Vehicle classes (COCO): ['car', 'motorcycle', 'bus', 'truck']
🚶 횡단보도/정지선 검출 YOLO 모델 로드 중: emb/ai/v4/checkpoints/yolo_crosswalk/best.engine
WARNING ⚠️ Unable to automatically guess model task, assuming 'task=detect'. Explicitly define task for your model, i.e. 'task=detect', 'segment', 'classify','pose' or 'obb'.
✓ 횡단보도/정지선 모델 초기화 완료
  - Crosswalk class ID: 4
  - Stopline class ID: 5

✓ YOLO 듀얼 모델 초기화 완료
  - Device: cuda
  - Conf threshold: 0.3

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net Segmentation 검출기 초기화...
🛣️  U-Net Segmentation 모델 로드 중: emb/ai/v4/checkpoints/line_detect/lane_seg_epoch40.engine
✓ U-Net Segmentation 초기화 완료
  - Device: TensorRT/CUDA
  - Input size: 640x360
  - Input shape: (1, 3, 360, 640)
  - Output shape: (1, 5, 360, 640)

[4/8] 씬 분류기 초기화...

[5/8] 위반 핸들러 초기화...
🚦 IntersectionHandler 초기화
  - Dwell time: 5.0초
  - Overlap threshold: 0.3
  - Stopline overlap threshold: 0.1
🛣️  NormalRoadHandler 초기화
  - Lane distance: 30.0px
  - Straddle time: 3.0초
  - Lane change window: 3.0초
  - Simultaneous window: 4.0초

[6/8] 위반 추적기 초기화...

[7/8] 프레임 버퍼 & 산출물 생성기 초기화...
📦 FrameBuffer 초기화
  - Buffer: 5.0초 (75 프레임)
  - FPS: 15.0
🚗🔍 번호판 Detection + OCR 통합 시스템
============================================================
📥 YOLO 모델 로딩: emb/ai/v4/checkpoints/license_plate_detect/kr_license_plate_detector.pt
📥 OCR 모델 로딩...
✅ 준비 완료!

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

======================================================================
[video_test] 🎬 프레임 #1 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
Loading emb/ai/v4/checkpoints/car_detect/best_car.engine for TensorRT inference...
[11/16/2025-22:00:05] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/16/2025-22:00:05] [TRT] [I] Loaded engine size: 8 MiB
[11/16/2025-22:00:05] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 178 (MiB)
[11/16/2025-22:00:05] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +22, now: CPU 0, GPU 200 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v4/checkpoints/car_detect/best_car.engine'
Loading emb/ai/v4/checkpoints/yolo_crosswalk/best.engine for TensorRT inference...
[11/16/2025-22:00:08] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/16/2025-22:00:08] [TRT] [I] Loaded engine size: 9 MiB
[11/16/2025-22:00:08] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 206 (MiB)
[11/16/2025-22:00:08] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +1, GPU +9, now: CPU 1, GPU 215 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v4/checkpoints/yolo_crosswalk/best.engine'
⏱️  Pipeline 처리 시간: 3954.4ms

📦 YOLO 검출 결과:
   🚗 차량: 23대
   🚶 횡단보도: 0개
   🛑 정지선: 0개

   차량 상세:
     [1] car | Conf: 0.967 | BBox: [349, 170, 387, 200]
     [2] car | Conf: 0.947 | BBox: [233, 180, 271, 212]
     [3] car | Conf: 0.933 | BBox: [68, 177, 107, 221]
     ... 외 20대

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 23대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 7개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 13개
     [Lane 1] Type: white_solid | Points: 24개
     [Lane 2] Type: white_solid | Points: 11개
     ... 외 4개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 0개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0001.jpg (168.3ms)
      (이 파일을 열어서 바운딩박스 확인 가능)

⚙️  현재 Pipeline 설정:
   YOLO conf_threshold: 0.3
   Tracker min_hits: 3
   Tracker max_age: 30
   Tracker iou_threshold: 0.3
   Violation min_confidence: 0.8
   Enable visualization: True
======================================================================


======================================================================
[video_test] 🎬 프레임 #2 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
⏱️  Pipeline 처리 시간: 205.2ms

📦 YOLO 검출 결과:
   🚗 차량: 33대
   🚶 횡단보도: 0개
   🛑 정지선: 0개

   차량 상세:
     [1] car | Conf: 0.955 | BBox: [229, 141, 279, 184]
     [2] car | Conf: 0.954 | BBox: [378, 103, 425, 138]
     [3] car | Conf: 0.941 | BBox: [341, 56, 364, 74]
     ... 외 30대

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 33대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 8개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 15개
     [Lane 1] Type: white_solid | Points: 16개
     [Lane 2] Type: white_dotted | Points: 22개
     ... 외 5개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 0개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0002.jpg (3.1ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
======================================================================


======================================================================
[video_test] 🎬 프레임 #3 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
⏱️  Pipeline 처리 시간: 188.6ms

📦 YOLO 검출 결과:
   🚗 차량: 29대
   🚶 횡단보도: 0개
   🛑 정지선: 0개

   차량 상세:
     [1] car | Conf: 0.959 | BBox: [229, 140, 279, 184]
     [2] car | Conf: 0.913 | BBox: [339, 55, 357, 69]
     [3] car | Conf: 0.906 | BBox: [302, 174, 541, 262]
     ... 외 26대

🎯 Tracker 추적 결과:
   추적 중인 차량: 1대

   추적 차량 상세:
     [Track ID: 19] BBox: [229, 140, 279, 184]

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 9개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 13개
     [Lane 1] Type: white_solid | Points: 53개
     [Lane 2] Type: white_solid | Points: 34개
     ... 외 6개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 849개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 0개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0003.jpg (4.4ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
======================================================================

  🔄 차선 변경: Track 19, Lane 4 → 3
🚨 중앙선 침범 위반!
  - Track ID: 27
  - Intrusion ratio: 21.62%

======================================================================
🚨 위반 감지! (Violation ID: 0)
======================================================================
📍 위반 유형: 중앙선 침범 (Type 5)
🚗 차량 Track ID: 27
🎯 신뢰도: 95.00%
📊 프레임: 3
📦 BBox: [302, 174, 540, 262]

📋 추가 정보:
  - center_line_x: 449.25
  - vehicle_center_x: 421.33
  - distance_to_center: 27.92
  - vehicle_width: 238.33
  - intrusion_ratio: 0.22
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_0_type5_track27_frame3.jpg

[video_test] 🚨 위반 감지 - Type 5 | Track 27 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 27)
  - 이미지: violation_27_5_20251116_220010_violation.jpg
  - 차량 크롭: violation_27_5_20251116_220010_vehicle.jpg
[video_test] 🚀 실시간 모드: 즉시 업로드 시작 (Track 27)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: CENTER_LINE (Type 5)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T13:00:10Z
  - 파일 경로:
    ✅ sceneImage: violation_27_5_20251116_220010_violation.jpg (95,059 bytes)
    ✅ licensePlateImage: violation_27_5_20251116_220010_plate.jpg (4,229 bytes)
    ✅ carImage: violation_27_5_20251116_220010_vehicle.jpg (8,498 bytes)

🔍 [DEBUG] 백엔드 API 요청 본문:
{
  "cctvId": 12889,
  "violationTypeCode": "CENTER_LINE",
  "licensePlate": "39나2764",
  "detectedAt": "2025-11-16T13:00:10Z",
  "videoSize": 0,
  "sceneImageSize": 95059,
  "plateImageSize": 4229,
  "carImageSize": 8498,
  "metadata": {
    "track_id": 27,
    "confidence": 0.95,
    "frame_idx": 3
  }
}

🔍 [DEBUG] 백엔드 API 응답:
{
  "success": true,
  "data": {
    "violationId": 51,
    "status": "PENDING",
    "expiresAt": "2025-11-17T02:23:37.114869Z",
    "uploads": {
      "video": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/11/16/violation_51_video.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251117%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251117T012337Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=5643db4e5e4ba2ead21cc8eceb43350b57bc62bcda7cef1430cd0fa84f35ef92",
        "s3Key": "2025/11/16/violation_51_video.mp4",
        "fileId": 102,
        "expiresAt": 3600
      },
      "sceneImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/11/16/violation_51_scene.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251117%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251117T012337Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=8f350e6adf90c63ea4d5ccf8373fbf705baacaf6acf931a354c229398b3209fb",
        "s3Key": "2025/11/16/violation_51_scene.jpg",
        "fileId": 103,
        "expiresAt": 3600
      },
      "plateImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/11/16/violation_51_plate.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251117%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251117T012337Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=174213839a04ef8e0231858bbbe11313207f24ff6904e2ef1b14ea73fce352f0",
        "s3Key": "2025/11/16/violation_51_plate.jpg",
        "fileId": 104,
        "expiresAt": 3600
      },
      "carImage": {
        "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/2025/11/16/violation_51_car.jpg?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIATNFAIZJCXIW7IUIN%2F20251117%2Fap-northeast-2%2Fs3%2Faws4_request&X-Amz-Date=20251117T012337Z&X-Amz-Expires=600&X-Amz-SignedHeaders=content-type%3Bhost&X-Amz-Signature=b971470d1f52465da2538fe68dee2e84b2acf86b7adb790ba0d2125888154d6f",
        "s3Key": "2025/11/16/violation_51_car.jpg",
        "fileId": 105,
        "expiresAt": 3600
      }
    },
    "violation": {
      "type": "중앙선 침범",
      "fineAmount": 60000
    },
    "createdAt": "2025-11-17T01:23:37.106354Z"
  }
}
✅ 위반 이벤트 생성 성공 (이벤트 ID: Unknown)
[video_test] 📤 S3 업로드 시작 (Event ID: None)
[video_test] ⚠️  video 파일 없음: None
  🔄 차선 변경: Track 19, Lane 3 → 0
🚨 실선구간 차선변경 위반!
  - Track ID: 25
  - Lane 2 → 3 (white_solid 넘김)
  🔄 차선 변경: Track 25, Lane 2 → 3
  🔄 차선 변경: Track 26, Lane 2 → 4
🚨 중앙선 침범 위반!
  - Track ID: 26
  - Intrusion ratio: 14.58%
  🔄 차선 변경: Track 27, Lane 8 → 2
🚨 중앙선 침범 위반!
  - Track ID: 27
  - Intrusion ratio: 10.94%
🚨 실선구간 차선변경 위반!
  - Track ID: 28
  - Lane 2 → 3 (white_solid 넘김)
  🔄 차선 변경: Track 28, Lane 2 → 3
  🔄 차선 변경: Track 29, Lane 4 → 6
  🔄 차선 변경: Track 30, Lane 0 → 5
  🔄 차선 변경: Track 31, Lane 0 → 5
  🔄 차선 변경: Track 33, Lane 0 → 5
🚨 실선구간 차선변경 위반!
  - Track ID: 36
  - Lane 2 → 3 (white_solid 넘김)
  🔄 차선 변경: Track 36, Lane 2 → 3
  🔄 차선 변경: Track 38, Lane 0 → 5
  🔄 차선 변경: Track 39, Lane 0 → 5
  🔄 차선 변경: Track 44, Lane 0 → 5
  🔄 차선 변경: Track 49, Lane 5 → 7
  🔄 차선 변경: Track 50, Lane 0 → 7
  🔄 차선 변경: Track 53, Lane 0 → 5
🚨 동시 차로변경 위반!
  - Lane 5로 6대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 7로 0대 진입 (거리 조건 충족)

======================================================================
🚨 위반 감지! (Violation ID: 1)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 19
🎯 신뢰도: 95.00%
📊 프레임: 4
📦 BBox: [228, 139, 279, 185]

📋 추가 정보:
  - first_change: {'frame': 3, 'from': 4, 'to': 3}
  - second_change: {'frame': 4, 'from': 3, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_1_type4_track19_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 2)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 25
🎯 신뢰도: 95.00%
📊 프레임: 4
📦 BBox: [332, 47, 349, 62]

📋 추가 정보:
  - from_lane: 2
  - to_lane: 3
  - crossed_lane_id: 2
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_2_type1_track25_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 3)
======================================================================
📍 위반 유형: 중앙선 침범 (Type 5)
🚗 차량 Track ID: 26
🎯 신뢰도: 95.00%
📊 프레임: 4
📦 BBox: [365, 71, 391, 92]

📋 추가 정보:
  - center_line_x: 373.00
  - vehicle_center_x: 378.00
  - distance_to_center: 5.00
  - vehicle_width: 26.67
  - intrusion_ratio: 0.15
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_3_type5_track26_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 4)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 28
🎯 신뢰도: 95.00%
📊 프레임: 4
📦 BBox: [300, 78, 328, 99]

📋 추가 정보:
  - from_lane: 2
  - to_lane: 3
  - crossed_lane_id: 2
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_4_type1_track28_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 5)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 36
🎯 신뢰도: 95.00%
📊 프레임: 4
📦 BBox: [307, 45, 323, 59]

📋 추가 정보:
  - from_lane: 2
  - to_lane: 3
  - crossed_lane_id: 2
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_5_type1_track36_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 6)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 33
🎯 신뢰도: 90.00%
📊 프레임: 4
📦 BBox: [68, 97, 98, 137]

📋 추가 정보:
  - to_lane: 5
  - total_vehicles: 6
  - events: [{'track_id': 30, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 33, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 38, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 39, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 44, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 53, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_6_type2_track33_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 7)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 38
🎯 신뢰도: 90.00%
📊 프레임: 4
📦 BBox: [68, 120, 79, 158]

📋 추가 정보:
  - to_lane: 5
  - total_vehicles: 6
  - events: [{'track_id': 30, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 33, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 38, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 39, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 44, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 53, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_7_type2_track38_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 8)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 39
🎯 신뢰도: 90.00%
📊 프레임: 4
📦 BBox: [77, 136, 131, 178]

📋 추가 정보:
  - to_lane: 5
  - total_vehicles: 6
  - events: [{'track_id': 30, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 33, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 38, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 39, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 44, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 53, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_8_type2_track39_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 9)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 44
🎯 신뢰도: 90.00%
📊 프레임: 4
📦 BBox: [69, 88, 119, 119]

📋 추가 정보:
  - to_lane: 5
  - total_vehicles: 6
  - events: [{'track_id': 30, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 33, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 38, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 39, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 44, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 53, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_9_type2_track44_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 10)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 53
🎯 신뢰도: 90.00%
📊 프레임: 4
📦 BBox: [100, 82, 131, 111]

📋 추가 정보:
  - to_lane: 5
  - total_vehicles: 6
  - events: [{'track_id': 30, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 33, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 38, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 39, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 44, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 53, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_10_type2_track53_frame4.jpg

======================================================================
🚨 위반 감지! (Violation ID: 11)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 30
🎯 신뢰도: 90.00%
📊 프레임: 4
📦 BBox: [103, 137, 185, 224]

📋 추가 정보:
  - to_lane: 5
  - total_vehicles: 6
  - events: [{'track_id': 30, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 33, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 38, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 39, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 44, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}, {'track_id': 53, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 0, 'to_lane': 5}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_11_type2_track30_frame4.jpg

[video_test] 🚨 위반 감지 - Type 4 | Track 19 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 19)
  - 이미지: violation_19_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_19_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 25 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 25)
  - 이미지: violation_25_1_20251116_220010_violation.jpg
  - 차량 크롭: violation_25_1_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 5 | Track 26 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 26)
  - 이미지: violation_26_5_20251116_220010_violation.jpg
  - 차량 크롭: violation_26_5_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 5 | Track 27 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 27)
  - 이미지: violation_27_5_20251116_220010_violation.jpg
  - 차량 크롭: violation_27_5_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 28 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 28)
  - 이미지: violation_28_1_20251116_220010_violation.jpg
  - 차량 크롭: violation_28_1_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 36 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 36)
  - 이미지: violation_36_1_20251116_220010_violation.jpg
  - 차량 크롭: violation_36_1_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 33 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 33)
  - 이미지: violation_33_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_33_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 38 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 38)
  - 이미지: violation_38_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_38_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 39 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 39)
  - 이미지: violation_39_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_39_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 44 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 44)
  - 이미지: violation_44_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_44_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 53 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 53)
  - 이미지: violation_53_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_53_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 30 | conf=0.90
[video_test] ✅ sceneImage 업로드 성공: violation_27_5_20251116_220010_violation.jpg
[video_test] ⚠️  plateImage 파일 없음: None
[video_test] 📦 실시간 산출물 생성 완료 (Track 30)
  - 이미지: violation_30_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_30_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
[video_test] ✅ carImage 업로드 성공: violation_27_5_20251116_220010_vehicle.jpg
[video_test] 🎉 업로드 완료 (성공: 2/4)
🚨 실선구간 차선변경 위반!
  - Track ID: 19
  - Lane 0 → 1 (white_solid 넘김)
  🔄 차선 변경: Track 19, Lane 0 → 1
  🔄 차선 변경: Track 25, Lane 3 → 2
  🔄 차선 변경: Track 26, Lane 4 → 2
🚨 중앙선 침범 위반!
  - Track ID: 27
  - Intrusion ratio: 1.21%
  🔄 차선 변경: Track 28, Lane 3 → 2
  🔄 차선 변경: Track 29, Lane 6 → 0
  🔄 차선 변경: Track 30, Lane 5 → 0
  🔄 차선 변경: Track 31, Lane 5 → 0
  🔄 차선 변경: Track 33, Lane 5 → 0
  🔄 차선 변경: Track 36, Lane 3 → 2
  🔄 차선 변경: Track 38, Lane 5 → 0
  🔄 차선 변경: Track 39, Lane 5 → 0
  🔄 차선 변경: Track 44, Lane 5 → 0
  🔄 차선 변경: Track 49, Lane 7 → 5
  🔄 차선 변경: Track 50, Lane 7 → 5
  🔄 차선 변경: Track 53, Lane 5 → 0
  🔄 차선 변경: Track 57, Lane 5 → 0
🚨 중앙선 침범 위반!
  - Track ID: 60
  - Intrusion ratio: 29.03%
🚨 동시 차로변경 위반!
  - Lane 0로 8대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 7로 0대 진입 (거리 조건 충족)

======================================================================
🚨 위반 감지! (Violation ID: 12)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 19
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [228, 140, 279, 185]

📋 추가 정보:
  - from_lane: 0
  - to_lane: 1
  - crossed_lane_id: 0
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_12_type1_track19_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 13)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 25
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [332, 47, 349, 62]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 2, 'to': 3}
  - second_change: {'frame': 5, 'from': 3, 'to': 2}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_13_type4_track25_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 14)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 26
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [365, 71, 391, 92]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 2, 'to': 4}
  - second_change: {'frame': 5, 'from': 4, 'to': 2}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_14_type4_track26_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 15)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 28
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [300, 78, 328, 99]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 2, 'to': 3}
  - second_change: {'frame': 5, 'from': 3, 'to': 2}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_15_type4_track28_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 16)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 29
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [69, 154, 163, 244]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 4, 'to': 6}
  - second_change: {'frame': 5, 'from': 6, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_16_type4_track29_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 17)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 30
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [129, 136, 178, 210]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_17_type4_track30_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 18)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 31
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [115, 104, 158, 138]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_18_type4_track31_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 19)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 33
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [68, 98, 92, 142]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_19_type4_track33_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 20)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 36
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [307, 45, 323, 59]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 2, 'to': 3}
  - second_change: {'frame': 5, 'from': 3, 'to': 2}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_20_type4_track36_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 21)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 38
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [68, 120, 79, 158]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_21_type4_track38_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 22)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 39
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [78, 122, 131, 164]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_22_type4_track39_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 23)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 44
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [69, 88, 119, 119]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_23_type4_track44_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 24)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 49
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [223, 46, 244, 67]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 5, 'to': 7}
  - second_change: {'frame': 5, 'from': 7, 'to': 5}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_24_type4_track49_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 25)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 50
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [206, 44, 221, 59]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 7}
  - second_change: {'frame': 5, 'from': 7, 'to': 5}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_25_type4_track50_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 26)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 53
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [100, 81, 140, 106]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 0, 'to': 5}
  - second_change: {'frame': 5, 'from': 5, 'to': 0}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_26_type4_track53_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 27)
======================================================================
📍 위반 유형: 중앙선 침범 (Type 5)
🚗 차량 Track ID: 60
🎯 신뢰도: 95.00%
📊 프레임: 5
📦 BBox: [378, 212, 572, 344]

📋 추가 정보:
  - center_line_x: 483.00
  - vehicle_center_x: 474.67
  - distance_to_center: 8.33
  - vehicle_width: 193.67
  - intrusion_ratio: 0.29
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_27_type5_track60_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 28)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 57
🎯 신뢰도: 90.00%
📊 프레임: 5
📦 BBox: [96, 119, 140, 153]

📋 추가 정보:
  - to_lane: 0
  - total_vehicles: 8
  - events: [{'track_id': 29, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 6, 'to_lane': 0}, {'track_id': 30, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 31, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 33, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 38, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 39, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 44, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 57, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_28_type2_track57_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 29)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 29
🎯 신뢰도: 90.00%
📊 프레임: 5
📦 BBox: [69, 154, 163, 244]

📋 추가 정보:
  - to_lane: 0
  - total_vehicles: 8
  - events: [{'track_id': 29, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 6, 'to_lane': 0}, {'track_id': 30, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 31, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 33, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 38, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 39, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 44, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 57, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_29_type2_track29_frame5.jpg

======================================================================
🚨 위반 감지! (Violation ID: 30)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 31
🎯 신뢰도: 90.00%
📊 프레임: 5
📦 BBox: [115, 104, 158, 138]

📋 추가 정보:
  - to_lane: 0
  - total_vehicles: 8
  - events: [{'track_id': 29, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 6, 'to_lane': 0}, {'track_id': 30, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 31, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 33, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 38, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 39, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 44, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}, {'track_id': 57, 'frame': 5, 'time': 0.3333333333333333, 'from_lane': 5, 'to_lane': 0}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_30_type2_track31_frame5.jpg

[video_test] 🚨 위반 감지 - Type 1 | Track 19 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 19)
  - 이미지: violation_19_1_20251116_220010_violation.jpg
  - 차량 크롭: violation_19_1_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 19 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 19)
  - 이미지: violation_19_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_19_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 25 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 25)
  - 이미지: violation_25_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_25_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 26 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 26)
  - 이미지: violation_26_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_26_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 5 | Track 27 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 27)
  - 이미지: violation_27_5_20251116_220010_violation.jpg
  - 차량 크롭: violation_27_5_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 28 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 28)
  - 이미지: violation_28_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_28_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 29 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 29)
  - 이미지: violation_29_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_29_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 30 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 30)
  - 이미지: violation_30_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_30_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 31 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 31)
  - 이미지: violation_31_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_31_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 33 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 33)
  - 이미지: violation_33_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_33_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 36 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 36)
  - 이미지: violation_36_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_36_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 38 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 38)
  - 이미지: violation_38_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_38_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 39 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 39)
  - 이미지: violation_39_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_39_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 44 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 44)
  - 이미지: violation_44_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_44_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 49 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 49)
  - 이미지: violation_49_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_49_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 50 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 50)
  - 이미지: violation_50_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_50_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 53 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 53)
  - 이미지: violation_53_4_20251116_220010_violation.jpg
  - 차량 크롭: violation_53_4_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 5 | Track 60 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 60)
  - 이미지: violation_60_5_20251116_220010_violation.jpg
  - 차량 크롭: violation_60_5_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 33 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 33)
  - 이미지: violation_33_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_33_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 38 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 38)
  - 이미지: violation_38_2_20251116_220010_violation.jpg
  - 차량 크롭: violation_38_2_20251116_220010_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 39 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 39)
  - 이미지: violation_39_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_39_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 44 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 44)
  - 이미지: violation_44_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_44_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 57 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 57)
  - 이미지: violation_57_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_57_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 29 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 29)
  - 이미지: violation_29_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_29_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 30 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 30)
  - 이미지: violation_30_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_30_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 31 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 31)
  - 이미지: violation_31_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_31_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 33 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 33)
  - 이미지: violation_33_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_33_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 44 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 44)
  - 이미지: violation_44_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_44_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 38 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 38)
  - 이미지: violation_38_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_38_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 39 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 39)
  - 이미지: violation_39_2_20251116_220011_violation.jpg
  - 차량 크롭: violation_39_2_20251116_220011_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 19, Lane 1 → 5
  🔄 차선 변경: Track 27, Lane 2 → 11
🚨 중앙선 침범 위반!
  - Track ID: 27
  - Intrusion ratio: 33.33%
  🔄 차선 변경: Track 28, Lane 2 → 7
  🔄 차선 변경: Track 29, Lane 0 → 10
  🔄 차선 변경: Track 30, Lane 0 → 10
  🔄 차선 변경: Track 31, Lane 0 → 3
  🔄 차선 변경: Track 32, Lane 0 → 3
  🔄 차선 변경: Track 33, Lane 0 → 3
  🔄 차선 변경: Track 37, Lane 0 → 7

