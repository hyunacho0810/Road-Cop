#!/usr/bin/env python3
"""
파이프라인 컴포넌트별 성능 프로파일링
각 모델의 추론 시간을 개별적으로 측정
"""

import time
import numpy as np
import sys
from pathlib import Path

# 프로젝트 루트 경로 추가
script_path = Path(__file__).resolve()
PROJECT_ROOT = script_path.parent.parent.parent.parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from emb.ai.v3.models.yolo_detector import YOLODetector
from emb.ai.v3.models.lane_detector import LaneDetector
from emb.ai.v3.models.lane_detector_trt import LaneDetectorTRT


def benchmark_model(model, detect_func, test_frames, num_warmup=10, num_test=100, model_name="Model"):
    """단일 모델 벤치마크"""

    print(f"\n{'='*80}")
    print(f"{model_name} 벤치마크")
    print(f"{'='*80}")

    # Warmup
    print(f"Warmup ({num_warmup} frames)...")
    for i in range(num_warmup):
        _ = detect_func(test_frames[i])

    # Benchmark
    print(f"벤치마크 실행 ({num_test} frames)...")
    latencies = []
    start_time = time.time()

    for i, frame in enumerate(test_frames[:num_test]):
        frame_start = time.time()
        _ = detect_func(frame)
        frame_time = (time.time() - frame_start) * 1000  # ms
        latencies.append(frame_time)

        if (i + 1) % 20 == 0:
            print(f"  Progress: {i+1}/{num_test}")

    total_time = time.time() - start_time
    fps = num_test / total_time
    avg_latency = np.mean(latencies)
    median_latency = np.median(latencies)
    p95_latency = np.percentile(latencies, 95)
    p99_latency = np.percentile(latencies, 99)

    print(f"\n결과:")
    print(f"  FPS:           {fps:.2f}")
    print(f"  평균 레이턴시: {avg_latency:.2f} ms")
    print(f"  중앙값:        {median_latency:.2f} ms")
    print(f"  P95:           {p95_latency:.2f} ms")
    print(f"  P99:           {p99_latency:.2f} ms")
    print(f"{'='*80}")

    return {
        'model': model_name,
        'fps': fps,
        'avg_latency': avg_latency,
        'median_latency': median_latency,
        'p95_latency': p95_latency,
        'p99_latency': p99_latency,
    }


def profile_yolo_pytorch():
    """YOLO PyTorch 벤치마크"""
    print("\n" + "#"*80)
    print("# YOLO Detection (PyTorch)")
    print("#"*80)

    yolo = YOLODetector(
        vehicle_model_path="emb/ai/v3/checkpoints/car_detect/yolov8n.pt",
        crosswalk_model_path="emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.pt",
        device='cuda',
        conf_threshold=0.3
    )

    test_frames = [np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8) for _ in range(110)]

    return benchmark_model(
        model=yolo,
        detect_func=yolo.detect,
        test_frames=test_frames,
        model_name="YOLO Detection (PyTorch)"
    )


def profile_yolo_tensorrt():
    """YOLO TensorRT 벤치마크"""
    print("\n" + "#"*80)
    print("# YOLO Detection (TensorRT)")
    print("#"*80)

    yolo = YOLODetector(
        vehicle_model_path="emb/ai/v3/checkpoints/car_detect/yolov8n.engine",
        crosswalk_model_path="emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.engine",
        device='cuda',
        conf_threshold=0.3
    )

    test_frames = [np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8) for _ in range(110)]

    return benchmark_model(
        model=yolo,
        detect_func=yolo.detect,
        test_frames=test_frames,
        model_name="YOLO Detection (TensorRT)"
    )


def profile_lane_detector():
    """Lane Segmentation 벤치마크"""
    print("\n" + "#"*80)
    print("# Lane Segmentation (U-Net PyTorch)")
    print("#"*80)

    lane = LaneDetector(
        model_path="emb/ai/v3/checkpoints/line_detect/lane_seg_epoch40.pt",
        device='cuda'
    )

    test_frames = [np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8) for _ in range(110)]

    return benchmark_model(
        model=lane,
        detect_func=lane.detect,
        test_frames=test_frames,
        model_name="Lane Segmentation (U-Net PyTorch)"
    )


def profile_lane_detector_trt():
    """Lane Segmentation TensorRT 벤치마크"""
    print("\n" + "#"*80)
    print("# Lane Segmentation (U-Net TensorRT)")
    print("#"*80)

    lane = LaneDetectorTRT(
        engine_path="emb/ai/v3/checkpoints/line_detect/lane_seg_epoch40.trt"
    )

    test_frames = [np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8) for _ in range(110)]

    return benchmark_model(
        model=lane,
        detect_func=lane.detect,
        test_frames=test_frames,
        model_name="Lane Segmentation (U-Net TensorRT)"
    )


if __name__ == "__main__":
    print("\n" + "="*80)
    print("파이프라인 컴포넌트 프로파일링")
    print("="*80)
    print("\n각 모델을 개별적으로 벤치마크하여 병목 지점을 파악합니다.")

    results = []

    # 1. YOLO PyTorch
    try:
        result = profile_yolo_pytorch()
        results.append(result)
    except Exception as e:
        print(f"❌ YOLO PyTorch 벤치마크 실패: {e}")

    # 2. YOLO TensorRT
    try:
        result = profile_yolo_tensorrt()
        results.append(result)
    except Exception as e:
        print(f"❌ YOLO TensorRT 벤치마크 실패: {e}")

    # 3. Lane Segmentation (PyTorch)
    try:
        result = profile_lane_detector()
        results.append(result)
    except Exception as e:
        print(f"❌ Lane Segmentation PyTorch 벤치마크 실패: {e}")

    # 4. Lane Segmentation (TensorRT)
    try:
        result = profile_lane_detector_trt()
        results.append(result)
    except Exception as e:
        print(f"❌ Lane Segmentation TensorRT 벤치마크 실패: {e}")

    # 최종 요약
    print("\n\n" + "="*80)
    print("프로파일링 요약")
    print("="*80)

    print(f"\n{'모델':<40} {'FPS':>10} {'평균 레이턴시 (ms)':>20}")
    print("-"*80)
    for r in results:
        print(f"{r['model']:<40} {r['fps']:>10.2f} {r['avg_latency']:>20.2f}")
    print("-"*80)

    # 병목 분석
    if len(results) >= 3:
        yolo_pt = results[0]['avg_latency']
        yolo_trt = results[1]['avg_latency']
        lane = results[2]['avg_latency']

        print(f"\n병목 분석:")
        print(f"  YOLO 레이턴시 (PyTorch):  {yolo_pt:.2f} ms")
        print(f"  YOLO 레이턴시 (TensorRT): {yolo_trt:.2f} ms")
        print(f"  Lane 레이턴시:            {lane:.2f} ms")

        speedup = yolo_pt / yolo_trt if yolo_trt > 0 else 1.0
        print(f"\n  YOLO TensorRT 속도 향상: {speedup:.2f}x")

        total_pt = yolo_pt + lane
        total_trt = yolo_trt + lane

        print(f"\n  예상 전체 파이프라인 레이턴시:")
        print(f"    PyTorch:  {total_pt:.2f} ms ({1000/total_pt:.2f} FPS)")
        print(f"    TensorRT: {total_trt:.2f} ms ({1000/total_trt:.2f} FPS)")

        if lane > yolo_pt:
            print(f"\n  ⚠️  Lane Segmentation이 병목입니다!")
            print(f"     Lane 레이턴시가 YOLO보다 {lane/yolo_pt:.2f}x 더 큽니다.")
        else:
            print(f"\n  ✓ YOLO Detection이 주요 연산입니다.")

    print("\n")
