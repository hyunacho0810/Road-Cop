#!/usr/bin/env python3
"""
간단한 파이프라인 벤치마크
PyTorch vs ONNX 성능 비교
"""

import time
import numpy as np
import sys
from pathlib import Path

# 프로젝트 루트 경로 추가 (S13P31A302)
# __file__: /home/roadcop/workspace/S13P31A302/emb/ai/v3/scripts/simple_pipeline_benchmark.py
# script_path.parent = .../scripts
# script_path.parent.parent = .../v3
# script_path.parent.parent.parent = .../ai
# script_path.parent.parent.parent.parent = .../emb
# PROJECT_ROOT = S13P31A302
script_path = Path(__file__).resolve()
PROJECT_ROOT = script_path.parent.parent.parent.parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from emb.ai.v3.pipeline.main_pipeline import RoadCopPipeline


def benchmark_pipeline(config_path: str, num_frames: int = 100):
    """파이프라인 벤치마크"""

    print(f"\n{'='*80}")
    print(f"파이프라인 벤치마크: {config_path}")
    print(f"{'='*80}")

    # 파이프라인 초기화
    print(f"\n[1] 파이프라인 초기화...")
    pipeline = RoadCopPipeline(config_path=config_path)

    # 테스트 프레임 생성
    print(f"\n[2] 테스트 프레임 생성 ({num_frames}장)...")
    test_frames = []
    for _ in range(num_frames):
        frame = np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8)
        test_frames.append(frame)

    # Warmup
    print(f"\n[3] Warmup (10 frames)...")
    for i in range(10):
        _ = pipeline.process_frame(test_frames[i])

    # 벤치마크
    print(f"\n[4] 벤치마크 실행 ({num_frames} frames)...")

    latencies = []
    start_time = time.time()

    for i, frame in enumerate(test_frames):
        frame_start = time.time()
        _ = pipeline.process_frame(frame)
        frame_time = (time.time() - frame_start) * 1000  # ms
        latencies.append(frame_time)

        if (i + 1) % 20 == 0:
            print(f"    Progress: {i+1}/{num_frames}")

    total_time = time.time() - start_time
    fps = num_frames / total_time
    avg_latency = np.mean(latencies)
    median_latency = np.median(latencies)
    p95_latency = np.percentile(latencies, 95)
    p99_latency = np.percentile(latencies, 99)

    # 결과 출력
    print(f"\n{'='*80}")
    print(f"벤치마크 결과")
    print(f"{'='*80}")
    print(f"  총 프레임:       {num_frames}")
    print(f"  총 시간:         {total_time:.2f}s")
    print(f"  파이프라인 FPS:  {fps:.2f}")
    print(f"  평균 레이턴시:   {avg_latency:.2f} ms")
    print(f"  중앙값:          {median_latency:.2f} ms")
    print(f"  P95:             {p95_latency:.2f} ms")
    print(f"  P99:             {p99_latency:.2f} ms")
    print(f"{'='*80}\n")

    return {
        'config': config_path,
        'num_frames': num_frames,
        'total_time': total_time,
        'fps': fps,
        'avg_latency': avg_latency,
        'median_latency': median_latency,
        'p95_latency': p95_latency,
        'p99_latency': p99_latency,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="간단한 파이프라인 벤치마크")
    parser.add_argument(
        '--config',
        type=str,
        default='emb/ai/v3/config/model_config.yaml',
        help='설정 파일 경로'
    )
    parser.add_argument(
        '--frames',
        type=int,
        default=100,
        help='테스트 프레임 수'
    )
    parser.add_argument(
        '--compare',
        action='store_true',
        help='PyTorch vs ONNX 비교'
    )

    args = parser.parse_args()

    if args.compare:
        # PyTorch vs ONNX 비교
        print("\n" + "="*80)
        print("PyTorch vs ONNX 파이프라인 비교")
        print("="*80)

        pt_config = 'emb/ai/v3/config/model_config.yaml'
        onnx_config = 'emb/ai/v3/config/model_config_onnx.yaml'

        print("\n" + "#"*80)
        print("# PyTorch 파이프라인")
        print("#"*80)
        pt_result = benchmark_pipeline(pt_config, args.frames)

        print("\n" + "#"*80)
        print("# ONNX 파이프라인")
        print("#"*80)
        onnx_result = benchmark_pipeline(onnx_config, args.frames)

        # 비교 결과
        speedup = pt_result['avg_latency'] / onnx_result['avg_latency']
        fps_improvement = onnx_result['fps'] / pt_result['fps']

        print("\n" + "="*80)
        print("성능 비교 결과")
        print("="*80)
        print(f"\n{'항목':<25} {'PyTorch':>15} {'ONNX':>15} {'개선':>15}")
        print(f"{'-'*80}")
        print(f"{'파이프라인 FPS':<25} {pt_result['fps']:>15.2f} {onnx_result['fps']:>15.2f} {fps_improvement:>13.2f}x")
        print(f"{'평균 레이턴시 (ms)':<25} {pt_result['avg_latency']:>15.2f} {onnx_result['avg_latency']:>15.2f} {speedup:>13.2f}x")
        print(f"{'중앙값 (ms)':<25} {pt_result['median_latency']:>15.2f} {onnx_result['median_latency']:>15.2f}")
        print(f"{'P95 (ms)':<25} {pt_result['p95_latency']:>15.2f} {onnx_result['p95_latency']:>15.2f}")
        print(f"{'P99 (ms)':<25} {pt_result['p99_latency']:>15.2f} {onnx_result['p99_latency']:>15.2f}")
        print(f"{'-'*80}\n")

    else:
        # 단일 벤치마크
        benchmark_pipeline(args.config, args.frames)
