"""
U-Net Lane Segmentation 모델을 ONNX로 변환하는 스크립트
CPU 환경에서 실행 가능
"""
import pathlib
import platform

# Windows에서 PosixPath 문제 해결
if platform.system() == 'Windows':
    pathlib.PosixPath = pathlib.WindowsPath

import torch
import torch.nn as nn
import torch.nn.functional as F
from pathlib import Path
import sys

# 상위 디렉토리를 path에 추가하여 models 모듈 임포트 가능하게 함
sys.path.append(str(Path(__file__).parent.parent))

from models.lane_detector import UNet


def convert_lane_model_to_onnx(
    pt_model_path: str,
    onnx_output_path: str,
    input_height: int = 360,
    input_width: int = 640,
    opset_version: int = 11
):
    """
    U-Net Lane Segmentation 모델을 ONNX로 변환

    Args:
        pt_model_path: PyTorch 모델 파일 경로 (.pt)
        onnx_output_path: ONNX 출력 파일 경로 (.onnx)
        input_height: 입력 이미지 높이 (기본값: 360)
        input_width: 입력 이미지 너비 (기본값: 640)
        opset_version: ONNX opset 버전 (기본값: 11, TensorRT 호환)
    """

    print("=" * 70)
    print("U-Net Lane Segmentation → ONNX 변환 시작")
    print("=" * 70)

    # 경로 확인
    pt_path = Path(pt_model_path)
    if not pt_path.exists():
        raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {pt_path}")

    onnx_path = Path(onnx_output_path)
    onnx_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n[1] 모델 파일 확인")
    print(f"    입력: {pt_path}")
    print(f"    출력: {onnx_path}")
    print(f"    입력 크기: {input_width}x{input_height}")

    # CPU 디바이스 사용 (VSCode 환경)
    device = 'cpu'
    print(f"\n[2] 디바이스: {device} (GPU 사용 안 함)")

    # 모델 로드
    print(f"\n[3] PyTorch 모델 로드 중...")
    model = UNet(n_channels=3, n_classes=5).to(device)

    checkpoint = torch.load(pt_path, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()

    epoch = checkpoint.get('epoch', '?')
    print(f"    ✓ 모델 로드 완료 (Epoch: {epoch})")

    # 더미 입력 생성
    print(f"\n[4] 더미 입력 생성 (배치=1, 채널=3, 높이={input_height}, 너비={input_width})")
    dummy_input = torch.randn(1, 3, input_height, input_width, device=device)

    # 모델 테스트 실행
    print(f"\n[5] 모델 추론 테스트...")
    with torch.no_grad():
        output = model(dummy_input)
    print(f"    ✓ 출력 shape: {output.shape}")
    print(f"    ✓ 예상: [1, 5, {input_height}, {input_width}]")

    # ONNX 변환
    print(f"\n[6] ONNX 변환 중... (opset_version={opset_version})")
    print(f"    이 작업은 1~2분 정도 소요될 수 있습니다...")

    torch.onnx.export(
        model,
        dummy_input,
        str(onnx_path),
        export_params=True,
        opset_version=opset_version,
        do_constant_folding=True,
        input_names=['input'],
        output_names=['output'],
        dynamic_axes={
            'input': {0: 'batch_size'},
            'output': {0: 'batch_size'}
        },
        verbose=False
    )

    print(f"    ✓ ONNX 변환 완료!")

    # 파일 크기 확인
    onnx_size_mb = onnx_path.stat().st_size / (1024 * 1024)
    pt_size_mb = pt_path.stat().st_size / (1024 * 1024)

    print(f"\n[7] 변환 결과")
    print(f"    PyTorch 모델: {pt_size_mb:.2f} MB")
    print(f"    ONNX 모델: {onnx_size_mb:.2f} MB")
    print(f"    저장 경로: {onnx_path}")

    # ONNX 모델 검증 (onnx 패키지가 있으면)
    try:
        import onnx
        print(f"\n[8] ONNX 모델 검증 중...")
        onnx_model = onnx.load(str(onnx_path))
        onnx.checker.check_model(onnx_model)
        print(f"    ✓ ONNX 모델 검증 성공!")

        # 입력/출력 정보 출력
        print(f"\n    입력 정보:")
        for input_info in onnx_model.graph.input:
            print(f"      - {input_info.name}: {input_info.type.tensor_type.shape.dim}")

        print(f"\n    출력 정보:")
        for output_info in onnx_model.graph.output:
            print(f"      - {output_info.name}: {output_info.type.tensor_type.shape.dim}")

    except ImportError:
        print(f"\n[8] ONNX 검증 스킵 (onnx 패키지 미설치)")
        print(f"    검증을 원하면: pip install onnx")

    print("\n" + "=" * 70)
    print("변환 완료!")
    print("=" * 70)
    print(f"\n다음 단계:")
    print(f"  1. Jetson에서 TensorRT로 변환하여 추가 최적화")
    print(f"     trtexec --onnx={onnx_path.name} --saveEngine=lane_seg.trt --fp16")
    print(f"  2. config/model_config.yaml에서 모델 경로 업데이트")
    print()


if __name__ == "__main__":
    # 기본 경로 설정
    BASE_DIR = Path(__file__).parent.parent

    # 변환할 모델 경로
    PT_MODEL_PATH = BASE_DIR / "checkpoints" / "license_plate_detect" / "kr_license_plate_detector.pt"

    # ONNX 출력 경로
    ONNX_OUTPUT_PATH = BASE_DIR / "checkpoints" / "license_plate_detect" / "kr_license_plate_detector.onnx"

    # 입력 크기 (config와 동일하게)
    INPUT_HEIGHT = 360
    INPUT_WIDTH = 640

    # ONNX opset 버전 (TensorRT 호환성을 위해 11 사용)
    OPSET_VERSION = 11

    print("\n설정:")
    print(f"  PyTorch 모델: {PT_MODEL_PATH}")
    print(f"  ONNX 출력: {ONNX_OUTPUT_PATH}")
    print(f"  입력 크기: {INPUT_WIDTH}x{INPUT_HEIGHT}")
    print(f"  Opset 버전: {OPSET_VERSION}")
    print()

    # 변환 실행
    try:
        convert_lane_model_to_onnx(
            pt_model_path=str(PT_MODEL_PATH),
            onnx_output_path=str(ONNX_OUTPUT_PATH),
            input_height=INPUT_HEIGHT,
            input_width=INPUT_WIDTH,
            opset_version=OPSET_VERSION
        )
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
