
================================================================================
파이프라인 벤치마크: emb/ai/v3/config/model_config_optimized.yaml
================================================================================

[1] 파이프라인 초기화...

======================================================================
🚗 Road-Cop Pipeline 초기화
======================================================================

[1/8] YOLO 검출기 초기화...
🚗 차량 검출 YOLO 모델 로드 중 (PyTorch): emb/ai/v3/checkpoints/car_detect/yolov8n.pt
✓ 차량 모델 초기화 완료
  - Vehicle classes (COCO): [&apos;car&apos;, &apos;motorcycle&apos;, &apos;bus&apos;, &apos;truck&apos;]
🚶 횡단보도/정지선 검출 YOLO 모델 로드 중 (PyTorch): emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.pt
✓ 횡단보도/정지선 모델 초기화 완료
  - Crosswalk class ID: 4
  - Stopline class ID: 5

✓ YOLO 듀얼 모델 초기화 완료
  - Device: cuda
  - Conf threshold: 0.3

[2/8] ByteTrack 추적기 초기화...

[3/8] U-Net Segmentation 검출기 초기화...
🛣️  TensorRT Lane Segmentation 엔진 로드 중: emb/ai/v3/checkpoints/line_detect/lane_seg_epoch40.trt
[11/15/2025-21:48:20] [TRT] [W] Using an engine plan file across different models of devices is not recommended and is likely to affect performance or even cause errors.
  Input shape: (1, 3, 360, 640)
  Input name: input
  Output shape: (1, 5, 360, 640)
  Output name: output
✓ TensorRT Lane Segmentation 초기화 완료
  - Input size: 640x360
  - TensorRT version: 8.6.2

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

[7/8] 프레임 버퍼 &amp; 산출물 생성기 초기화...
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
  총 시간:         16.86s
  파이프라인 FPS:  5.93
  평균 레이턴시:   168.63 ms
  중앙값:          163.52 ms
  P95:             183.54 ms
  P99:             198.83 ms
================================================================================

