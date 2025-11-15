(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python emb/ai/v3/scripts/simple_pipeline_benchmark.py --config emb/ai/v3/config/model_config.yaml 
2025-11-15 20:45:05.696921207 [W:onnxruntime:Default, device_discovery.cc:164 DiscoverDevicesForPlatform] GPU device discovery failed: device_discovery.cc:89 ReadFileContents Failed to open file: "/sys/class/drm/card0/device/vendor"

================================================================================
파이프라인 벤치마크: emb/ai/v3/config/model_config.yaml
================================================================================

[1] 파이프라인 초기화...

======================================================================
🚗 Road-Cop Pipeline 초기화
======================================================================

[1/8] YOLO 검출기 초기화...
🚗 차량 검출 YOLO 모델 로드 중 (PyTorch): emb/ai/v3/checkpoints/car_detect/yolov8n.pt
✓ 차량 모델 초기화 완료
  - Vehicle classes (COCO): ['car', 'motorcycle', 'bus', 'truck']
🚶 횡단보도/정지선 검출 YOLO 모델 로드 중 (PyTorch): emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.pt
✓ 횡단보도/정지선 모델 초기화 완료
  - Crosswalk class ID: 4
  - Stopline class ID: 5

✓ YOLO 듀얼 모델 초기화 완료
  - Device: cuda
  - Conf threshold: 0.3

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net Segmentation 검출기 초기화...
🛣️  U-Net Segmentation 모델 로드 중: emb/ai/v3/checkpoints/line_detect/lane_seg_epoch40.pt
✓ U-Net Segmentation 초기화 완료
  - Device: cuda
  - Input size: 640x360
  - Epoch: 40

[4/8] 씬 분류기 초기화...

[5/8] 위반 핸들러 초기화...
🚦 IntersectionHandler 초기화
  - Dwell time: 5.0초
  - Overlap threshold: 0.3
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
✓ EasyOCR 초기화 완료
📁 OutputGenerator 초기화
  - Output dir: outputs/violations

[8/8] 위반 감지 설정:
  - 최소 신뢰도: 0.8
  - 시각화: 활성화

======================================================================
✅ 초기화 완료!
======================================================================

[2] 테스트 프레임 생성 (100장)...

[3] Warmup (10 frames)...

[4] 벤치마크 실행 (100 frames)...
    Progress: 20/100
    Progress: 40/100
    Progress: 60/100
    Progress: 80/100
    Progress: 100/100

================================================================================
벤치마크 결과
================================================================================
  총 프레임:       100
  총 시간:         25.29s
  파이프라인 FPS:  3.95
  평균 레이턴시:   252.90 ms
  중앙값:          252.49 ms
  P95:             262.01 ms
  P99:             263.53 ms
================================================================================

(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ python emb/ai/v3/scripts/simple_pipeline_benchmark.py --config emb/ai/v3/config/model_config_trt.yaml 
2025-11-15 20:58:55.090446558 [W:onnxruntime:Default, device_discovery.cc:164 DiscoverDevicesForPlatform] GPU device discovery failed: device_discovery.cc:89 ReadFileContents Failed to open file: "/sys/class/drm/card0/device/vendor"

================================================================================
파이프라인 벤치마크: emb/ai/v3/config/model_config_trt.yaml
================================================================================

[1] 파이프라인 초기화...

======================================================================
🚗 Road-Cop Pipeline 초기화
======================================================================

[1/8] YOLO 검출기 초기화...
🚗 차량 검출 YOLO 모델 로드 중 (TensorRT): emb/ai/v3/checkpoints/car_detect/yolov8n.engine
✓ 차량 모델 초기화 완료
  - Vehicle classes (COCO): ['car', 'motorcycle', 'bus', 'truck']
🚶 횡단보도/정지선 검출 YOLO 모델 로드 중 (TensorRT): emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.engine
✓ 횡단보도/정지선 모델 초기화 완료
  - Crosswalk class ID: 4
  - Stopline class ID: 5

✓ YOLO 듀얼 모델 초기화 완료
  - Device: cuda
  - Conf threshold: 0.3

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net Segmentation 검출기 초기화...
🛣️  U-Net Segmentation 모델 로드 중: emb/ai/v3/checkpoints/line_detect/lane_seg_epoch40.pt
✓ U-Net Segmentation 초기화 완료
  - Device: cuda
  - Input size: 640x360
  - Epoch: 40

[4/8] 씬 분류기 초기화...

[5/8] 위반 핸들러 초기화...
🚦 IntersectionHandler 초기화
  - Dwell time: 5.0초
  - Overlap threshold: 0.3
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
✓ EasyOCR 초기화 완료
📁 OutputGenerator 초기화
  - Output dir: outputs/violations

[8/8] 위반 감지 설정:
  - 최소 신뢰도: 0.8
  - 시각화: 활성화

======================================================================
✅ 초기화 완료!
======================================================================

[2] 테스트 프레임 생성 (100장)...

[3] Warmup (10 frames)...
Loading emb/ai/v3/checkpoints/car_detect/yolov8n.engine for TensorRT inference...
[11/15/2025-20:59:02] [TRT] [I] Loaded engine size: 9 MiB
[11/15/2025-20:59:02] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/15/2025-20:59:02] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 6 (MiB)
[11/15/2025-20:59:02] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +0, GPU +10, now: CPU 0, GPU 16 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v3/checkpoints/car_detect/yolov8n.engine'
Loading emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.engine for TensorRT inference...
[11/15/2025-20:59:04] [TRT] [I] The logger passed into createInferRuntime differs from one already provided for an existing builder, runtime, or refitter. Uses of the global logger, returned by nvinfer1::getLogger(), will return the existing value.
[11/15/2025-20:59:04] [TRT] [I] Loaded engine size: 8 MiB
[11/15/2025-20:59:04] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
[11/15/2025-20:59:04] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in engine deserialization: CPU +0, GPU +6, now: CPU 0, GPU 22 (MiB)
[11/15/2025-20:59:04] [TRT] [I] [MemUsageChange] TensorRT-managed allocation in IExecutionContext creation: CPU +1, GPU +8, now: CPU 1, GPU 30 (MiB)
WARNING ⚠️ Metadata not found for 'model=emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.engine'

[4] 벤치마크 실행 (100 frames)...
    Progress: 20/100
    Progress: 40/100
    Progress: 60/100
    Progress: 80/100
    Progress: 100/100

================================================================================
벤치마크 결과
================================================================================
  총 프레임:       100
  총 시간:         25.25s
  파이프라인 FPS:  3.96
  평균 레이턴시:   252.47 ms
  중앙값:          248.87 ms
  P95:             281.22 ms
  P99:             297.51 ms
================================================================================

(venv) roadcop@roadcop-desktop:~/workspace/S13P31A302$ 



