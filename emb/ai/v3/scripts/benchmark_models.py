#!/usr/bin/env python3
"""
개별 모델 벤치마크 도구
PyTorch (.pt) vs TensorRT (.trt) 성능 비교
"""

import time
import numpy as np
import cv2
import torch
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import json
from dataclasses import dataclass, asdict
import sys

# 프로젝트 경로 추가
sys.path.append(str(Path(__file__).parent.parent))


@dataclass
class BenchmarkResult:
    """벤치마크 결과 데이터 클래스"""
    model_name: str
    backend: str  # 'pytorch' or 'tensorrt'
    model_path: str

    # 성능 지표
    total_frames: int
    total_time: float  # seconds
    warmup_time: float  # seconds
    avg_latency: float  # ms per frame
    median_latency: float  # ms
    p95_latency: float  # ms
    p99_latency: float  # ms
    fps: float

    # 메모리 사용량
    gpu_memory_mb: Optional[float] = None

    # 추가 정보
    input_shape: Optional[Tuple] = None
    timestamp: str = ""


class ModelBenchmark:
    """모델 벤치마크 실행기"""

    def __init__(self, warmup_iterations: int = 10, test_iterations: int = 100):
        self.warmup_iterations = warmup_iterations
        self.test_iterations = test_iterations
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'

    def create_dummy_input(self, input_shape: Tuple[int, int, int, int]) -> torch.Tensor:
        """더미 입력 생성 (B, C, H, W)"""
        return torch.randn(*input_shape, device=self.device)

    def create_dummy_image(self, height: int = 640, width: int = 640) -> np.ndarray:
        """더미 이미지 생성 (H, W, C)"""
        return np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)

    def benchmark_yolo_pytorch(
        self,
        model_path: str,
        model_name: str,
        input_size: int = 640,
    ) -> BenchmarkResult:
        """YOLO PyTorch 모델 벤치마크"""
        from ultralytics import YOLO

        print(f"\n{'='*80}")
        print(f"🔥 PyTorch YOLO 벤치마크: {model_name}")
        print(f"{'='*80}")
        print(f"Model: {model_path}")
        print(f"Input size: {input_size}x{input_size}")

        # 모델 로드
        print("\n[1] 모델 로드 중...")
        model = YOLO(model_path)
        model.to(self.device)
        print(f"    ✓ 로드 완료 (device: {self.device})")

        # 더미 이미지 생성
        dummy_img = self.create_dummy_image(input_size, input_size)

        # Warmup
        print(f"\n[2] Warmup ({self.warmup_iterations} iterations)...")
        warmup_start = time.time()
        for _ in range(self.warmup_iterations):
            results = model(dummy_img, verbose=False)
        torch.cuda.synchronize() if self.device == 'cuda' else None
        warmup_time = time.time() - warmup_start
        print(f"    ✓ Warmup 완료 ({warmup_time:.2f}s)")

        # Benchmark
        print(f"\n[3] 벤치마크 실행 ({self.test_iterations} iterations)...")
        latencies = []

        for i in range(self.test_iterations):
            start = time.time()
            results = model(dummy_img, verbose=False)
            torch.cuda.synchronize() if self.device == 'cuda' else None
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)

            if (i + 1) % 20 == 0:
                print(f"    Progress: {i+1}/{self.test_iterations}")

        total_time = sum(latencies) / 1000  # seconds

        # GPU 메모리 사용량
        gpu_memory_mb = None
        if self.device == 'cuda':
            gpu_memory_mb = torch.cuda.max_memory_allocated() / (1024 * 1024)

        # 결과 생성
        result = BenchmarkResult(
            model_name=model_name,
            backend='pytorch',
            model_path=model_path,
            total_frames=self.test_iterations,
            total_time=total_time,
            warmup_time=warmup_time,
            avg_latency=np.mean(latencies),
            median_latency=np.median(latencies),
            p95_latency=np.percentile(latencies, 95),
            p99_latency=np.percentile(latencies, 99),
            fps=self.test_iterations / total_time,
            gpu_memory_mb=gpu_memory_mb,
            input_shape=(1, 3, input_size, input_size),
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
        )

        self._print_result(result)
        return result

    def benchmark_yolo_tensorrt(
        self,
        model_path: str,
        model_name: str,
        input_size: int = 640,
    ) -> BenchmarkResult:
        """YOLO TensorRT 모델 벤치마크"""
        from ultralytics import YOLO

        print(f"\n{'='*80}")
        print(f"⚡ TensorRT YOLO 벤치마크: {model_name}")
        print(f"{'='*80}")
        print(f"Model: {model_path}")
        print(f"Input size: {input_size}x{input_size}")

        # TensorRT 엔진 로드
        print("\n[1] TensorRT 엔진 로드 중...")
        model = YOLO(model_path, task='detect')
        print(f"    ✓ 로드 완료")

        # 더미 이미지 생성
        dummy_img = self.create_dummy_image(input_size, input_size)

        # Warmup
        print(f"\n[2] Warmup ({self.warmup_iterations} iterations)...")
        warmup_start = time.time()
        for _ in range(self.warmup_iterations):
            results = model(dummy_img, verbose=False)
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        warmup_time = time.time() - warmup_start
        print(f"    ✓ Warmup 완료 ({warmup_time:.2f}s)")

        # Benchmark
        print(f"\n[3] 벤치마크 실행 ({self.test_iterations} iterations)...")
        latencies = []

        for i in range(self.test_iterations):
            start = time.time()
            results = model(dummy_img, verbose=False)
            torch.cuda.synchronize() if torch.cuda.is_available() else None
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)

            if (i + 1) % 20 == 0:
                print(f"    Progress: {i+1}/{self.test_iterations}")

        total_time = sum(latencies) / 1000  # seconds

        # GPU 메모리 사용량
        gpu_memory_mb = None
        if torch.cuda.is_available():
            gpu_memory_mb = torch.cuda.max_memory_allocated() / (1024 * 1024)

        # 결과 생성
        result = BenchmarkResult(
            model_name=model_name,
            backend='tensorrt',
            model_path=model_path,
            total_frames=self.test_iterations,
            total_time=total_time,
            warmup_time=warmup_time,
            avg_latency=np.mean(latencies),
            median_latency=np.median(latencies),
            p95_latency=np.percentile(latencies, 95),
            p99_latency=np.percentile(latencies, 99),
            fps=self.test_iterations / total_time,
            gpu_memory_mb=gpu_memory_mb,
            input_shape=(1, 3, input_size, input_size),
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
        )

        self._print_result(result)
        return result

    def benchmark_lane_pytorch(
        self,
        model_path: str,
        model_name: str,
        input_height: int = 360,
        input_width: int = 640,
    ) -> BenchmarkResult:
        """Lane Segmentation PyTorch 모델 벤치마크"""
        from models.lane_detector import UNet

        print(f"\n{'='*80}")
        print(f"🔥 PyTorch Lane Segmentation 벤치마크: {model_name}")
        print(f"{'='*80}")
        print(f"Model: {model_path}")
        print(f"Input size: {input_width}x{input_height}")

        # 모델 로드
        print("\n[1] 모델 로드 중...")
        model = UNet(n_channels=3, n_classes=5).to(self.device)
        checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()
        print(f"    ✓ 로드 완료 (device: {self.device})")

        # 더미 입력 생성
        dummy_input = self.create_dummy_input((1, 3, input_height, input_width))

        # Warmup
        print(f"\n[2] Warmup ({self.warmup_iterations} iterations)...")
        warmup_start = time.time()
        with torch.no_grad():
            for _ in range(self.warmup_iterations):
                _ = model(dummy_input)
        torch.cuda.synchronize() if self.device == 'cuda' else None
        warmup_time = time.time() - warmup_start
        print(f"    ✓ Warmup 완료 ({warmup_time:.2f}s)")

        # Benchmark
        print(f"\n[3] 벤치마크 실행 ({self.test_iterations} iterations)...")
        latencies = []

        with torch.no_grad():
            for i in range(self.test_iterations):
                start = time.time()
                _ = model(dummy_input)
                torch.cuda.synchronize() if self.device == 'cuda' else None
                latency = (time.time() - start) * 1000  # ms
                latencies.append(latency)

                if (i + 1) % 20 == 0:
                    print(f"    Progress: {i+1}/{self.test_iterations}")

        total_time = sum(latencies) / 1000  # seconds

        # GPU 메모리 사용량
        gpu_memory_mb = None
        if self.device == 'cuda':
            gpu_memory_mb = torch.cuda.max_memory_allocated() / (1024 * 1024)

        # 결과 생성
        result = BenchmarkResult(
            model_name=model_name,
            backend='pytorch',
            model_path=model_path,
            total_frames=self.test_iterations,
            total_time=total_time,
            warmup_time=warmup_time,
            avg_latency=np.mean(latencies),
            median_latency=np.median(latencies),
            p95_latency=np.percentile(latencies, 95),
            p99_latency=np.percentile(latencies, 99),
            fps=self.test_iterations / total_time,
            gpu_memory_mb=gpu_memory_mb,
            input_shape=(1, 3, input_height, input_width),
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
        )

        self._print_result(result)
        return result

    def benchmark_lane_tensorrt(
        self,
        model_path: str,
        model_name: str,
        input_height: int = 360,
        input_width: int = 640,
    ) -> BenchmarkResult:
        """Lane Segmentation TensorRT 모델 벤치마크"""
        import tensorrt as trt
        import pycuda.driver as cuda
        import pycuda.autoinit

        print(f"\n{'='*80}")
        print(f"⚡ TensorRT Lane Segmentation 벤치마크: {model_name}")
        print(f"{'='*80}")
        print(f"Model: {model_path}")
        print(f"Input size: {input_width}x{input_height}")

        # TensorRT 엔진 로드
        print("\n[1] TensorRT 엔진 로드 중...")
        TRT_LOGGER = trt.Logger(trt.Logger.WARNING)

        with open(model_path, 'rb') as f:
            engine_data = f.read()

        runtime = trt.Runtime(TRT_LOGGER)
        engine = runtime.deserialize_cuda_engine(engine_data)
        context = engine.create_execution_context()
        print(f"    ✓ 로드 완료")

        # 입력/출력 바인딩 설정
        input_shape = (1, 3, input_height, input_width)
        output_shape = (1, 5, input_height, input_width)

        # GPU 메모리 할당
        d_input = cuda.mem_alloc(np.prod(input_shape) * np.float32().itemsize)
        d_output = cuda.mem_alloc(np.prod(output_shape) * np.float32().itemsize)
        bindings = [int(d_input), int(d_output)]
        stream = cuda.Stream()

        # 더미 입력 생성
        h_input = np.random.randn(*input_shape).astype(np.float32)
        h_output = np.empty(output_shape, dtype=np.float32)

        # Warmup
        print(f"\n[2] Warmup ({self.warmup_iterations} iterations)...")
        warmup_start = time.time()
        for _ in range(self.warmup_iterations):
            cuda.memcpy_htod_async(d_input, h_input, stream)
            context.execute_async_v2(bindings=bindings, stream_handle=stream.handle)
            cuda.memcpy_dtoh_async(h_output, d_output, stream)
            stream.synchronize()
        warmup_time = time.time() - warmup_start
        print(f"    ✓ Warmup 완료 ({warmup_time:.2f}s)")

        # Benchmark
        print(f"\n[3] 벤치마크 실행 ({self.test_iterations} iterations)...")
        latencies = []

        for i in range(self.test_iterations):
            start = time.time()
            cuda.memcpy_htod_async(d_input, h_input, stream)
            context.execute_async_v2(bindings=bindings, stream_handle=stream.handle)
            cuda.memcpy_dtoh_async(h_output, d_output, stream)
            stream.synchronize()
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)

            if (i + 1) % 20 == 0:
                print(f"    Progress: {i+1}/{self.test_iterations}")

        total_time = sum(latencies) / 1000  # seconds

        # 정리
        d_input.free()
        d_output.free()

        # 결과 생성
        result = BenchmarkResult(
            model_name=model_name,
            backend='tensorrt',
            model_path=model_path,
            total_frames=self.test_iterations,
            total_time=total_time,
            warmup_time=warmup_time,
            avg_latency=np.mean(latencies),
            median_latency=np.median(latencies),
            p95_latency=np.percentile(latencies, 95),
            p99_latency=np.percentile(latencies, 99),
            fps=self.test_iterations / total_time,
            input_shape=input_shape,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
        )

        self._print_result(result)
        return result

    def _print_result(self, result: BenchmarkResult):
        """벤치마크 결과 출력"""
        print(f"\n{'='*80}")
        print(f"📊 벤치마크 결과: {result.model_name} ({result.backend.upper()})")
        print(f"{'='*80}")
        print(f"  총 프레임:      {result.total_frames}")
        print(f"  총 시간:        {result.total_time:.2f}s")
        print(f"  Warmup 시간:    {result.warmup_time:.2f}s")
        print(f"  평균 레이턴시:  {result.avg_latency:.2f} ms")
        print(f"  중앙값:         {result.median_latency:.2f} ms")
        print(f"  P95:            {result.p95_latency:.2f} ms")
        print(f"  P99:            {result.p99_latency:.2f} ms")
        print(f"  FPS:            {result.fps:.2f}")
        if result.gpu_memory_mb:
            print(f"  GPU 메모리:     {result.gpu_memory_mb:.2f} MB")
        print(f"{'='*80}\n")


def compare_backends(
    model_name: str,
    pt_path: Optional[str],
    trt_path: Optional[str],
    model_type: str,  # 'yolo' or 'lane'
    input_size: Optional[Tuple[int, int]] = None,
) -> Dict:
    """PyTorch vs TensorRT 백엔드 비교"""

    benchmark = ModelBenchmark(warmup_iterations=10, test_iterations=100)
    results = []

    # PyTorch 벤치마크
    if pt_path and Path(pt_path).exists():
        try:
            if model_type == 'yolo':
                size = input_size[0] if input_size else 640
                pt_result = benchmark.benchmark_yolo_pytorch(pt_path, model_name, size)
            elif model_type == 'lane':
                h, w = input_size if input_size else (360, 640)
                pt_result = benchmark.benchmark_lane_pytorch(pt_path, model_name, h, w)
            results.append(pt_result)
        except Exception as e:
            print(f"❌ PyTorch 벤치마크 실패: {e}")

    # TensorRT 벤치마크
    if trt_path and Path(trt_path).exists():
        try:
            if model_type == 'yolo':
                size = input_size[0] if input_size else 640
                trt_result = benchmark.benchmark_yolo_tensorrt(trt_path, model_name, size)
            elif model_type == 'lane':
                h, w = input_size if input_size else (360, 640)
                trt_result = benchmark.benchmark_lane_tensorrt(trt_path, model_name, h, w)
            results.append(trt_result)
        except Exception as e:
            print(f"❌ TensorRT 벤치마크 실패: {e}")

    # 비교 결과 출력
    if len(results) == 2:
        print_comparison(results[0], results[1])

    return {'model_name': model_name, 'results': [asdict(r) for r in results]}


def print_comparison(pt_result: BenchmarkResult, trt_result: BenchmarkResult):
    """PyTorch vs TensorRT 비교 결과 출력"""

    speedup = pt_result.avg_latency / trt_result.avg_latency
    fps_improvement = trt_result.fps / pt_result.fps

    print(f"\n{'='*80}")
    print(f"⚡ 성능 비교: {pt_result.model_name}")
    print(f"{'='*80}")
    print(f"{'항목':<20} {'PyTorch':>15} {'TensorRT':>15} {'개선':>15}")
    print(f"{'-'*80}")
    print(f"{'평균 레이턴시':<20} {pt_result.avg_latency:>13.2f}ms {trt_result.avg_latency:>13.2f}ms {speedup:>13.2f}x")
    print(f"{'FPS':<20} {pt_result.fps:>15.2f} {trt_result.fps:>15.2f} {fps_improvement:>13.2f}x")
    print(f"{'P95 레이턴시':<20} {pt_result.p95_latency:>13.2f}ms {trt_result.p95_latency:>13.2f}ms")
    print(f"{'P99 레이턴시':<20} {pt_result.p99_latency:>13.2f}ms {trt_result.p99_latency:>13.2f}ms")
    print(f"{'='*80}\n")


def benchmark_all_models():
    """모든 모델 벤치마크 실행"""

    BASE_DIR = Path(__file__).parent.parent

    models = [
        {
            'name': 'YOLO Vehicle Detection',
            'type': 'yolo',
            'pt_path': BASE_DIR / "checkpoints/car_detect/yolov8n.pt",
            'trt_path': BASE_DIR / "checkpoints/car_detect/yolov8n.trt",
            'input_size': (640, 640),
        },
        {
            'name': 'YOLO Crosswalk Detection',
            'type': 'yolo',
            'pt_path': BASE_DIR / "checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.pt",
            'trt_path': BASE_DIR / "checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.trt",
            'input_size': (640, 640),
        },
        {
            'name': 'Lane Segmentation',
            'type': 'lane',
            'pt_path': BASE_DIR / "checkpoints/line_detect/lane_seg_epoch40.pt",
            'trt_path': BASE_DIR / "checkpoints/line_detect/lane_seg_epoch40.trt",
            'input_size': (360, 640),
        },
    ]

    all_results = []

    for model_info in models:
        print(f"\n\n{'#'*80}")
        print(f"# {model_info['name']}")
        print(f"{'#'*80}\n")

        result = compare_backends(
            model_name=model_info['name'],
            pt_path=str(model_info['pt_path']),
            trt_path=str(model_info['trt_path']),
            model_type=model_info['type'],
            input_size=model_info['input_size'],
        )
        all_results.append(result)

    # 전체 결과 저장
    output_file = Path(__file__).parent / "benchmark_results.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)

    print(f"\n{'='*80}")
    print(f"✅ 전체 벤치마크 완료!")
    print(f"{'='*80}")
    print(f"결과 저장: {output_file}")
    print()

    return all_results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="모델 벤치마크 도구")
    parser.add_argument('--all', action='store_true', help='모든 모델 벤치마크')
    parser.add_argument('--model', type=str, help='특정 모델 이름')
    parser.add_argument('--warmup', type=int, default=10, help='Warmup iterations')
    parser.add_argument('--iterations', type=int, default=100, help='Test iterations')

    args = parser.parse_args()

    if args.all:
        benchmark_all_models()
    else:
        print("사용법: python benchmark_models.py --all")
        print("       또는 코드를 수정하여 특정 모델 벤치마크")
