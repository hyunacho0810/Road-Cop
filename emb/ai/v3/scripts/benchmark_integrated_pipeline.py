#!/usr/bin/env python3
"""
통합 파이프라인 벤치마크 도구
전체 파이프라인의 단계별 성능 측정 및 PyTorch vs TensorRT 비교
"""

import time
import numpy as np
import cv2
import yaml
from pathlib import Path
from typing import Dict, List, Optional
import json
from dataclasses import dataclass, asdict
from contextlib import contextmanager
import sys

# 프로젝트 경로 추가
sys.path.append(str(Path(__file__).parent.parent))


@dataclass
class StageProfile:
    """파이프라인 단계별 프로파일링 결과"""
    stage_name: str
    total_time: float  # seconds
    avg_time: float  # ms per frame
    median_time: float  # ms
    p95_time: float  # ms
    p99_time: float  # ms
    call_count: int
    percentage: float = 0.0  # 전체 시간 대비 비율


@dataclass
class PipelineBenchmarkResult:
    """파이프라인 전체 벤치마크 결과"""
    backend: str  # 'pytorch' or 'tensorrt'
    total_frames: int
    total_time: float  # seconds
    pipeline_fps: float

    # 단계별 프로파일
    stages: Dict[str, StageProfile]

    # 추가 정보
    timestamp: str = ""
    config_path: str = ""


class PerformanceProfiler:
    """성능 프로파일링 도구"""

    def __init__(self):
        self.timings = {}  # stage_name -> list of durations (ms)

    @contextmanager
    def profile(self, stage_name: str):
        """프로파일링 컨텍스트 매니저"""
        start = time.time()
        try:
            yield
        finally:
            duration = (time.time() - start) * 1000  # ms
            if stage_name not in self.timings:
                self.timings[stage_name] = []
            self.timings[stage_name].append(duration)

    def get_stage_profile(self, stage_name: str, total_time: float) -> Optional[StageProfile]:
        """단계별 프로파일 통계 계산"""
        if stage_name not in self.timings or not self.timings[stage_name]:
            return None

        durations = self.timings[stage_name]
        stage_total = sum(durations) / 1000  # seconds

        return StageProfile(
            stage_name=stage_name,
            total_time=stage_total,
            avg_time=np.mean(durations),
            median_time=np.median(durations),
            p95_time=np.percentile(durations, 95),
            p99_time=np.percentile(durations, 99),
            call_count=len(durations),
            percentage=(stage_total / total_time * 100) if total_time > 0 else 0.0
        )

    def get_all_profiles(self, total_time: float) -> Dict[str, StageProfile]:
        """모든 단계의 프로파일 반환"""
        profiles = {}
        for stage_name in self.timings:
            profile = self.get_stage_profile(stage_name, total_time)
            if profile:
                profiles[stage_name] = profile
        return profiles

    def reset(self):
        """프로파일링 데이터 초기화"""
        self.timings = {}


class PipelineBenchmark:
    """파이프라인 벤치마크 실행기"""

    def __init__(self, config_path: str, warmup_frames: int = 10, test_frames: int = 100):
        self.config_path = config_path
        self.warmup_frames = warmup_frames
        self.test_frames = test_frames
        self.profiler = PerformanceProfiler()

    def create_test_video(self, width: int = 1920, height: int = 1080, num_frames: int = 110) -> List[np.ndarray]:
        """테스트용 더미 비디오 프레임 생성"""
        print(f"\n[준비] 테스트 프레임 생성 ({num_frames}장, {width}x{height})...")
        frames = []
        for _ in range(num_frames):
            frame = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)
            frames.append(frame)
        print(f"    ✓ 프레임 생성 완료")
        return frames

    def benchmark_pytorch_pipeline(self) -> PipelineBenchmarkResult:
        """PyTorch 파이프라인 벤치마크"""
        from emb.ai.v3.pipeline.main_pipeline import RoadCopPipeline

        print(f"\n{'='*80}")
        print(f"🔥 PyTorch 파이프라인 벤치마크")
        print(f"{'='*80}")

        # 파이프라인 초기화
        print(f"\n[1] 파이프라인 초기화...")
        pipeline = RoadCopPipeline(config_path=self.config_path)

        # 테스트 프레임 생성
        frames = self.create_test_video(num_frames=self.warmup_frames + self.test_frames)

        # Warmup
        print(f"\n[2] Warmup ({self.warmup_frames} frames)...")
        for i in range(self.warmup_frames):
            _ = pipeline.process_frame(frames[i])
        print(f"    ✓ Warmup 완료")

        # 벤치마크
        print(f"\n[3] 벤치마크 실행 ({self.test_frames} frames)...")
        self.profiler.reset()

        pipeline_start = time.time()

        for i in range(self.warmup_frames, self.warmup_frames + self.test_frames):
            frame = frames[i]

            # 각 단계별 프로파일링
            with self.profiler.profile("1_vehicle_detection"):
                vehicles, crosswalks, stoplines = pipeline.yolo.detect(frame)

            with self.profiler.profile("2_tracking"):
                tracks = pipeline.tracker.update(vehicles)

            with self.profiler.profile("3_scene_classification"):
                scene_type = pipeline.scene_classifier.classify(crosswalks, frame.shape)

            # 일반 도로인 경우 차선 검출
            if scene_type == 'normal_road':
                with self.profiler.profile("4_lane_detection"):
                    lanes = pipeline.lane_detector.detect(frame)

                with self.profiler.profile("5_violation_detection"):
                    _ = pipeline.normal_road_handler.check_violations(
                        tracks=tracks,
                        lanes=lanes,
                        stoplines=stoplines,
                        frame_idx=i
                    )
            else:
                with self.profiler.profile("4_intersection_violation"):
                    _ = pipeline.intersection_handler.check_tailgating(
                        tracks=tracks,
                        crosswalks=crosswalks,
                        frame_idx=i
                    )

            # 진행 상황 출력
            if (i - self.warmup_frames + 1) % 20 == 0:
                print(f"    Progress: {i - self.warmup_frames + 1}/{self.test_frames}")

        pipeline_end = time.time()
        total_time = pipeline_end - pipeline_start

        # 결과 생성
        stages = self.profiler.get_all_profiles(total_time)

        result = PipelineBenchmarkResult(
            backend='pytorch',
            total_frames=self.test_frames,
            total_time=total_time,
            pipeline_fps=self.test_frames / total_time,
            stages={k: asdict(v) for k, v in stages.items()},
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            config_path=self.config_path,
        )

        self._print_result(result)
        return result

    def benchmark_tensorrt_pipeline(self, trt_config_path: str) -> PipelineBenchmarkResult:
        """TensorRT 파이프라인 벤치마크"""
        from emb.ai.v3.pipeline.main_pipeline import RoadCopPipeline

        print(f"\n{'='*80}")
        print(f"⚡ TensorRT 파이프라인 벤치마크")
        print(f"{'='*80}")

        # 파이프라인 초기화 (TensorRT 모델 사용)
        print(f"\n[1] 파이프라인 초기화 (TensorRT 모델)...")
        pipeline = RoadCopPipeline(config_path=trt_config_path)

        # 테스트 프레임 생성
        frames = self.create_test_video(num_frames=self.warmup_frames + self.test_frames)

        # Warmup
        print(f"\n[2] Warmup ({self.warmup_frames} frames)...")
        for i in range(self.warmup_frames):
            _ = pipeline.process_frame(frames[i])
        print(f"    ✓ Warmup 완료")

        # 벤치마크
        print(f"\n[3] 벤치마크 실행 ({self.test_frames} frames)...")
        self.profiler.reset()

        pipeline_start = time.time()

        for i in range(self.warmup_frames, self.warmup_frames + self.test_frames):
            frame = frames[i]

            # 각 단계별 프로파일링
            with self.profiler.profile("1_vehicle_detection"):
                vehicles, crosswalks, stoplines = pipeline.yolo.detect(frame)

            with self.profiler.profile("2_tracking"):
                tracks = pipeline.tracker.update(vehicles)

            with self.profiler.profile("3_scene_classification"):
                scene_type = pipeline.scene_classifier.classify(crosswalks, frame.shape)

            # 일반 도로인 경우 차선 검출
            if scene_type == 'normal_road':
                with self.profiler.profile("4_lane_detection"):
                    lanes = pipeline.lane_detector.detect(frame)

                with self.profiler.profile("5_violation_detection"):
                    _ = pipeline.normal_road_handler.check_violations(
                        tracks=tracks,
                        lanes=lanes,
                        stoplines=stoplines,
                        frame_idx=i
                    )
            else:
                with self.profiler.profile("4_intersection_violation"):
                    _ = pipeline.intersection_handler.check_tailgating(
                        tracks=tracks,
                        crosswalks=crosswalks,
                        frame_idx=i
                    )

            # 진행 상황 출력
            if (i - self.warmup_frames + 1) % 20 == 0:
                print(f"    Progress: {i - self.warmup_frames + 1}/{self.test_frames}")

        pipeline_end = time.time()
        total_time = pipeline_end - pipeline_start

        # 결과 생성
        stages = self.profiler.get_all_profiles(total_time)

        result = PipelineBenchmarkResult(
            backend='tensorrt',
            total_frames=self.test_frames,
            total_time=total_time,
            pipeline_fps=self.test_frames / total_time,
            stages={k: asdict(v) for k, v in stages.items()},
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            config_path=trt_config_path,
        )

        self._print_result(result)
        return result

    def _print_result(self, result: PipelineBenchmarkResult):
        """벤치마크 결과 출력"""
        print(f"\n{'='*80}")
        print(f"📊 파이프라인 벤치마크 결과 ({result.backend.upper()})")
        print(f"{'='*80}")
        print(f"  총 프레임:       {result.total_frames}")
        print(f"  총 시간:         {result.total_time:.2f}s")
        print(f"  파이프라인 FPS:  {result.pipeline_fps:.2f}")
        print(f"  프레임당 시간:   {(result.total_time / result.total_frames * 1000):.2f}ms")

        print(f"\n{'단계별 성능:'}")
        print(f"  {'-'*76}")
        print(f"  {'단계':<30} {'평균 (ms)':>12} {'P95 (ms)':>12} {'비율 (%)':>12}")
        print(f"  {'-'*76}")

        # 단계별 정렬 (이름순)
        sorted_stages = sorted(result.stages.items(), key=lambda x: x[0])

        for stage_name, stage_dict in sorted_stages:
            stage = StageProfile(**stage_dict)
            print(f"  {stage.stage_name:<30} {stage.avg_time:>12.2f} {stage.p95_time:>12.2f} {stage.percentage:>12.1f}")

        print(f"  {'-'*76}")
        print(f"{'='*80}\n")


def compare_pipelines(pt_result: PipelineBenchmarkResult, trt_result: PipelineBenchmarkResult):
    """PyTorch vs TensorRT 파이프라인 비교"""

    speedup = pt_result.total_time / trt_result.total_time
    fps_improvement = trt_result.pipeline_fps / pt_result.pipeline_fps

    print(f"\n{'='*80}")
    print(f"⚡ 파이프라인 성능 비교: PyTorch vs TensorRT")
    print(f"{'='*80}")
    print(f"\n전체 성능:")
    print(f"  {'항목':<25} {'PyTorch':>15} {'TensorRT':>15} {'개선':>15}")
    print(f"  {'-'*76}")
    print(f"  {'파이프라인 FPS':<25} {pt_result.pipeline_fps:>15.2f} {trt_result.pipeline_fps:>15.2f} {fps_improvement:>13.2f}x")
    print(f"  {'프레임당 시간 (ms)':<25} {(pt_result.total_time/pt_result.total_frames*1000):>15.2f} {(trt_result.total_time/trt_result.total_frames*1000):>15.2f} {speedup:>13.2f}x")

    print(f"\n단계별 성능 비교:")
    print(f"  {'-'*76}")
    print(f"  {'단계':<30} {'PyTorch (ms)':>15} {'TensorRT (ms)':>15} {'개선':>10}")
    print(f"  {'-'*76}")

    # 공통 단계만 비교
    common_stages = set(pt_result.stages.keys()) & set(trt_result.stages.keys())

    for stage_name in sorted(common_stages):
        pt_stage = StageProfile(**pt_result.stages[stage_name])
        trt_stage = StageProfile(**trt_result.stages[stage_name])

        stage_speedup = pt_stage.avg_time / trt_stage.avg_time if trt_stage.avg_time > 0 else 0

        print(f"  {stage_name:<30} {pt_stage.avg_time:>15.2f} {trt_stage.avg_time:>15.2f} {stage_speedup:>8.2f}x")

    print(f"  {'-'*76}")
    print(f"{'='*80}\n")

    # 병목 구간 분석
    print(f"🔍 병목 구간 분석:")
    print(f"  PyTorch 주요 병목:")
    pt_sorted = sorted(pt_result.stages.items(), key=lambda x: x[1]['percentage'], reverse=True)[:3]
    for i, (stage_name, stage_dict) in enumerate(pt_sorted, 1):
        stage = StageProfile(**stage_dict)
        print(f"    {i}. {stage.stage_name}: {stage.percentage:.1f}% ({stage.avg_time:.2f}ms)")

    print(f"\n  TensorRT 주요 병목:")
    trt_sorted = sorted(trt_result.stages.items(), key=lambda x: x[1]['percentage'], reverse=True)[:3]
    for i, (stage_name, stage_dict) in enumerate(trt_sorted, 1):
        stage = StageProfile(**stage_dict)
        print(f"    {i}. {stage.stage_name}: {stage.percentage:.1f}% ({stage.avg_time:.2f}ms)")

    print()


def create_tensorrt_config(pt_config_path: str, output_path: str):
    """PyTorch 설정을 기반으로 TensorRT 설정 파일 생성"""

    with open(pt_config_path) as f:
        config = yaml.safe_load(f)

    # 모델 경로를 TensorRT로 변경
    base_dir = Path(pt_config_path).parent.parent

    # YOLO 모델
    if 'yolo' in config:
        if 'vehicle_model_path' in config['yolo']:
            pt_path = Path(config['yolo']['vehicle_model_path'])
            trt_path = pt_path.with_suffix('.trt')
            config['yolo']['vehicle_model_path'] = str(trt_path)

        if 'crosswalk_model_path' in config['yolo']:
            pt_path = Path(config['yolo']['crosswalk_model_path'])
            # 특별 처리: _640.onnx -> .trt
            trt_path = pt_path.parent / pt_path.stem.replace('_640', '') / '.trt'
            if not trt_path.exists():
                trt_path = pt_path.parent / (pt_path.stem.replace('_640', '') + '.trt')
            config['yolo']['crosswalk_model_path'] = str(trt_path)

    # Lane 모델
    if 'lane' in config:
        if 'model_path' in config['lane']:
            pt_path = Path(config['lane']['model_path'])
            trt_path = pt_path.with_suffix('.trt')
            config['lane']['model_path'] = str(trt_path)

    # 저장
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

    print(f"✓ TensorRT 설정 파일 생성: {output_path}")
    return str(output_path)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="통합 파이프라인 벤치마크")
    parser.add_argument(
        '--config',
        type=str,
        default='emb/ai/v3/config/model_config.yaml',
        help='PyTorch 설정 파일 경로'
    )
    parser.add_argument(
        '--trt-config',
        type=str,
        help='TensorRT 설정 파일 경로 (자동 생성 가능)'
    )
    parser.add_argument(
        '--warmup',
        type=int,
        default=10,
        help='Warmup 프레임 수'
    )
    parser.add_argument(
        '--frames',
        type=int,
        default=100,
        help='테스트 프레임 수'
    )
    parser.add_argument(
        '--pytorch-only',
        action='store_true',
        help='PyTorch만 벤치마크'
    )
    parser.add_argument(
        '--tensorrt-only',
        action='store_true',
        help='TensorRT만 벤치마크'
    )

    args = parser.parse_args()

    # TensorRT 설정 파일 생성 (없으면)
    if not args.trt_config:
        args.trt_config = str(Path(args.config).parent / 'model_config_trt.yaml')
        if not Path(args.trt_config).exists():
            print(f"\n📝 TensorRT 설정 파일을 자동 생성합니다...")
            create_tensorrt_config(args.config, args.trt_config)

    benchmark = PipelineBenchmark(
        config_path=args.config,
        warmup_frames=args.warmup,
        test_frames=args.frames
    )

    results = []

    # PyTorch 벤치마크
    if not args.tensorrt_only:
        try:
            pt_result = benchmark.benchmark_pytorch_pipeline()
            results.append(('pytorch', asdict(pt_result)))
        except Exception as e:
            print(f"\n❌ PyTorch 벤치마크 실패: {e}")
            import traceback
            traceback.print_exc()

    # TensorRT 벤치마크
    if not args.pytorch_only:
        try:
            trt_result = benchmark.benchmark_tensorrt_pipeline(args.trt_config)
            results.append(('tensorrt', asdict(trt_result)))
        except Exception as e:
            print(f"\n❌ TensorRT 벤치마크 실패: {e}")
            import traceback
            traceback.print_exc()

    # 비교 결과
    if len(results) == 2:
        pt_data = next(r[1] for r in results if r[0] == 'pytorch')
        trt_data = next(r[1] for r in results if r[0] == 'tensorrt')
        compare_pipelines(
            PipelineBenchmarkResult(**pt_data),
            PipelineBenchmarkResult(**trt_data)
        )

    # 결과 저장
    output_file = Path(__file__).parent / "pipeline_benchmark_results.json"
    with open(output_file, 'w') as f:
        json.dump(dict(results), f, indent=2)

    print(f"{'='*80}")
    print(f"✅ 벤치마크 완료!")
    print(f"{'='*80}")
    print(f"결과 저장: {output_file}\n")
