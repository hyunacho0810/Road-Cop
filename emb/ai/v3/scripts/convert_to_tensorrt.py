#!/usr/bin/env python3
"""
ONNX 모델을 TensorRT 엔진으로 변환하는 스크립트
Jetson Orin Nano에서 실행해야 함 (GPU 종속적)
"""

from pathlib import Path
import sys
import subprocess
import json
from typing import Optional, List
import time


def check_tensorrt_available():
    """TensorRT 설치 여부 확인"""
    try:
        import tensorrt as trt
        print(f"✓ TensorRT version: {trt.__version__}")
        return True
    except ImportError:
        print("❌ TensorRT Python bindings not found")
        return False


def check_trtexec_available():
    """trtexec 명령어 사용 가능 여부 확인"""
    # 일반적인 trtexec 위치들
    trtexec_paths = [
        'trtexec',  # PATH에 있는 경우
        '/usr/src/tensorrt/bin/trtexec',  # Jetson 기본 위치
        '/usr/local/bin/trtexec',
    ]

    for trtexec_path in trtexec_paths:
        try:
            result = subprocess.run(
                [trtexec_path, '--help'],
                capture_output=True,
                text=True,
                check=False,
                timeout=5
            )
            if result.returncode == 0 or 'TensorRT' in result.stdout:
                print(f"✓ trtexec found: {trtexec_path}")
                return trtexec_path
        except (subprocess.TimeoutExpired, FileNotFoundError):
            continue
        except Exception as e:
            continue

    print("❌ trtexec not found")
    return None


def convert_onnx_to_trt_cli(
    onnx_model_path: str,
    trt_output_path: str,
    fp16: bool = True,
    int8: bool = False,
    workspace: int = 4096,
    verbose: bool = False,
    min_batch: int = 1,
    opt_batch: int = 1,
    max_batch: int = 1,
    additional_args: Optional[List[str]] = None,
    trtexec_path: str = 'trtexec',
):
    """
    trtexec CLI를 사용하여 ONNX → TensorRT 변환

    Args:
        onnx_model_path: ONNX 모델 경로
        trt_output_path: TensorRT 엔진 출력 경로
        fp16: FP16 precision 사용 (기본값: True, 2배 속도 향상)
        int8: INT8 quantization 사용 (calibration 필요)
        workspace: GPU 메모리 예산 MB (기본값: 4096MB)
        verbose: 상세 로그 출력
        min_batch: Minimum batch size
        opt_batch: Optimal batch size
        max_batch: Maximum batch size
        additional_args: 추가 trtexec 인자
    """

    print("=" * 80)
    print("ONNX → TensorRT 변환 (trtexec)")
    print("=" * 80)

    # 경로 확인
    onnx_path = Path(onnx_model_path)
    if not onnx_path.exists():
        raise FileNotFoundError(f"ONNX 모델을 찾을 수 없습니다: {onnx_path}")

    trt_path = Path(trt_output_path)
    trt_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n[1] 설정")
    print(f"    입력 ONNX: {onnx_path}")
    print(f"    출력 TRT: {trt_path}")
    print(f"    FP16: {fp16}")
    print(f"    INT8: {int8}")
    print(f"    Workspace: {workspace} MB")
    print(f"    Batch size: min={min_batch}, opt={opt_batch}, max={max_batch}")

    # trtexec 명령어 구성
    cmd = [
        trtexec_path,
        f'--onnx={onnx_path}',
        f'--saveEngine={trt_path}',
        f'--workspace={workspace}',
    ]

    if fp16:
        cmd.append('--fp16')

    if int8:
        cmd.append('--int8')

    if verbose:
        cmd.append('--verbose')

    # Batch size 설정 (dynamic shapes)
    # cmd.extend([
    #     f'--minShapes=images:{min_batch}x3x640x640',
    #     f'--optShapes=images:{opt_batch}x3x640x640',
    #     f'--maxShapes=images:{max_batch}x3x640x640',
    # ])

    if additional_args:
        cmd.extend(additional_args)

    print(f"\n[2] trtexec 명령어:")
    print(f"    {' '.join(cmd)}")

    # 변환 실행
    print(f"\n[3] TensorRT 엔진 빌드 중... (5~10분 소요 가능)")
    print(f"    이 작업은 시간이 오래 걸립니다. 기다려주세요...\n")

    start_time = time.time()
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )

        elapsed = time.time() - start_time
        print(f"\n    ✓ TensorRT 엔진 빌드 완료! ({elapsed:.1f}초)")

        # 출력 파싱 (성능 정보 추출)
        if 'mean' in result.stdout:
            print(f"\n[4] trtexec 벤치마크 결과:")
            for line in result.stdout.split('\n'):
                if 'mean' in line.lower() or 'throughput' in line.lower():
                    print(f"    {line.strip()}")

    except subprocess.CalledProcessError as e:
        print(f"\n❌ TensorRT 변환 실패!")
        print(f"\nStderr:\n{e.stderr}")
        raise

    # 파일 크기 확인
    onnx_size_mb = onnx_path.stat().st_size / (1024 * 1024)
    trt_size_mb = trt_path.stat().st_size / (1024 * 1024)

    print(f"\n[5] 변환 결과")
    print(f"    ONNX 모델: {onnx_size_mb:.2f} MB")
    print(f"    TensorRT 엔진: {trt_size_mb:.2f} MB")
    print(f"    저장 경로: {trt_path}")
    print(f"    빌드 시간: {elapsed:.1f}초")

    print("\n" + "=" * 80)
    print("✅ 변환 완료!")
    print("=" * 80)

    return str(trt_path)


def convert_all_models_to_trt(
    fp16: bool = True,
    int8: bool = False,
    skip_existing: bool = True,
    trtexec_path: str = 'trtexec',
):
    """프로젝트의 모든 ONNX 모델을 TensorRT로 변환"""

    BASE_DIR = Path(__file__).parent.parent

    # 변환할 모델 목록
    models_to_convert = [
        {
            'name': 'YOLO Vehicle Detection',
            'onnx_path': BASE_DIR / "checkpoints/car_detect/yolov8n.onnx",
            'trt_path': BASE_DIR / "checkpoints/car_detect/yolov8n.trt",
            'workspace': 4096,
        },
        {
            'name': 'YOLO Crosswalk Detection',
            'onnx_path': BASE_DIR / "checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.onnx",
            'trt_path': BASE_DIR / "checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.trt",
            'workspace': 4096,
        },
        {
            'name': 'Lane Segmentation (U-Net)',
            'onnx_path': BASE_DIR / "checkpoints/line_detect/lane_seg_epoch40.onnx",
            'trt_path': BASE_DIR / "checkpoints/line_detect/lane_seg_epoch40.trt",
            'workspace': 4096,
        },
    ]

    print("\n" + "=" * 80)
    print("전체 모델 TensorRT 변환")
    print("=" * 80)
    print(f"\nFP16: {fp16}")
    print(f"INT8: {int8}")
    print(f"Skip existing: {skip_existing}")
    print(f"\n전체 모델 개수: {len(models_to_convert)}")

    results = []
    for i, model_info in enumerate(models_to_convert, 1):
        print(f"\n\n{'━' * 80}")
        print(f"[{i}/{len(models_to_convert)}] {model_info['name']}")
        print('━' * 80)

        # ONNX 파일 존재 확인
        if not model_info['onnx_path'].exists():
            print(f"\n⚠️  ONNX 파일이 존재하지 않습니다: {model_info['onnx_path']}")
            print(f"    먼저 ONNX 변환을 실행하세요.")
            results.append({
                'name': model_info['name'],
                'status': 'ONNX_NOT_FOUND',
                'onnx_path': str(model_info['onnx_path']),
            })
            continue

        # 이미 TRT 파일이 존재하면 스킵
        if skip_existing and model_info['trt_path'].exists():
            trt_size_mb = model_info['trt_path'].stat().st_size / (1024 * 1024)
            print(f"\n⏭️  TensorRT 엔진이 이미 존재합니다 ({trt_size_mb:.2f} MB)")
            print(f"    경로: {model_info['trt_path']}")
            print(f"    변환을 스킵합니다.")
            results.append({
                'name': model_info['name'],
                'status': 'SKIPPED',
                'trt_path': str(model_info['trt_path']),
            })
            continue

        try:
            trt_path = convert_onnx_to_trt_cli(
                onnx_model_path=str(model_info['onnx_path']),
                trt_output_path=str(model_info['trt_path']),
                fp16=fp16,
                int8=int8,
                workspace=model_info['workspace'],
                trtexec_path=trtexec_path,
            )
            results.append({
                'name': model_info['name'],
                'status': 'SUCCESS',
                'trt_path': trt_path,
            })
        except Exception as e:
            print(f"\n❌ {model_info['name']} 변환 실패: {e}")
            results.append({
                'name': model_info['name'],
                'status': 'FAILED',
                'error': str(e),
            })

    # 최종 요약
    print("\n\n" + "=" * 80)
    print("변환 요약")
    print("=" * 80)

    success_count = sum(1 for r in results if r['status'] == 'SUCCESS')
    skipped_count = sum(1 for r in results if r['status'] == 'SKIPPED')
    failed_count = sum(1 for r in results if r['status'] == 'FAILED')
    onnx_missing_count = sum(1 for r in results if r['status'] == 'ONNX_NOT_FOUND')

    print(f"\n성공: {success_count}/{len(results)}")
    print(f"스킵: {skipped_count}/{len(results)}")
    print(f"실패: {failed_count}/{len(results)}")
    if onnx_missing_count > 0:
        print(f"ONNX 없음: {onnx_missing_count}/{len(results)}")

    if success_count > 0:
        print("\n✅ 성공한 모델:")
        for r in results:
            if r['status'] == 'SUCCESS':
                print(f"  - {r['name']}")
                print(f"    → {r['trt_path']}")

    if skipped_count > 0:
        print("\n⏭️  스킵한 모델:")
        for r in results:
            if r['status'] == 'SKIPPED':
                print(f"  - {r['name']}: {r['trt_path']}")

    if failed_count > 0:
        print("\n❌ 실패한 모델:")
        for r in results:
            if r['status'] == 'FAILED':
                print(f"  - {r['name']}: {r['error']}")

    if onnx_missing_count > 0:
        print("\n⚠️  ONNX 파일이 없는 모델:")
        for r in results:
            if r['status'] == 'ONNX_NOT_FOUND':
                print(f"  - {r['name']}: {r['onnx_path']}")

    # 결과를 JSON으로 저장
    results_file = Path(__file__).parent / "trt_conversion_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n📄 상세 결과 저장: {results_file}")

    print()
    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="ONNX 모델을 TensorRT로 변환")
    parser.add_argument(
        '--model',
        type=str,
        help='변환할 ONNX 모델 경로 (지정하지 않으면 전체 변환)',
    )
    parser.add_argument(
        '--output',
        type=str,
        help='TensorRT 엔진 출력 경로',
    )
    parser.add_argument(
        '--fp16',
        action='store_true',
        default=True,
        help='FP16 precision 사용 (기본값: True)',
    )
    parser.add_argument(
        '--no-fp16',
        action='store_false',
        dest='fp16',
        help='FP16 비활성화 (FP32 사용)',
    )
    parser.add_argument(
        '--int8',
        action='store_true',
        help='INT8 quantization 사용 (calibration 필요)',
    )
    parser.add_argument(
        '--workspace',
        type=int,
        default=4096,
        help='GPU 메모리 예산 MB (기본값: 4096)',
    )
    parser.add_argument(
        '--no-skip',
        action='store_false',
        dest='skip_existing',
        help='기존 TRT 엔진이 있어도 다시 변환',
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='상세 로그 출력',
    )

    args = parser.parse_args()

    # 환경 확인
    print("\n" + "=" * 80)
    print("TensorRT 환경 확인")
    print("=" * 80)
    trt_available = check_tensorrt_available()
    trtexec_path = check_trtexec_available()

    if not trtexec_path:
        print("\n❌ trtexec를 사용할 수 없습니다.")
        print("   JetPack이 설치된 Jetson 디바이스에서 실행하세요.")
        sys.exit(1)

    print()

    try:
        if args.model:
            # 단일 모델 변환
            if not args.output:
                # 출력 경로 자동 생성
                onnx_path = Path(args.model)
                args.output = onnx_path.with_suffix('.trt')

            convert_onnx_to_trt_cli(
                onnx_model_path=args.model,
                trt_output_path=args.output,
                fp16=args.fp16,
                int8=args.int8,
                workspace=args.workspace,
                verbose=args.verbose,
                trtexec_path=trtexec_path,
            )
        else:
            # 전체 모델 변환
            convert_all_models_to_trt(
                fp16=args.fp16,
                int8=args.int8,
                skip_existing=args.skip_existing,
                trtexec_path=trtexec_path,
            )

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
