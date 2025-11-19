#!/usr/bin/env python3
"""
YOLO 모델을 ONNX로 변환하는 스크립트
Jetson 환경에서 TensorRT 변환을 위한 중간 단계
"""

from pathlib import Path
import sys
from ultralytics import YOLO


def convert_yolo_to_onnx(
    pt_model_path: str,
    onnx_output_path: str = None,
    imgsz: int = 640,
    simplify: bool = True,
    dynamic: bool = False,
    opset: int = 11,
):
    """
    YOLO 모델을 ONNX 형식으로 변환

    Args:
        pt_model_path: PyTorch 모델 경로 (.pt)
        onnx_output_path: ONNX 출력 경로 (None이면 자동 생성)
        imgsz: 입력 이미지 크기 (기본값: 640)
        simplify: ONNX 모델 단순화 여부 (기본값: True)
        dynamic: Dynamic batch size 지원 여부 (기본값: False, TRT는 고정 크기 권장)
        opset: ONNX opset 버전 (기본값: 11, TensorRT 호환)
    """

    print("=" * 80)
    print("YOLO → ONNX 변환 시작")
    print("=" * 80)

    # 경로 확인
    pt_path = Path(pt_model_path)
    if not pt_path.exists():
        raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {pt_path}")

    # ONNX 출력 경로 자동 생성
    if onnx_output_path is None:
        onnx_output_path = pt_path.with_suffix('.onnx')
    else:
        onnx_output_path = Path(onnx_output_path)

    onnx_output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n[1] 설정")
    print(f"    입력 모델: {pt_path}")
    print(f"    출력 모델: {onnx_output_path}")
    print(f"    이미지 크기: {imgsz}x{imgsz}")
    print(f"    Dynamic batch: {dynamic}")
    print(f"    ONNX opset: {opset}")
    print(f"    Simplify: {simplify}")

    # YOLO 모델 로드
    print(f"\n[2] YOLO 모델 로드 중...")
    model = YOLO(str(pt_path))
    print(f"    ✓ 모델 로드 완료")

    # ONNX 변환
    print(f"\n[3] ONNX 변환 중... (1~2분 소요 가능)")
    try:
        export_path = model.export(
            format='onnx',
            imgsz=imgsz,
            dynamic=dynamic,
            simplify=simplify,
            opset=opset,
        )
        print(f"    ✓ ONNX 변환 완료!")

        # 파일 이름 변경 (ultralytics가 자동 생성한 이름 → 원하는 이름)
        generated_onnx = Path(export_path)
        if generated_onnx != onnx_output_path:
            if onnx_output_path.exists():
                onnx_output_path.unlink()
            generated_onnx.rename(onnx_output_path)
            print(f"    ✓ 파일명 변경: {onnx_output_path.name}")

    except Exception as e:
        print(f"    ❌ 변환 실패: {e}")
        raise

    # 파일 크기 확인
    pt_size_mb = pt_path.stat().st_size / (1024 * 1024)
    onnx_size_mb = onnx_output_path.stat().st_size / (1024 * 1024)

    print(f"\n[4] 변환 결과")
    print(f"    PyTorch 모델: {pt_size_mb:.2f} MB")
    print(f"    ONNX 모델: {onnx_size_mb:.2f} MB")
    print(f"    저장 경로: {onnx_output_path}")

    # ONNX 검증
    try:
        import onnx
        print(f"\n[5] ONNX 모델 검증 중...")
        onnx_model = onnx.load(str(onnx_output_path))
        onnx.checker.check_model(onnx_model)
        print(f"    ✓ ONNX 모델 검증 성공!")

        # 입출력 정보
        print(f"\n    입력 정보:")
        for inp in onnx_model.graph.input:
            print(f"      - {inp.name}")

        print(f"\n    출력 정보:")
        for out in onnx_model.graph.output:
            print(f"      - {out.name}")

    except ImportError:
        print(f"\n[5] ONNX 검증 스킵 (onnx 패키지 미설치)")

    print("\n" + "=" * 80)
    print("✅ 변환 완료!")
    print("=" * 80)
    print(f"\n다음 단계:")
    print(f"  TensorRT로 변환:")
    print(f"    python convert_to_tensorrt.py --model {onnx_output_path.name}")
    print()

    return str(onnx_output_path)


def convert_all_yolo_models():
    """프로젝트의 모든 YOLO 모델을 ONNX로 변환"""

    BASE_DIR = Path(__file__).parent.parent

    # 변환할 모델 목록
    models_to_convert = [
        {
            'name': 'YOLO Vehicle Detection',
            'pt_path': BASE_DIR / "checkpoints/car_detect/yolov8n.pt",
            'onnx_path': BASE_DIR / "checkpoints/car_detect/yolov8n.onnx",
            'imgsz': 640,
        },
        {
            'name': 'YOLO Crosswalk Detection',
            'pt_path': BASE_DIR / "checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.pt",
            'onnx_path': BASE_DIR / "checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.onnx",
            'imgsz': 640,
        },
    ]

    print("\n" + "=" * 80)
    print("전체 YOLO 모델 ONNX 변환")
    print("=" * 80)
    print(f"\n변환할 모델 개수: {len(models_to_convert)}")

    results = []
    for i, model_info in enumerate(models_to_convert, 1):
        print(f"\n\n{'━' * 80}")
        print(f"[{i}/{len(models_to_convert)}] {model_info['name']}")
        print('━' * 80)

        try:
            onnx_path = convert_yolo_to_onnx(
                pt_model_path=str(model_info['pt_path']),
                onnx_output_path=str(model_info['onnx_path']),
                imgsz=model_info['imgsz'],
            )
            results.append({
                'name': model_info['name'],
                'status': 'SUCCESS',
                'onnx_path': onnx_path,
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
    failed_count = len(results) - success_count

    print(f"\n성공: {success_count}/{len(results)}")
    print(f"실패: {failed_count}/{len(results)}")

    if success_count > 0:
        print("\n✅ 성공한 모델:")
        for r in results:
            if r['status'] == 'SUCCESS':
                print(f"  - {r['name']}")
                print(f"    → {r['onnx_path']}")

    if failed_count > 0:
        print("\n❌ 실패한 모델:")
        for r in results:
            if r['status'] == 'FAILED':
                print(f"  - {r['name']}: {r['error']}")

    print()
    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="YOLO 모델을 ONNX로 변환")
    parser.add_argument(
        '--model',
        type=str,
        help='변환할 .pt 모델 경로 (지정하지 않으면 전체 변환)',
    )
    parser.add_argument(
        '--output',
        type=str,
        help='ONNX 출력 경로 (지정하지 않으면 자동 생성)',
    )
    parser.add_argument(
        '--imgsz',
        type=int,
        default=640,
        help='입력 이미지 크기 (기본값: 640)',
    )
    parser.add_argument(
        '--dynamic',
        action='store_true',
        help='Dynamic batch size 지원 (TensorRT는 권장하지 않음)',
    )
    parser.add_argument(
        '--opset',
        type=int,
        default=11,
        help='ONNX opset 버전 (기본값: 11)',
    )

    args = parser.parse_args()

    try:
        if args.model:
            # 단일 모델 변환
            convert_yolo_to_onnx(
                pt_model_path=args.model,
                onnx_output_path=args.output,
                imgsz=args.imgsz,
                dynamic=args.dynamic,
                opset=args.opset,
            )
        else:
            # 전체 모델 변환
            convert_all_yolo_models()

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
