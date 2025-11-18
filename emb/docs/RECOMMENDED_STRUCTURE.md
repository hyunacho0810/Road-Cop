(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python -m emb.ai.v5.run_integrated_service
/home/roadcop/workspace/S13P31A302/venv/lib/python3.10/site-packages/matplotlib/projections/__init__.py:63: UserWarning: Unable to import Axes3D. This may be due to multiple versions of Matplotlib being installed (e.g. as a system package and as a pip package). As a result, the 3D projection is not available.
  warnings.warn("Unable to import Axes3D. This may be due to multiple versions of "
======================================================================
🚗 Road-Cop v5 통합 서비스 시작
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
차량 모델 로드: emb/ai/v5/checkpoints/car_detect/best_car.engine  (runtime=TensorRT)
횡단보도/정지선 모델 로드: emb/ai/v5/checkpoints/yolo_crosswalk/best.engine  (runtime=TensorRT)
YOLO 듀얼 모델 초기화 완료
  - Device: cuda (arg=0)
  - Conf: 0.3, IoU: 0.5
  - Vehicle classes: {2: 'car', 3: 'motorcycle', 5: 'bus', 7: 'truck'}
  - Crosswalk ID: 4, Stopline ID: 5
  - Every N frames for crosswalk: 3
  - imgsz (vehicle/crosswalk): 960/640

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net 차선 검출기 초기화...
🛣️ TensorRT LaneSeg 모델 로드: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
🛣️ Loading TensorRT U-Net engine: emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.engine
[11/16/2025-20:56:16] [TRT] [I] Loaded engine size: 60 MiB
[11/16/2025-20:56:16] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/16/2025-20:56:16] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +59, now: CPU 0, GPU 59 (MiB)
[11/16/2025-20:56:16] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +111, now: CPU 0, GPU 170 (MiB)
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
🛣️  NormalRoadHandler 초기화
  - Lane distance: 30.0px
  - Straddle time: 3.0초
  - Lane change window: 3.0초
  - Simultaneous window: 4.0초

[6/8] 위반 추적기 초기화...

[7/8] 프레임 버퍼, 미래 프레임 수집기, 산출물 생성기 초기화...
📦 FrameBuffer 초기화
  - Buffer: 1.0초 (15 프레임)
  - FPS: 15.0
WARNING ⚠️ Unable to automatically guess model task, assuming 'task=detect'. Explicitly define task for your model, i.e. 'task=detect', 'segment', 'classify','pose' or 'obb'.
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

======================================================================
[video_test] 🎬 프레임 #1 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
Loading emb/ai/v5/checkpoints/yolo_crosswalk/best.engine for TensorRT inference...
Loading emb/ai/v5/checkpoints/car_detect/best_car.engine for TensorRT inference...
[11/16/2025-20:56:19] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/16/2025-20:56:19] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/16/2025-20:56:19] [TRT] [I] Loaded engine size: 9 MiB
[11/16/2025-20:56:19] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/16/2025-20:56:19] [TRT] [I] Loaded engine size: 9 MiB
[11/16/2025-20:56:19] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/16/2025-20:56:19] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +12, now: CPU 0, GPU 182 (MiB)
[11/16/2025-20:56:19] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +9, now: CPU 0, GPU 191 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/yolo_crosswalk/best.engine'
[11/16/2025-20:56:19] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +15, now: CPU 0, GPU 191 (MiB)
[11/16/2025-20:56:19] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +1, GPU +21, now: CPU 1, GPU 212 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/car_detect/best_car.engine'
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [69.375, 91.5, 299.9375, 218.625]
⏱️  Pipeline 처리 시간: 1842.7ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.958 | BBox: [512, 146, 560, 169]
     [2] car | Conf: 0.886 | BBox: [329, 140, 368, 162]
     [3] car | Conf: 0.885 | BBox: [472, 123, 514, 142]

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 3대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2787개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0001.jpg (52.1ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
   👁️ imshow + waitKey 비용: 4104.1ms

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
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [69.375, 91.5, 299.9375, 218.625]
⏱️  Pipeline 처리 시간: 75.7ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.963 | BBox: [353, 130, 392, 150]
     [2] car | Conf: 0.945 | BBox: [467, 171, 511, 193]
     [3] car | Conf: 0.324 | BBox: [296, 124, 330, 143]

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 3대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2787개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0002.jpg (4.8ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
   👁️ imshow + waitKey 비용: 8.2ms
======================================================================


======================================================================
[video_test] 🎬 프레임 #3 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [69.375, 91.5, 299.9375, 218.625]
⏱️  Pipeline 처리 시간: 62.1ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.944 | BBox: [470, 171, 513, 193]
     [2] car | Conf: 0.857 | BBox: [347, 129, 387, 149]

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 2대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2787개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0003.jpg (3.2ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
   👁️ imshow + waitKey 비용: 3.4ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [73.03125, 100.75, 300.625, 224.75]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [73.03125, 100.75, 300.625, 224.75]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [73.03125, 100.75, 300.625, 224.75]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.5, 100.8125, 300.75, 224.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.5, 100.8125, 300.75, 224.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.5, 100.8125, 300.75, 224.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.5625, 101.0, 299.875, 225.25]

======================================================================
[video_test] 🎬 프레임 #11 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.5625, 101.0, 299.875, 225.25]
⏱️  Pipeline 처리 시간: 53.8ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.962 | BBox: [335, 128, 373, 147]
     [2] car | Conf: 0.855 | BBox: [493, 175, 537, 197]

🎯 Tracker 추적 결과:
   추적 중인 차량: 2대

   추적 차량 상세:
     [Track ID: 4] BBox: [335, 128, 373, 147]
     [Track ID: 5] BBox: [493, 175, 537, 197]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1201개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2608개
   👁️ imshow + waitKey 비용: 3.3ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.5625, 101.0, 299.875, 225.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.625, 100.625, 300.375, 224.875]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.625, 100.625, 300.375, 224.875]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [72.625, 100.625, 300.375, 224.875]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [73.0625, 100.625, 300.8125, 225.0]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [73.0625, 100.625, 300.8125, 225.0]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 16
  - Overlap: 66.43%
📹 Clip 생성: 15 past + 0 future = 15 total
🎬 영상 생성 중...
Loading emb/ai/v5/checkpoints/license_plate_detect/kr_license_plate_detector.engine for TensorRT inference...
[11/16/2025-20:56:26] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/16/2025-20:56:26] [TRT] [I] Loaded engine size: 24 MiB
[11/16/2025-20:56:26] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +21, now: CPU 1, GPU 233 (MiB)
[11/16/2025-20:56:26] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +11, now: CPU 1, GPU 244 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v5/checkpoints/license_plate_detect/kr_license_plate_detector.engine'
  ⚠️  번호판 검출/인식 실패: input size torch.Size([1, 3, 640, 640]) not equal to max model size (1, 3, 640, 384)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 0)
  - 위반 이미지: violation_6_6_20251116_205626_violation.jpg
  - 4초 영상: violation_6_6_20251116_205626_clip.mp4
  - 차량 크롭: violation_6_6_20251116_205626_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_6_6_20251116_205626_metadata.json

[video_test] 🚨 위반 감지 - Type 6 | Track 6 | Violation ID: 0
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 0 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: STOP_LINE (Type 6)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T11:56:26Z
  - 파일 경로:
    ✅ video: violation_6_6_20251116_205626_clip.mp4 (342,300 bytes)
    ✅ sceneImage: violation_6_6_20251116_205626_violation.jpg (24,533 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_6_6_20251116_205626_vehicle_masked.jpg (1,107 bytes)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [73.0625, 100.625, 300.8125, 225.0]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 17
  - Overlap: 66.29%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [74.75, 101.9375, 300.75, 225.75]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 18
  - Overlap: 69.98%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [74.75, 101.9375, 300.75, 225.75]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 19
  - Overlap: 67.59%

======================================================================
[video_test] 🎬 프레임 #21 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [74.75, 101.9375, 300.75, 225.75]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 20
  - Overlap: 67.59%
⏱️  Pipeline 처리 시간: 46.5ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.941 | BBox: [337, 128, 375, 149]
     [2] car | Conf: 0.684 | BBox: [520, 177, 568, 198]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 4] BBox: [337, 128, 375, 149]
     [Track ID: 5] BBox: [520, 177, 568, 198]
     [Track ID: 6] BBox: [297, 126, 331, 144]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1757개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2596개
   👁️ imshow + waitKey 비용: 4.2ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.34375, 101.75, 300.875, 225.5]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 21
  - Overlap: 66.04%
✅ 위반 이벤트 생성 성공 (이벤트 ID: Unknown)
[video_test] 📤 S3 업로드 시작 (Event ID: None)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.34375, 101.75, 300.875, 225.5]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 22
  - Overlap: 66.04%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.34375, 101.75, 300.875, 225.5]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 23
  - Overlap: 66.04%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.5, 101.5, 301.6875, 225.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 24
  - Overlap: 49.21%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.5, 101.5, 301.6875, 225.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 25
  - Overlap: 49.21%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.5, 101.5, 301.6875, 225.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 26
  - Overlap: 49.21%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 101.625, 302.375, 225.375]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 27
  - Overlap: 59.70%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 101.625, 302.375, 225.375]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 28
  - Overlap: 59.70%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 101.625, 302.375, 225.375]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 29
  - Overlap: 59.70%

======================================================================
[video_test] 🎬 프레임 #31 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.71875, 101.875, 301.1875, 225.625]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 30
  - Overlap: 61.19%
⏱️  Pipeline 처리 시간: 62.6ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.941 | BBox: [338, 128, 376, 150]
     [2] car | Conf: 0.836 | BBox: [546, 182, 594, 207]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 4] BBox: [338, 128, 376, 150]
     [Track ID: 5] BBox: [546, 182, 594, 207]
     [Track ID: 6] BBox: [297, 126, 331, 144]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1787개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2719개
   👁️ imshow + waitKey 비용: 5.4ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.71875, 101.875, 301.1875, 225.625]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 31
  - Overlap: 61.19%
[video_test] ✅ video 업로드 성공: violation_6_6_20251116_205626_clip.mp4
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.71875, 101.875, 301.1875, 225.625]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 32
  - Overlap: 61.19%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 101.1875, 302.5625, 224.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 33
  - Overlap: 64.95%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 101.1875, 302.5625, 224.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 34
  - Overlap: 64.95%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 101.1875, 302.5625, 224.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 35
  - Overlap: 64.95%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.53125, 100.875, 303.5, 224.5]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 36
  - Overlap: 65.44%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.53125, 100.875, 303.5, 224.5]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 37
  - Overlap: 65.44%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.53125, 100.875, 303.5, 224.5]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 38
  - Overlap: 65.44%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.875, 100.8125, 302.875, 223.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 39
  - Overlap: 61.58%

======================================================================
[video_test] 🎬 프레임 #41 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[video_test] ✅ sceneImage 업로드 성공: violation_6_6_20251116_205626_violation.jpg
[video_test] ⚠️  plateImage 파일 없음: None
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.875, 100.8125, 302.875, 223.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 40
  - Overlap: 61.58%
⏱️  Pipeline 처리 시간: 60.4ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.960 | BBox: [339, 127, 377, 149]
     [2] car | Conf: 0.609 | BBox: [228, 119, 260, 136]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 4] BBox: [339, 127, 377, 149]
     [Track ID: 5] BBox: [558, 185, 605, 209]
     [Track ID: 6] BBox: [297, 126, 331, 144]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1769개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2693개
   👁️ imshow + waitKey 비용: 6.8ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.875, 100.8125, 302.875, 223.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 41
  - Overlap: 61.58%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 99.625, 303.875, 223.375]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 42
  - Overlap: 61.07%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 99.625, 303.875, 223.375]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 43
  - Overlap: 61.07%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.75, 99.625, 303.875, 223.375]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 44
  - Overlap: 61.07%
[video_test] ✅ carImage 업로드 성공: violation_6_6_20251116_205626_vehicle_masked.jpg
[video_test] 🎉 업로드 완료 (성공: 3/4)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.21875, 99.625, 303.9375, 222.875]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 45
  - Overlap: 58.94%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.21875, 99.625, 303.9375, 222.875]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 46
  - Overlap: 12.49%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 46
  - Overlap: 58.94%
📹 Clip 생성: 15 past + 0 future = 15 total
🎬 영상 생성 중...
  ⚠️  번호판 검출/인식 실패: input size torch.Size([1, 3, 640, 640]) not equal to max model size (1, 3, 640, 384)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 1)
  - 위반 이미지: violation_4_6_20251116_205628_violation.jpg
  - 4초 영상: violation_4_6_20251116_205628_clip.mp4
  - 차량 크롭: violation_4_6_20251116_205628_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_4_6_20251116_205628_metadata.json

[video_test] 🚨 위반 감지 - Type 6 | Track 4 | Violation ID: 1
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 1 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: STOP_LINE (Type 6)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T11:56:28Z
  - 파일 경로:
    ✅ video: violation_4_6_20251116_205628_clip.mp4 (343,507 bytes)
    ✅ sceneImage: violation_4_6_20251116_205628_violation.jpg (25,076 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_4_6_20251116_205628_vehicle_masked.jpg (1,615 bytes)
⚠️  시도 1/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 684, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.21875, 99.625, 303.9375, 222.875]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 47
  - Overlap: 12.49%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 47
  - Overlap: 53.95%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.625, 98.875, 304.3125, 222.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.625, 98.875, 304.3125, 222.5]

======================================================================
[video_test] 🎬 프레임 #51 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.625, 98.875, 304.3125, 222.5]
⏱️  Pipeline 처리 시간: 37.4ms

📦 YOLO 검출 결과:
   🚗 차량: 1대
   🚶 횡단보도: 2개
   🛑 정지선: 1개

   차량 상세:
     [1] car | Conf: 0.342 | BBox: [179, 122, 215, 148]

🎯 Tracker 추적 결과:
   추적 중인 차량: 4대

   추적 차량 상세:
     [Track ID: 4] BBox: [322, 125, 361, 144]
     [Track ID: 5] BBox: [555, 184, 605, 211]
     [Track ID: 6] BBox: [289, 120, 329, 142]
     ... 외 1대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 2425개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2817개
   👁️ imshow + waitKey 비용: 4.9ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.6875, 99.4375, 304.75, 222.5]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 51
  - Overlap: 14.74%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 51
  - Overlap: 49.38%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.6875, 99.4375, 304.75, 222.5]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 52
  - Overlap: 14.74%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 52
  - Overlap: 49.38%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.6875, 99.4375, 304.75, 222.5]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 53
  - Overlap: 14.74%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 53
  - Overlap: 49.38%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.78125, 99.0, 303.75, 222.375]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 54
  - Overlap: 14.49%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 54
  - Overlap: 57.50%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.78125, 99.0, 303.75, 222.375]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 55
  - Overlap: 14.49%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 55
  - Overlap: 57.50%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.78125, 99.0, 303.75, 222.375]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 56
  - Overlap: 14.49%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 56
  - Overlap: 57.50%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.5, 99.0625, 304.5625, 223.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 57
  - Overlap: 15.54%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 57
  - Overlap: 55.62%

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 605
  처리 프레임: 58
  처리 FPS: 5.79
  입력 FPS: 60.43
  큐 상태
    - frame_queue: 2/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 181
    - FPS 제한: 0
    - 총 드롭: 181
  추론 성능
    - 평균 추론시간: 93.8ms
    - 최대 추론시간: 1842.7ms
  업로드
    - 성공: 3
    - 실패: 1
  위반 감지: 2건
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.5, 99.0625, 304.5625, 223.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 58
  - Overlap: 15.54%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 58
  - Overlap: 55.62%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [75.5, 99.0625, 304.5625, 223.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 59
  - Overlap: 15.54%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 59
  - Overlap: 55.62%

======================================================================
[video_test] 🎬 프레임 #61 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [76.9375, 98.5, 305.5, 222.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 60
  - Overlap: 16.28%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 60
  - Overlap: 52.50%
⏱️  Pipeline 처리 시간: 58.8ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.884 | BBox: [181, 123, 217, 148]
     [2] car | Conf: 0.814 | BBox: [223, 111, 260, 129]

🎯 Tracker 추적 결과:
   추적 중인 차량: 5대

   추적 차량 상세:
     [Track ID: 4] BBox: [322, 125, 361, 144]
     [Track ID: 5] BBox: [555, 184, 605, 211]
     [Track ID: 6] BBox: [289, 120, 329, 142]
     ... 외 2대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 2991개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2657개
   👁️ imshow + waitKey 비용: 4.5ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [76.9375, 98.5, 305.5, 222.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 61
  - Overlap: 16.28%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 61
  - Overlap: 52.50%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [76.9375, 98.5, 305.5, 222.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 62
  - Overlap: 16.28%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 62
  - Overlap: 52.50%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.4375, 98.75, 305.5625, 222.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 63
  - Overlap: 16.58%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 63
  - Overlap: 53.12%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.4375, 98.75, 305.5625, 222.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 64
  - Overlap: 16.58%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 64
  - Overlap: 53.12%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.4375, 98.75, 305.5625, 222.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 65
  - Overlap: 16.58%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 65
  - Overlap: 53.12%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.125, 98.8125, 305.6875, 221.625]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 66
  - Overlap: 17.35%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 66
  - Overlap: 51.88%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.125, 98.8125, 305.6875, 221.625]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 67
  - Overlap: 17.35%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 67
  - Overlap: 51.88%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.125, 98.8125, 305.6875, 221.625]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 68
  - Overlap: 17.35%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 68
  - Overlap: 51.88%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.90625, 98.625, 306.3125, 221.5]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 69
  - Overlap: 18.74%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 69
  - Overlap: 49.27%

======================================================================
[video_test] 🎬 프레임 #71 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.90625, 98.625, 306.3125, 221.5]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 70
  - Overlap: 18.74%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 70
  - Overlap: 49.27%
⏱️  Pipeline 처리 시간: 43.3ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.952 | BBox: [214, 110, 250, 128]
     [2] car | Conf: 0.920 | BBox: [182, 123, 218, 147]

🎯 Tracker 추적 결과:
   추적 중인 차량: 5대

   추적 차량 상세:
     [Track ID: 4] BBox: [322, 125, 361, 144]
     [Track ID: 5] BBox: [558, 186, 608, 213]
     [Track ID: 6] BBox: [289, 120, 329, 142]
     ... 외 2대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 2967개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2664개
   👁️ imshow + waitKey 비용: 3.4ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.90625, 98.625, 306.3125, 221.5]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 71
  - Overlap: 18.74%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 71
  - Overlap: 49.27%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.5, 98.75, 305.9375, 221.25]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 72
  - Overlap: 20.36%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 72
  - Overlap: 48.65%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.5, 98.75, 305.9375, 221.25]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 73
  - Overlap: 20.36%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 73
  - Overlap: 48.65%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.5, 98.75, 305.9375, 221.25]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 74
  - Overlap: 20.36%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 74
  - Overlap: 48.65%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.53125, 98.75, 306.5, 221.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 75
  - Overlap: 20.36%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 75
  - Overlap: 48.65%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.53125, 98.75, 306.5, 221.125]
🚨 정지선 침범 위반!
  - Track ID: 4
  - Frame: 76
  - Overlap: 20.36%
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 76
  - Overlap: 48.65%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.53125, 98.75, 306.5, 221.125]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 77
  - Overlap: 48.65%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.65625, 98.625, 307.375, 221.0]
🚨 정지선 침범 위반!
  - Track ID: 6
  - Frame: 78
  - Overlap: 47.40%
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.65625, 98.625, 307.375, 221.0]

======================================================================
[video_test] 🎬 프레임 #81 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.65625, 98.625, 307.375, 221.0]
⏱️  Pipeline 처리 시간: 58.2ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.981 | BBox: [216, 109, 251, 127]
     [2] car | Conf: 0.941 | BBox: [184, 125, 219, 147]
     [3] car | Conf: 0.415 | BBox: [561, 189, 611, 214]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [561, 189, 611, 214]
     [Track ID: 7] BBox: [184, 125, 219, 147]
     [Track ID: 8] BBox: [216, 109, 251, 127]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1784개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2724개
   👁️ imshow + waitKey 비용: 5.7ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.15625, 98.625, 307.9375, 220.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.15625, 98.625, 307.9375, 220.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.15625, 98.625, 307.9375, 220.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.09375, 98.6875, 308.3125, 220.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.09375, 98.6875, 308.3125, 220.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.09375, 98.6875, 308.3125, 220.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.34375, 98.75, 308.375, 220.0]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.34375, 98.75, 308.375, 220.0]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.34375, 98.75, 308.375, 220.0]

======================================================================
[video_test] 🎬 프레임 #91 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.8125, 99.4375, 308.3125, 220.625]
⏱️  Pipeline 처리 시간: 51.9ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.988 | BBox: [216, 107, 253, 127]
     [2] car | Conf: 0.955 | BBox: [184, 123, 220, 146]
     [3] car | Conf: 0.396 | BBox: [560, 191, 610, 218]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [560, 191, 610, 218]
     [Track ID: 7] BBox: [184, 123, 220, 146]
     [Track ID: 8] BBox: [216, 107, 253, 127]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1808개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2745개
   👁️ imshow + waitKey 비용: 4.6ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.8125, 99.4375, 308.3125, 220.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.8125, 99.4375, 308.3125, 220.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.96875, 99.1875, 309.25, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.96875, 99.1875, 309.25, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.96875, 99.1875, 309.25, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.25, 99.3125, 309.25, 220.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.25, 99.3125, 309.25, 220.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.25, 99.3125, 309.25, 220.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.15625, 99.9375, 308.8125, 220.25]

======================================================================
[video_test] 🎬 프레임 #101 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.15625, 99.9375, 308.8125, 220.25]
⏱️  Pipeline 처리 시간: 41.6ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.794 | BBox: [216, 109, 254, 127]
     [2] car | Conf: 0.704 | BBox: [185, 124, 220, 146]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [561, 193, 609, 218]
     [Track ID: 7] BBox: [185, 124, 220, 146]
     [Track ID: 8] BBox: [216, 109, 254, 127]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1784개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2744개
   👁️ imshow + waitKey 비용: 4.4ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.15625, 99.9375, 308.8125, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.0625, 100.0, 309.5, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.0625, 100.0, 309.5, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.0625, 100.0, 309.5, 220.25]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.3125, 100.4375, 309.5625, 220.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.3125, 100.4375, 309.5625, 220.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.3125, 100.4375, 309.5625, 220.5]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.46875, 100.5625, 309.6875, 220.375]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.46875, 100.5625, 309.6875, 220.375]

======================================================================
[video_test] 🎬 프레임 #111 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.46875, 100.5625, 309.6875, 220.375]
⏱️  Pipeline 처리 시간: 42.3ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.960 | BBox: [218, 109, 255, 127]
     [2] car | Conf: 0.938 | BBox: [186, 123, 221, 146]
     [3] car | Conf: 0.804 | BBox: [561, 194, 610, 223]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [561, 194, 610, 223]
     [Track ID: 7] BBox: [186, 123, 221, 146]
     [Track ID: 8] BBox: [218, 109, 255, 127]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1808개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2759개
   👁️ imshow + waitKey 비용: 4.5ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.0, 100.625, 309.8125, 220.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.0, 100.625, 309.8125, 220.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.0, 100.625, 309.8125, 220.125]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.4375, 100.625, 309.4375, 219.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.4375, 100.625, 309.4375, 219.625]
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [79.4375, 100.625, 309.4375, 219.625]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 116
  - Dwell time: 5.0초
📹 Clip 생성: 15 past + 0 future = 15 total
🎬 영상 생성 중...
  ⚠️  번호판 검출/인식 실패: input size torch.Size([1, 3, 640, 640]) not equal to max model size (1, 3, 640, 384)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 2)
  - 위반 이미지: violation_7_7_20251116_205632_violation.jpg
  - 4초 영상: violation_7_7_20251116_205632_clip.mp4
  - 차량 크롭: violation_7_7_20251116_205632_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_7_7_20251116_205632_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 7 | Violation ID: 2
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 2 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T11:56:32Z
  - 파일 경로:
    ✅ video: violation_7_7_20251116_205632_clip.mp4 (348,978 bytes)
    ✅ sceneImage: violation_7_7_20251116_205632_violation.jpg (25,411 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_7_7_20251116_205632_vehicle_masked.jpg (1,617 bytes)
✅ 위반 이벤트 생성 성공 (이벤트 ID: Unknown)
[video_test] 📤 S3 업로드 시작 (Event ID: None)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.9375, 99.4375, 310.375, 218.375]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 117
  - Dwell time: 5.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.9375, 99.4375, 310.375, 218.375]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 118
  - Dwell time: 5.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.9375, 99.4375, 310.375, 218.375]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 119
  - Dwell time: 5.2초

======================================================================
[video_test] 🎬 프레임 #121 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.0625, 98.0, 311.1875, 217.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 120
  - Dwell time: 5.3초
⏱️  Pipeline 처리 시간: 59.9ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.961 | BBox: [216, 105, 253, 125]
     [2] car | Conf: 0.840 | BBox: [162, 125, 199, 155]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [560, 197, 608, 224]
     [Track ID: 7] BBox: [162, 125, 199, 155]
     [Track ID: 8] BBox: [216, 105, 253, 125]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1868개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2676개
   👁️ imshow + waitKey 비용: 4.5ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.0625, 98.0, 311.1875, 217.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 121
  - Dwell time: 5.3초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [77.0625, 98.0, 311.1875, 217.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 122
  - Dwell time: 5.4초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.46875, 98.1875, 311.9375, 216.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 123
  - Dwell time: 5.5초
[video_test] ✅ video 업로드 성공: violation_7_7_20251116_205632_clip.mp4
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.46875, 98.1875, 311.9375, 216.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 124
  - Dwell time: 5.5초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [78.46875, 98.1875, 311.9375, 216.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 125
  - Dwell time: 5.6초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.5625, 96.8125, 313.5625, 216.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 126
  - Dwell time: 5.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.5625, 96.8125, 313.5625, 216.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 127
  - Dwell time: 5.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [80.5625, 96.8125, 313.5625, 216.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 128
  - Dwell time: 5.8초
[video_test] ✅ sceneImage 업로드 성공: violation_7_7_20251116_205632_violation.jpg
[video_test] ⚠️  plateImage 파일 없음: None
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [82.5625, 97.3125, 314.125, 216.0]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 129
  - Dwell time: 5.9초

======================================================================
[video_test] 🎬 프레임 #131 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [82.5625, 97.3125, 314.125, 216.0]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 130
  - Dwell time: 5.9초
⏱️  Pipeline 처리 시간: 51.1ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.765 | BBox: [217, 104, 254, 123]
     [2] car | Conf: 0.311 | BBox: [564, 199, 615, 227]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [564, 199, 615, 227]
     [Track ID: 7] BBox: [134, 141, 175, 171]
     [Track ID: 8] BBox: [217, 104, 254, 123]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1922개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2637개
   👁️ imshow + waitKey 비용: 4.0ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [82.5625, 97.3125, 314.125, 216.0]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 131
  - Dwell time: 6.0초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [85.25, 97.0, 316.75, 214.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 132
  - Dwell time: 6.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [85.25, 97.0, 316.75, 214.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 133
  - Dwell time: 6.1초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 133
  - Dwell time: 5.0초
📹 Clip 생성: 15 past + 0 future = 15 total
🎬 영상 생성 중...
[video_test] ✅ carImage 업로드 성공: violation_7_7_20251116_205632_vehicle_masked.jpg
[video_test] 🎉 업로드 완료 (성공: 3/4)
  ⚠️  번호판 검출/인식 실패: input size torch.Size([1, 3, 640, 640]) not equal to max model size (1, 3, 640, 384)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 3)
  - 위반 이미지: violation_8_7_20251116_205633_violation.jpg
  - 4초 영상: violation_8_7_20251116_205633_clip.mp4
  - 차량 크롭: violation_8_7_20251116_205633_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_8_7_20251116_205633_metadata.json

[video_test] 🚨 위반 감지 - Type 7 | Track 8 | Violation ID: 3
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 3 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: TAILGATING (Type 7)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T11:56:33Z
  - 파일 경로:
    ✅ video: violation_8_7_20251116_205633_clip.mp4 (348,804 bytes)
    ✅ sceneImage: violation_8_7_20251116_205633_violation.jpg (25,465 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_8_7_20251116_205633_vehicle_masked.jpg (1,476 bytes)
⚠️  시도 1/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 684, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [85.25, 97.0, 316.75, 214.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 134
  - Dwell time: 6.2초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 134
  - Dwell time: 5.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [90.34375, 97.5, 319.0, 215.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 135
  - Dwell time: 6.3초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 135
  - Dwell time: 5.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [90.34375, 97.5, 319.0, 215.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 136
  - Dwell time: 6.3초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 136
  - Dwell time: 5.2초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [90.34375, 97.5, 319.0, 215.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 137
  - Dwell time: 6.4초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 137
  - Dwell time: 5.3초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [91.75, 97.9375, 320.0, 214.625]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 138
  - Dwell time: 6.5초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 138
  - Dwell time: 5.3초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [91.75, 97.9375, 320.0, 214.625]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 139
  - Dwell time: 6.5초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 139
  - Dwell time: 5.4초

======================================================================
[video_test] 🎬 프레임 #141 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [91.75, 97.9375, 320.0, 214.625]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 140
  - Dwell time: 6.6초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 140
  - Dwell time: 5.5초
⏱️  Pipeline 처리 시간: 40.3ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.869 | BBox: [173, 100, 210, 119]
     [2] car | Conf: 0.720 | BBox: [573, 201, 626, 229]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 5] BBox: [573, 201, 626, 229]
     [Track ID: 7] BBox: [134, 141, 175, 171]
     [Track ID: 8] BBox: [173, 100, 210, 119]

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1922개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2623개
   👁️ imshow + waitKey 비용: 4.2ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [92.1875, 98.25, 320.25, 215.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 141
  - Dwell time: 6.7초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 141
  - Dwell time: 5.5초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [92.1875, 98.25, 320.25, 215.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 142
  - Dwell time: 6.7초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 142
  - Dwell time: 5.6초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [92.1875, 98.25, 320.25, 215.125]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 143
  - Dwell time: 6.8초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 143
  - Dwell time: 5.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [95.25, 97.875, 321.875, 214.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 144
  - Dwell time: 6.9초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 144
  - Dwell time: 5.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [95.25, 97.875, 321.875, 214.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 145
  - Dwell time: 6.9초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 145
  - Dwell time: 5.8초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [95.25, 97.875, 321.875, 214.875]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 146
  - Dwell time: 7.0초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 146
  - Dwell time: 5.9초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [96.78125, 97.75, 323.0, 214.75]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 147
  - Dwell time: 7.1초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 147
  - Dwell time: 5.9초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [96.78125, 97.75, 323.0, 214.75]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 148
  - Dwell time: 7.1초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 148
  - Dwell time: 6.0초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [96.78125, 97.75, 323.0, 214.75]
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 149
  - Dwell time: 7.2초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 149
  - Dwell time: 6.1초

======================================================================
[video_test] 🎬 프레임 #151 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [97.0, 97.75, 323.625, 214.5]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 150
  - Overlap: 39.28%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 150
  - Dwell time: 7.3초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 150
  - Dwell time: 6.1초
📹 Clip 생성: 15 past + 0 future = 15 total
🎬 영상 생성 중...
  ⚠️  번호판 검출/인식 실패: input size torch.Size([1, 3, 640, 640]) not equal to max model size (1, 3, 640, 384)
  ⚠️  저장할 번호판 이미지가 없습니다
⏱️  Pipeline 처리 시간: 170.2ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.883 | BBox: [173, 101, 209, 119]
     [2] car | Conf: 0.791 | BBox: [105, 189, 140, 227]
     [3] car | Conf: 0.432 | BBox: [576, 200, 628, 229]

🎯 Tracker 추적 결과:
   추적 중인 차량: 4대

   추적 차량 상세:
     [Track ID: 5] BBox: [576, 200, 628, 229]
     [Track ID: 7] BBox: [134, 141, 175, 171]
     [Track ID: 8] BBox: [173, 101, 209, 119]
     ... 외 1대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 1738개
   🔴 빨간색 픽셀 (위반 bbox): 5137개
   🔵 파란색 픽셀 (횡단보도): 2097개
   👁️ imshow + waitKey 비용: 4.3ms
======================================================================


[video_test] 📦 5가지 산출물 완성 (Violation ID: 4)
  - 위반 이미지: violation_9_6_20251116_205634_violation.jpg
  - 4초 영상: violation_9_6_20251116_205634_clip.mp4
  - 차량 크롭: violation_9_6_20251116_205634_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_9_6_20251116_205634_metadata.json

[video_test] 🚨 위반 감지 - Type 6 | Track 9 | Violation ID: 4
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 4 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: STOP_LINE (Type 6)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T11:56:34Z
  - 파일 경로:
    ✅ video: violation_9_6_20251116_205634_clip.mp4 (257,270 bytes)
    ✅ sceneImage: violation_9_6_20251116_205634_violation.jpg (25,490 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_9_6_20251116_205634_vehicle_masked.jpg (2,033 bytes)
⚠️  시도 1/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 684, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [97.0, 97.75, 323.625, 214.5]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 151
  - Overlap: 39.28%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 151
  - Dwell time: 7.3초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 151
  - Dwell time: 6.2초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [97.0, 97.75, 323.625, 214.5]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 152
  - Overlap: 39.28%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 152
  - Dwell time: 7.4초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 152
  - Dwell time: 6.3초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [99.5625, 97.25, 325.0, 213.125]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 153
  - Overlap: 41.79%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 153
  - Overlap: 30.06%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 153
  - Dwell time: 7.5초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 153
  - Dwell time: 6.3초
📹 Clip 생성: 15 past + 0 future = 15 total
🎬 영상 생성 중...
  ⚠️  번호판 검출/인식 실패: input size torch.Size([1, 3, 640, 640]) not equal to max model size (1, 3, 640, 384)
  ⚠️  저장할 번호판 이미지가 없습니다

[video_test] 📦 5가지 산출물 완성 (Violation ID: 5)
  - 위반 이미지: violation_10_6_20251116_205634_violation.jpg
  - 4초 영상: violation_10_6_20251116_205634_clip.mp4
  - 차량 크롭: violation_10_6_20251116_205634_vehicle_masked.jpg
  - 번호판 크롭: None
  - JSON: violation_10_6_20251116_205634_metadata.json

[video_test] 🚨 위반 감지 - Type 6 | Track 10 | Violation ID: 5
  → 미래 프레임 수집 시작 (2초간 30프레임 수집 후 5가지 산출물 생성)
⏳ 위반 ID 5 산출물 생성 대기 중...
✅ 5가지 산출물 확인 완료 (0.0초)

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: STOP_LINE (Type 6)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T11:56:35Z
  - 파일 경로:
    ✅ video: violation_10_6_20251116_205634_clip.mp4 (251,356 bytes)
    ✅ sceneImage: violation_10_6_20251116_205634_violation.jpg (26,046 bytes)
    ❌ licensePlateImage: None (0 bytes)
    ✅ carImage: violation_10_6_20251116_205634_vehicle_masked.jpg (2,394 bytes)
⚠️  시도 1/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v5/service/integrated_service.py", line 684, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [99.5625, 97.25, 325.0, 213.125]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 154
  - Overlap: 41.79%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 154
  - Overlap: 30.06%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 154
  - Dwell time: 7.5초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 154
  - Dwell time: 6.4초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [99.5625, 97.25, 325.0, 213.125]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 155
  - Overlap: 41.79%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 155
  - Overlap: 30.06%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 155
  - Dwell time: 7.6초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 155
  - Dwell time: 6.5초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [100.75, 97.1875, 325.875, 212.375]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 156
  - Overlap: 53.27%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 156
  - Overlap: 34.47%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 156
  - Dwell time: 7.7초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 156
  - Dwell time: 6.5초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [100.75, 97.1875, 325.875, 212.375]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 157
  - Overlap: 53.27%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 157
  - Overlap: 34.47%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 157
  - Dwell time: 7.7초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 157
  - Dwell time: 6.6초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [100.75, 97.1875, 325.875, 212.375]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 158
  - Overlap: 53.27%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 158
  - Overlap: 34.47%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 158
  - Dwell time: 7.8초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 158
  - Dwell time: 6.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [102.3125, 94.1875, 328.125, 212.0]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 159
  - Overlap: 51.84%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 159
  - Overlap: 30.33%
🚨 꼬리물기 위반 감지!
  - Track ID: 7
  - Frame: 159
  - Dwell time: 7.9초
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 159
  - Dwell time: 6.7초

======================================================================
[video_test] 🎬 프레임 #161 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [102.3125, 94.1875, 328.125, 212.0]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 160
  - Overlap: 51.84%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 160
  - Overlap: 30.33%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 160
  - Dwell time: 6.8초
⏱️  Pipeline 처리 시간: 53.5ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.856 | BBox: [176, 99, 212, 117]
     [2] car | Conf: 0.834 | BBox: [43, 262, 90, 315]
     [3] car | Conf: 0.746 | BBox: [580, 197, 637, 227]

🎯 Tracker 추적 결과:
   추적 중인 차량: 5대

   추적 차량 상세:
     [Track ID: 5] BBox: [580, 197, 637, 227]
     [Track ID: 8] BBox: [176, 99, 212, 117]
     [Track ID: 9] BBox: [105, 189, 140, 227]
     ... 외 2대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 3570개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2623개
   👁️ imshow + waitKey 비용: 5.2ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [102.3125, 94.1875, 328.125, 212.0]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 161
  - Overlap: 51.84%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 161
  - Overlap: 30.33%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 161
  - Dwell time: 6.9초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [105.03125, 93.5625, 328.75, 211.25]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 162
  - Overlap: 52.13%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 162
  - Overlap: 28.68%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 162
  - Dwell time: 6.9초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [105.03125, 93.5625, 328.75, 211.25]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 163
  - Overlap: 52.13%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 163
  - Overlap: 28.68%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 163
  - Dwell time: 7.0초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [105.03125, 93.5625, 328.75, 211.25]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 164
  - Overlap: 52.13%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 164
  - Overlap: 28.68%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 164
  - Dwell time: 7.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [106.0, 94.5, 329.875, 211.0]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 165
  - Overlap: 52.37%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 165
  - Overlap: 26.75%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 165
  - Dwell time: 7.1초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [106.0, 94.5, 329.875, 211.0]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 166
  - Overlap: 52.37%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 166
  - Overlap: 26.75%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 166
  - Dwell time: 7.2초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [106.0, 94.5, 329.875, 211.0]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 167
  - Overlap: 52.37%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 167
  - Overlap: 26.75%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 167
  - Dwell time: 7.3초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.875, 92.875, 332.5, 209.75]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 168
  - Overlap: 58.84%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 168
  - Overlap: 27.30%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 168
  - Dwell time: 7.3초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.875, 92.875, 332.5, 209.75]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 169
  - Overlap: 58.84%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 169
  - Overlap: 27.30%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 169
  - Dwell time: 7.4초

======================================================================
[video_test] 🎬 프레임 #171 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.875, 92.875, 332.5, 209.75]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 170
  - Overlap: 58.84%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 170
  - Overlap: 27.30%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 170
  - Dwell time: 7.5초
⏱️  Pipeline 처리 시간: 61.1ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.899 | BBox: [182, 98, 218, 117]
     [2] car | Conf: 0.852 | BBox: [591, 196, 640, 226]
     [3] car | Conf: 0.708 | BBox: [25, 284, 80, 337]

🎯 Tracker 추적 결과:
   추적 중인 차량: 5대

   추적 차량 상세:
     [Track ID: 5] BBox: [591, 196, 640, 226]
     [Track ID: 8] BBox: [182, 98, 218, 117]
     [Track ID: 9] BBox: [105, 189, 140, 227]
     ... 외 2대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 3569개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2649개
   👁️ imshow + waitKey 비용: 4.7ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.625, 94.875, 331.5, 210.875]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 171
  - Overlap: 52.37%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 171
  - Overlap: 26.75%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 171
  - Dwell time: 7.5초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.625, 94.875, 331.5, 210.875]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 172
  - Overlap: 52.37%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 172
  - Overlap: 26.75%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 172
  - Dwell time: 7.6초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.625, 94.875, 331.5, 210.875]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 173
  - Overlap: 52.37%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 173
  - Overlap: 26.75%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 173
  - Dwell time: 7.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.0625, 97.0625, 330.25, 213.125]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 174
  - Overlap: 55.60%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 174
  - Overlap: 31.99%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 174
  - Dwell time: 7.7초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.0625, 97.0625, 330.25, 213.125]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 175
  - Overlap: 55.60%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 175
  - Overlap: 31.99%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 175
  - Dwell time: 7.8초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.0625, 97.0625, 330.25, 213.125]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 176
  - Overlap: 55.60%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 176
  - Overlap: 31.99%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 176
  - Dwell time: 7.9초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [107.09375, 97.25, 330.5, 214.5]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 177
  - Overlap: 56.25%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 177
  - Overlap: 35.02%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 177
  - Dwell time: 7.9초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [107.09375, 97.25, 330.5, 214.5]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 178
  - Overlap: 56.25%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 178
  - Overlap: 35.02%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 178
  - Dwell time: 8.0초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [107.09375, 97.25, 330.5, 214.5]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 179
  - Overlap: 56.25%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 179
  - Overlap: 35.02%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 179
  - Dwell time: 8.1초

======================================================================
[video_test] 🎬 프레임 #181 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.65625, 98.375, 331.875, 214.75]
🚨 정지선 침범 위반!
  - Track ID: 9
  - Frame: 180
  - Overlap: 56.25%
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 180
  - Overlap: 35.02%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 180
  - Dwell time: 8.1초
⏱️  Pipeline 처리 시간: 60.7ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.885 | BBox: [183, 101, 218, 119]
     [2] car | Conf: 0.739 | BBox: [25, 286, 81, 340]
     [3] car | Conf: 0.549 | BBox: [585, 199, 640, 230]

🎯 Tracker 추적 결과:
   추적 중인 차량: 5대

   추적 차량 상세:
     [Track ID: 5] BBox: [585, 199, 640, 230]
     [Track ID: 8] BBox: [183, 101, 218, 119]
     [Track ID: 9] BBox: [105, 189, 140, 227]
     ... 외 2대

🛣️  차선 검출 결과:
   씬 타입: intersection
   검출된 차선: 0개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 3605개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2559개
   👁️ imshow + waitKey 비용: 5.0ms
======================================================================

[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.65625, 98.375, 331.875, 214.75]
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 181
  - Overlap: 35.02%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 181
  - Dwell time: 8.2초
[Scene] crosswalk count = 2
[Scene] → Intersection detected (횡단보도 2개)
[Scene] → Intersection zone: [108.65625, 98.375, 331.875, 214.75]
🚨 정지선 침범 위반!
  - Track ID: 10
  - Frame: 182
  - Overlap: 35.02%
🚨 꼬리물기 위반 감지!
  - Track ID: 8
  - Frame: 182
  - Dwell time: 8.3초

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 1044
  처리 프레임: 183
  처리 FPS: 9.14
  입력 FPS: 52.15
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 287
    - FPS 제한: 0
    - 총 드롭: 287
  추론 성능
    - 평균 추론시간: 54.4ms
    - 최대 추론시간: 1842.7ms
  업로드
    - 성공: 6
    - 실패: 4
  위반 감지: 6건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 1044
  처리 프레임: 183
  처리 FPS: 6.09
  입력 FPS: 34.77
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 287
    - FPS 제한: 0
    - 총 드롭: 287
  추론 성능
    - 평균 추론시간: 54.4ms
    - 최대 추론시간: 1842.7ms
  업로드
    - 성공: 6
    - 실패: 4
  위반 감지: 6건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 1044
  처리 프레임: 183
  처리 FPS: 4.57
  입력 FPS: 26.08
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 287
    - FPS 제한: 0
    - 총 드롭: 287
  추론 성능
    - 평균 추론시간: 54.4ms
    - 최대 추론시간: 1842.7ms
  업로드
    - 성공: 6
    - 실패: 4
  위반 감지: 6건
======================================================================


======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 1044
  처리 프레임: 183
  처리 FPS: 3.66
  입력 FPS: 20.86
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 287
    - FPS 제한: 0
    - 총 드롭: 287
  추론 성능
    - 평균 추론시간: 54.4ms
    - 최대 추론시간: 1842.7ms
  업로드
    - 성공: 6
    - 실패: 4
  위반 감지: 6건
======================================================================

^C
⚠️ Ctrl+C 종료

🛑 서비스 종료 중...
[video_test] Capture 스레드 종료
[video_test] Inference 스레드 종료
[video_test] Uploader 스레드 종료
✅ 서비스 종료 완료

🛑 서비스 종료 중...
✅ 서비스 종료 완료
QObject::killTimer: Timers cannot be stopped from another thread
QObject::~QObject: Timers cannot be stopped from another thread
(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ 


