roadcop@roadcop-desktop:~$ cd workspace/S13P31A302/
roadcop@roadcop-desktop:~/workspace/S13P31A302$ source venv/bin/activate
(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python -m emb.ai.v4.run_integrated_service
2025-11-16 19:36:05.869504044 [W:onnxruntime:Default, device_discovery.cc:164 DiscoverDevicesForPlatform] GPU device discovery failed: device_discovery.cc:89 ReadFileContents Failed to open file: "/sys/class/drm/card0/device/vendor"
/home/roadcop/workspace/S13P31A302/venv/lib/python3.10/site-packages/matplotlib/projections/__init__.py:63: UserWarning: Unable to import Axes3D. This may be due to multiple versions of Matplotlib being installed (e.g. as a system package and as a pip package). As a result, the 3D projection is not available.
  warnings.warn("Unable to import Axes3D. This may be due to multiple versions of "
======================================================================
🚗 Road-Cop v4 통합 서비스 시작
======================================================================
======================================================================
🚗 Road-Cop v3 초기화
======================================================================
MQTT 연결 실패: timed out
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
🚗 차량 검출 YOLO 모델 로드 중: emb/ai/v4/checkpoints/car_detect/best_car.pt
✓ 차량 모델 초기화 완료
  - Vehicle classes (COCO): ['car', 'motorcycle', 'bus', 'truck']
🚶 횡단보도/정지선 검출 YOLO 모델 로드 중: emb/ai/v4/checkpoints/yolo_crosswalk/best.pt
✓ 횡단보도/정지선 모델 초기화 완료
  - Crosswalk class ID: 4
  - Stopline class ID: 5

✓ YOLO 듀얼 모델 초기화 완료
  - Device: cuda
  - Conf threshold: 0.3

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net Segmentation 검출기 초기화...
🛣️  U-Net Segmentation 모델 로드 중: emb/ai/v4/checkpoints/line_detect/lane_seg_epoch40.pt
✓ U-Net Segmentation 초기화 완료
  - Device: cuda
  - Input size: 640x360
  - Epoch: 40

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
⏱️  Pipeline 처리 시간: 7411.5ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.958 | BBox: [512, 146, 560, 169]
     [2] car | Conf: 0.890 | BBox: [329, 140, 368, 162]
     [3] car | Conf: 0.884 | BBox: [471, 122, 514, 142]

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 3대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 8개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 30개
     [Lane 1] Type: white_dotted | Points: 14개
     [Lane 2] Type: white_dotted | Points: 18개
     ... 외 5개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2698개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0001.jpg (34.9ms)
      (이 파일을 열어서 바운딩박스 확인 가능)

======================================================================
📊 실시간 통계
======================================================================

[video_test]
  총 입력 프레임: 570
  처리 프레임: 0
  처리 FPS: 0.00
  입력 FPS: 56.93
  큐 상태
    - frame_queue: 2/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 189
    - FPS 제한: 0
    - 총 드롭: 189
  추론 성능
    - 평균 추론시간: 0.0ms
    - 최대 추론시간: 0.0ms
  업로드
    - 성공: 0
    - 실패: 0
  위반 감지: 0건
======================================================================

   👁️ imshow + waitKey 비용: 3336.8ms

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
⏱️  Pipeline 처리 시간: 460.3ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.957 | BBox: [217, 110, 254, 129]
     [2] car | Conf: 0.923 | BBox: [181, 123, 217, 148]
     [3] car | Conf: 0.488 | BBox: [561, 184, 607, 212]

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 3대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 9개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 12개
     [Lane 1] Type: white_solid | Points: 32개
     [Lane 2] Type: white_dotted | Points: 14개
     ... 외 6개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2672개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0002.jpg (4.9ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
   👁️ imshow + waitKey 비용: 6.5ms
======================================================================


======================================================================
[video_test] 🎬 프레임 #3 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
⏱️  Pipeline 처리 시간: 300.0ms

📦 YOLO 검출 결과:
   🚗 차량: 3대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.952 | BBox: [214, 109, 250, 128]
     [2] car | Conf: 0.934 | BBox: [182, 123, 218, 148]
     [3] car | Conf: 0.630 | BBox: [559, 185, 608, 213]

🎯 Tracker 추적 결과:
   추적 중인 차량: 0대
   ⚠️  추적 중인 차량 없음!
   💡 힌트: min_hits=3 프레임 이상 검출되어야 추적 시작
   💡 YOLO는 3대 검출했지만 아직 min_hits 조건 미달

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 9개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 21개
     [Lane 1] Type: white_solid | Points: 30개
     [Lane 2] Type: white_dotted | Points: 13개
     ... 외 6개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 0개
   🔵 파란색 픽셀 (횡단보도): 2715개
   💾 디버그 프레임 저장: /tmp/debug_video_test_frame_0003.jpg (3.6ms)
      (이 파일을 열어서 바운딩박스 확인 가능)
   👁️ imshow + waitKey 비용: 3.6ms
======================================================================

  🔄 차선 변경: Track 4, Lane 5 → 4
  🔄 차선 변경: Track 5, Lane 5 → 4
  🔄 차선 변경: Track 6, Lane 5 → 4
  🔄 차선 변경: Track 4, Lane 4 → 3
  🔄 차선 변경: Track 5, Lane 4 → 3
  🔄 차선 변경: Track 6, Lane 4 → 3

======================================================================
🚨 위반 감지! (Violation ID: 0)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 4
🎯 신뢰도: 95.00%
📊 프레임: 6
📦 BBox: [216, 107, 252, 128]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 5, 'to': 4}
  - second_change: {'frame': 6, 'from': 4, 'to': 3}
  - time_diff: 0.13
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_0_type4_track4_frame6.jpg

======================================================================
🚨 위반 감지! (Violation ID: 1)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 5
🎯 신뢰도: 95.00%
📊 프레임: 6
📦 BBox: [184, 123, 219, 146]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 5, 'to': 4}
  - second_change: {'frame': 6, 'from': 4, 'to': 3}
  - time_diff: 0.13
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_1_type4_track5_frame6.jpg

======================================================================
🚨 위반 감지! (Violation ID: 2)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 6
🎯 신뢰도: 95.00%
📊 프레임: 6
📦 BBox: [562, 189, 610, 217]

📋 추가 정보:
  - first_change: {'frame': 4, 'from': 5, 'to': 4}
  - second_change: {'frame': 6, 'from': 4, 'to': 3}
  - time_diff: 0.13
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_2_type4_track6_frame6.jpg

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193638_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193638_vehicle.jpg

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 🚀 실시간 모드: 즉시 업로드 시작 (Track 4)
오프라인 상태 -> 큐에 저장

[video_test] 🌐 백엔드 API 요청 시작
  - 엔드포인트: https://roadcop.store/api/v1/violations
  - CCTV ID: 12889 (Camera: video_test)
  - 위반 타입: DOUBLE_LANE_CHANGE (Type 4)
  - 번호판: N/A
  - 탐지 시각: 2025-11-16T10:36:38Z
  - 파일 경로:
    ✅ sceneImage: violation_4_4_20251116_193638_violation.jpg (119,371 bytes)
    ✅ licensePlateImage: violation_4_4_20251116_193638_plate.jpg (927 bytes)
    ✅ carImage: violation_4_4_20251116_193638_vehicle.jpg (1,459 bytes)

🔍 [DEBUG] 백엔드 API 요청 본문:
{
  "cctvId": 12889,
  "violationTypeCode": "DOUBLE_LANE_CHANGE",
  "licensePlate": "미인식",
  "detectedAt": "2025-11-16T10:36:38Z",
  "videoSize": 0,
  "sceneImageSize": 119371,
  "plateImageSize": 927,
  "carImageSize": 1459,
  "metadata": {
    "track_id": 4,
    "confidence": 0.95,
    "frame_idx": 6
  }
}
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193638_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193638_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193638_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193638_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 3 → 1
  🔄 차선 변경: Track 5, Lane 3 → 1
  🔄 차선 변경: Track 6, Lane 3 → 5

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193638_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193638_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193638_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193638_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193638_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193638_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
⚠️  시도 1/3: 알 수 없는 오류: 'eventId'
⚠️  시도 2/3: HTTP 오류: 409
   상세: {'success': False, 'error': {'message': '중복된 이벤트입니다.', 'details': None}}
[video_test] ❌ 업로드 오류: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v4/service/integrated_service.py", line 688, in _upload_to_s3
    response = self.backend_client.create_violation(
  File "/home/roadcop/workspace/S13P31A302/emb/src/api/backend_client.py", line 158, in create_violation
    response.raise_for_status()
  File "/usr/lib/python3/dist-packages/requests/models.py", line 943, in raise_for_status
    raise HTTPError(http_error_msg, response=self)
requests.exceptions.HTTPError: 409 Client Error: Conflict for url: https://roadcop.store/api/v1/violations
  🔄 차선 변경: Track 4, Lane 1 → 3
  🔄 차선 변경: Track 5, Lane 1 → 4
  🔄 차선 변경: Track 6, Lane 5 → 3
🚨 동시 차로변경 위반!
  - Lane 4로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 0대 진입 (거리 조건 충족)

======================================================================
🚨 위반 감지! (Violation ID: 3)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 5
🎯 신뢰도: 90.00%
📊 프레임: 8
📦 BBox: [185, 123, 220, 146]

📋 추가 정보:
  - to_lane: 4
  - total_vehicles: 1
  - events: [{'track_id': 5, 'frame': 4, 'time': 0.26666666666666666, 'from_lane': 5, 'to_lane': 4}, {'track_id': 5, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 1, 'to_lane': 4}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_3_type2_track5_frame8.jpg

======================================================================
🚨 위반 감지! (Violation ID: 4)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 4
🎯 신뢰도: 90.00%
📊 프레임: 8
📦 BBox: [217, 108, 254, 127]

📋 추가 정보:
  - to_lane: 3
  - total_vehicles: 2
  - events: [{'track_id': 4, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 6, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 4, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 1, 'to_lane': 3}, {'track_id': 6, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 5, 'to_lane': 3}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_4_type2_track4_frame8.jpg

======================================================================
🚨 위반 감지! (Violation ID: 5)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 6
🎯 신뢰도: 90.00%
📊 프레임: 8
📦 BBox: [559, 192, 610, 218]

📋 추가 정보:
  - to_lane: 3
  - total_vehicles: 2
  - events: [{'track_id': 4, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 6, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 4, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 1, 'to_lane': 3}, {'track_id': 6, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 5, 'to_lane': 3}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_5_type2_track6_frame8.jpg

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 5, Lane 4 → 3
🚨 동시 차로변경 위반!
  - Lane 4로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

======================================================================
[video_test] 🎬 프레임 #11 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
  🔄 차선 변경: Track 4, Lane 3 → 6
  🔄 차선 변경: Track 5, Lane 3 → 6
  🔄 차선 변경: Track 6, Lane 3 → 6
🚨 동시 차로변경 위반!
  - Lane 4로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 0대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 0대 진입 (거리 조건 충족)
⏱️  Pipeline 처리 시간: 279.8ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.913 | BBox: [217, 109, 254, 128]
     [2] car | Conf: 0.859 | BBox: [186, 123, 222, 146]

🎯 Tracker 추적 결과:
   추적 중인 차량: 3대

   추적 차량 상세:
     [Track ID: 4] BBox: [217, 109, 254, 128]
     [Track ID: 5] BBox: [186, 123, 222, 146]
     [Track ID: 6] BBox: [556, 194, 610, 220]

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 11개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 20개
     [Lane 1] Type: white_solid | Points: 11개
     [Lane 2] Type: white_solid | Points: 12개
     ... 외 8개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 0개
   🔴 빨간색 픽셀 (위반 bbox): 11170개
   🔵 파란색 픽셀 (횡단보도): 1899개
   ⚠️  경고: 추적 차량 3대 있는데 초록색 바운딩박스가 안 그려짐!
   🔍 원인 분석:
      - tracks 데이터 구조 문제 가능성
      - _visualize_realtime() 함수 버그 가능성
      - First track type: <class 'dict'>
      - First track keys: dict_keys(['track_id', 'bbox', 'confidence', 'class', 'age', 'hits', 'center', 'bottom_center'])
   👁️ imshow + waitKey 비용: 3.1ms
======================================================================


[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193639_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193639_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193639_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
🚨 동시 차로변경 위반!
  - Lane 4로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 0대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 6 → 3
  🔄 차선 변경: Track 5, Lane 6 → 0
  🔄 차선 변경: Track 6, Lane 6 → 5
🚨 동시 차로변경 위반!
  - Lane 4로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 0대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193640_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 3 → 4
  🔄 차선 변경: Track 5, Lane 0 → 4
  🔄 차선 변경: Track 6, Lane 5 → 4
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 0대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193640_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193640_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193640_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 4 → 1
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 1 → 4
  🔄 차선 변경: Track 5, Lane 4 → 6
  🔄 차선 변경: Track 6, Lane 4 → 6
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 4 → 5
  🔄 차선 변경: Track 5, Lane 6 → 5
  🔄 차선 변경: Track 6, Lane 6 → 5
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193641_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193641_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 5 → 3
  🔄 차선 변경: Track 5, Lane 5 → 3
  🔄 차선 변경: Track 6, Lane 5 → 4
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193642_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193642_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

======================================================================
[video_test] 🎬 프레임 #21 처리 시작
======================================================================
📐 프레임 크기: (360, 640, 3)
  🔄 차선 변경: Track 4, Lane 3 → 2
  🔄 차선 변경: Track 5, Lane 3 → 2
  🔄 차선 변경: Track 6, Lane 4 → 3
  🔄 차선 변경: Track 9, Lane 3 → 2
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)
⏱️  Pipeline 처리 시간: 290.6ms

📦 YOLO 검출 결과:
   🚗 차량: 2대
   🚶 횡단보도: 2개
   🛑 정지선: 2개

   차량 상세:
     [1] car | Conf: 0.726 | BBox: [63, 239, 105, 287]
     [2] car | Conf: 0.639 | BBox: [176, 100, 211, 118]

🎯 Tracker 추적 결과:
   추적 중인 차량: 4대

   추적 차량 상세:
     [Track ID: 4] BBox: [216, 102, 253, 123]
     [Track ID: 5] BBox: [184, 122, 220, 144]
     [Track ID: 6] BBox: [571, 199, 627, 229]
     ... 외 1대

🛣️  차선 검출 결과:
   씬 타입: normal_road
   검출된 차선: 8개

   차선 상세:
     [Lane 0] Type: white_solid | Points: 21개
     [Lane 1] Type: white_solid | Points: 37개
     [Lane 2] Type: white_dotted | Points: 18개
     ... 외 5개

🎨 시각화 결과:
   ✅ 시각화 프레임 생성됨
   📐 크기: (360, 640, 3)
   🎨 타입: uint8
   🟢 초록색 픽셀 (차량 bbox): 543개
   🔴 빨간색 픽셀 (위반 bbox): 11596개
   🔵 파란색 픽셀 (횡단보도): 1806개
   👁️ imshow + waitKey 비용: 4.0ms
======================================================================


[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
🚨 실선구간 차선변경 위반!
  - Track ID: 4
  - Lane 2 → 3 (white_solid 넘김)
  🔄 차선 변경: Track 4, Lane 2 → 3
🚨 실선구간 차선변경 위반!
  - Track ID: 5
  - Lane 2 → 3 (white_solid 넘김)
  🔄 차선 변경: Track 5, Lane 2 → 3
  🔄 차선 변경: Track 6, Lane 3 → 4
🚨 실선구간 차선변경 위반!
  - Track ID: 9
  - Lane 2 → 3 (white_solid 넘김)
  🔄 차선 변경: Track 9, Lane 2 → 3
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)

======================================================================
🚨 위반 감지! (Violation ID: 6)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 4
🎯 신뢰도: 95.00%
📊 프레임: 21
📦 BBox: [216, 102, 253, 123]

📋 추가 정보:
  - from_lane: 2
  - to_lane: 3
  - crossed_lane_id: 2
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_6_type1_track4_frame21.jpg

======================================================================
🚨 위반 감지! (Violation ID: 7)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 5
🎯 신뢰도: 95.00%
📊 프레임: 21
📦 BBox: [184, 122, 220, 144]

📋 추가 정보:
  - from_lane: 2
  - to_lane: 3
  - crossed_lane_id: 2
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_7_type1_track5_frame21.jpg

======================================================================
🚨 위반 감지! (Violation ID: 8)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 9
🎯 신뢰도: 95.00%
📊 프레임: 21
📦 BBox: [178, 98, 214, 116]

📋 추가 정보:
  - from_lane: 2
  - to_lane: 3
  - crossed_lane_id: 2
  - lane_type: white_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_8_type1_track9_frame21.jpg

======================================================================
🚨 위반 감지! (Violation ID: 9)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 9
🎯 신뢰도: 95.00%
📊 프레임: 21
📦 BBox: [178, 98, 214, 116]

📋 추가 정보:
  - first_change: {'frame': 20, 'from': 3, 'to': 2}
  - second_change: {'frame': 21, 'from': 2, 'to': 3}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_9_type4_track9_frame21.jpg

[video_test] 🚨 위반 감지 - Type 1 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_1_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_1_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_1_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_1_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_1_20251116_193643_violation.jpg
  - 차량 크롭: violation_9_1_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_4_20251116_193643_violation.jpg
  - 차량 크롭: violation_9_4_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193643_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193643_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 3 → 4
  🔄 차선 변경: Track 5, Lane 3 → 5
  🔄 차선 변경: Track 9, Lane 3 → 4
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 4 → 3
  🔄 차선 변경: Track 5, Lane 5 → 3
  🔄 차선 변경: Track 6, Lane 4 → 5
  🔄 차선 변경: Track 9, Lane 4 → 3
🚨 동시 차로변경 위반!
  - Lane 4로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)

======================================================================
🚨 위반 감지! (Violation ID: 10)
======================================================================
📍 위반 유형: 동시 차로변경 (Type 2)
🚗 차량 Track ID: 9
🎯 신뢰도: 90.00%
📊 프레임: 23
📦 BBox: [181, 100, 216, 119]

📋 추가 정보:
  - to_lane: 3
  - total_vehicles: 4
  - events: [{'track_id': 4, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 5, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 6, 'frame': 6, 'time': 0.4, 'from_lane': 4, 'to_lane': 3}, {'track_id': 4, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 1, 'to_lane': 3}, {'track_id': 6, 'frame': 8, 'time': 0.5333333333333333, 'from_lane': 5, 'to_lane': 3}, {'track_id': 5, 'frame': 9, 'time': 0.6, 'from_lane': 4, 'to_lane': 3}, {'track_id': 4, 'frame': 12, 'time': 0.8, 'from_lane': 6, 'to_lane': 3}, {'track_id': 4, 'frame': 17, 'time': 1.1333333333333333, 'from_lane': 5, 'to_lane': 3}, {'track_id': 5, 'frame': 17, 'time': 1.1333333333333333, 'from_lane': 5, 'to_lane': 3}, {'track_id': 6, 'frame': 20, 'time': 1.3333333333333333, 'from_lane': 4, 'to_lane': 3}, {'track_id': 4, 'frame': 21, 'time': 1.4, 'from_lane': 2, 'to_lane': 3}, {'track_id': 5, 'frame': 21, 'time': 1.4, 'from_lane': 2, 'to_lane': 3}, {'track_id': 9, 'frame': 21, 'time': 1.4, 'from_lane': 2, 'to_lane': 3}, {'track_id': 4, 'frame': 23, 'time': 1.5333333333333334, 'from_lane': 4, 'to_lane': 3}, {'track_id': 5, 'frame': 23, 'time': 1.5333333333333334, 'from_lane': 5, 'to_lane': 3}, {'track_id': 9, 'frame': 23, 'time': 1.5333333333333334, 'from_lane': 4, 'to_lane': 3}]
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_10_type2_track9_frame23.jpg

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
🚨 실선구간 차선변경 위반!
  - Track ID: 4
  - Lane 3 → 4 (white_solid 넘김)
  🔄 차선 변경: Track 4, Lane 3 → 4
🚨 실선구간 차선변경 위반!
  - Track ID: 5
  - Lane 3 → 4 (white_solid 넘김)
  🔄 차선 변경: Track 5, Lane 3 → 4
  🔄 차선 변경: Track 6, Lane 5 → 6
🚨 실선구간 차선변경 위반!
  - Track ID: 9
  - Lane 3 → 4 (white_solid 넘김)
  🔄 차선 변경: Track 9, Lane 3 → 4
🚨 동시 차로변경 위반!
  - Lane 4로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 1 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_1_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_1_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_1_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_1_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_1_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_1_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_4_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_4_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193644_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193644_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 4 → 5
  🔄 차선 변경: Track 5, Lane 4 → 5
  🔄 차선 변경: Track 6, Lane 6 → 7
  🔄 차선 변경: Track 9, Lane 4 → 5
  🔄 차선 변경: Track 13, Lane 8 → 9
🚨 동시 차로변경 위반!
  - Lane 4로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_9_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
  🔄 차선 변경: Track 4, Lane 5 → 4
  🔄 차선 변경: Track 5, Lane 5 → 4
  🔄 차선 변경: Track 6, Lane 7 → 6
  🔄 차선 변경: Track 9, Lane 5 → 4
🚨 실선구간 차선변경 위반!
  - Track ID: 13
  - Lane 9 → 8 (yellow_solid 넘김)
  🔄 차선 변경: Track 13, Lane 9 → 8
🚨 동시 차로변경 위반!
  - Lane 4로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 3로 4대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 1로 1대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 5로 3대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 6로 2대 진입 (거리 조건 충족)
🚨 동시 차로변경 위반!
  - Lane 2로 0대 진입 (거리 조건 충족)

======================================================================
🚨 위반 감지! (Violation ID: 11)
======================================================================
📍 위반 유형: 실선구간 차선변경 (Type 1)
🚗 차량 Track ID: 13
🎯 신뢰도: 95.00%
📊 프레임: 26
📦 BBox: [25, 286, 81, 340]

📋 추가 정보:
  - from_lane: 9
  - to_lane: 8
  - crossed_lane_id: 8
  - lane_type: yellow_solid
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_11_type1_track13_frame26.jpg

======================================================================
🚨 위반 감지! (Violation ID: 12)
======================================================================
📍 위반 유형: 2개 차로 연속변경 (Type 4)
🚗 차량 Track ID: 13
🎯 신뢰도: 95.00%
📊 프레임: 26
📦 BBox: [25, 286, 81, 340]

📋 추가 정보:
  - first_change: {'frame': 25, 'from': 8, 'to': 9}
  - second_change: {'frame': 26, 'from': 9, 'to': 8}
  - time_diff: 0.07
======================================================================

💾 시각화 프레임 저장: outputs/violations/visualizations/violation_12_type4_track13_frame26.jpg

[video_test] 🚨 위반 감지 - Type 4 | Track 4 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 5 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 6 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 9 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_9_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 1 | Track 13 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 13)
  - 이미지: violation_13_1_20251116_193645_violation.jpg
  - 차량 크롭: violation_13_1_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 4 | Track 13 | conf=0.95
[video_test] 📦 실시간 산출물 생성 완료 (Track 13)
  - 이미지: violation_13_4_20251116_193645_violation.jpg
  - 차량 크롭: violation_13_4_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 9 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 9)
  - 이미지: violation_9_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_9_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg

======================================================================  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg

[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
📊 실시간 통계

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90======================================================================


[video_test]
  총 입력 프레임: 1044
  처리 프레임: 27
  처리 FPS: 1.35
  입력 FPS: 52.14
  큐 상태
    - frame_queue: 0/3
    - upload_queue: 0/50
  드롭
    - 큐 오버플로우: 339
    - FPS 제한: 0
    - 총 드롭: 339
  추론 성능
    - 평균 추론시간: 554.3ms
    - 최대 추론시간: 7411.5ms
  업로드
    - 성공: 0
    - 실패: 1
  위반 감지: 225건
======================================================================

[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 4 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 4)
  - 이미지: violation_4_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_4_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 5 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 5)
  - 이미지: violation_5_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_5_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재

[video_test] 🚨 위반 감지 - Type 2 | Track 6 | conf=0.90
[video_test] 📦 실시간 산출물 생성 완료 (Track 6)
  - 이미지: violation_6_2_20251116_193645_violation.jpg
  - 차량 크롭: violation_6_2_20251116_193645_vehicle.jpg
[video_test] ⚠️  중복 업로드 방지: violation_id=None 이미 큐에 존재
^C
⚠️ Ctrl+C 종료

🛑 서비스 종료 중...
✅ 서비스 종료 완료

🛑 서비스 종료 중...
✅ 서비스 종료 완료
QObject::killTimer: Timers cannot be stopped from another thread
QObject::~QObject: Timers cannot be stopped from another thread
(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ 


