"""
Jetson Orin Nano용 ONNX Export 스크립트
TensorRT FP16 최적화를 위한 호환성 보장

이 스크립트는:
1. lane_seg_epoch40.pt를 로드
2. Jetson TensorRT 호환 ONNX로 변환
3. 입력 shape: 1×3×360×640 (고정)
4. Opset 17 사용 (TensorRT 8.6+ 최적)
"""
import torch
import numpy as np
from pathlib import Path
import sys

# 현재 디렉토리에서 모델 클래스 임포트
from lane_seg_model import UNet


def export_to_onnx_for_jetson(
    checkpoint_path: str,
    onnx_output_path: str,
    input_shape: tuple = (1, 3, 360, 640),
    opset_version: int = 17,
    simplify: bool = True,
    verify: bool = True
):
    """
    Jetson Orin Nano용 ONNX Export

    Args:
        checkpoint_path: PyTorch 체크포인트 경로 (.pt)
        onnx_output_path: ONNX 출력 경로 (.onnx)
        input_shape: 입력 shape (batch, channels, height, width)
        opset_version: ONNX opset 버전
            - 17: TensorRT 8.6+ (Jetson Orin 권장)
            - 13: TensorRT 8.2+
            - 11: TensorRT 7.x (구형)
        simplify: onnx-simplifier 사용 여부 (권장)
        verify: ONNX 모델 검증 여부
    """
    print("=" * 70)
    print("Jetson Orin Nano용 ONNX Export")
    print("=" * 70)

    # ===== 1. 경로 확인 =====
    checkpoint_path = Path(checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"체크포인트를 찾을 수 없습니다: {checkpoint_path}")

    onnx_output_path = Path(onnx_output_path)
    onnx_output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n[1] 파일 경로")
    print(f"    입력 (PyTorch): {checkpoint_path}")
    print(f"    출력 (ONNX):    {onnx_output_path}")
    print(f"    입력 shape:     {input_shape}")
    print(f"    Opset 버전:     {opset_version}")

    # ===== 2. 모델 로드 =====
    print(f"\n[2] PyTorch 모델 로드 중...")

    # CPU에서 export (Jetson에서 실행 시 메모리 절약)
    device = 'cpu'
    print(f"    디바이스: {device} (export는 CPU 권장)")

    model = UNet(n_channels=3, n_classes=5).to(device)

    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)

    if 'model_state_dict' in checkpoint:
        state_dict = checkpoint['model_state_dict']
    elif 'state_dict' in checkpoint:
        state_dict = checkpoint['state_dict']
    else:
        state_dict = checkpoint

    model.load_state_dict(state_dict)
    model.eval()

    epoch = checkpoint.get('epoch', '?') if isinstance(checkpoint, dict) else '?'
    print(f"    ✓ 모델 로드 완료 (Epoch: {epoch})")

    # ===== 3. 더미 입력 생성 =====
    print(f"\n[3] 더미 입력 생성")
    print(f"    Shape: {input_shape}")

    batch_size, channels, height, width = input_shape
    dummy_input = torch.randn(batch_size, channels, height, width, device=device)

    # ===== 4. 추론 테스트 =====
    print(f"\n[4] PyTorch 추론 테스트")

    with torch.no_grad():
        output = model(dummy_input)

    print(f"    입력 shape:  {dummy_input.shape}")
    print(f"    출력 shape:  {output.shape}")
    print(f"    예상 shape:  torch.Size([1, 5, 360, 640])")

    if output.shape != (1, 5, 360, 640):
        raise ValueError(f"출력 shape 불일치: {output.shape}")

    print(f"    ✓ 추론 테스트 통과")

    # ===== 5. ONNX Export =====
    print(f"\n[5] ONNX Export 중... (1~2분 소요)")
    print(f"    Opset version: {opset_version}")

    # TensorRT 호환성을 위한 export 설정
    torch.onnx.export(
        model,
        dummy_input,
        str(onnx_output_path),
        export_params=True,
        opset_version=opset_version,
        do_constant_folding=True,  # 상수 폴딩 (최적화)
        input_names=['input'],
        output_names=['output'],
        # 동적 축 제거 (Jetson TensorRT 호환성 향상)
        dynamic_axes=None,  # 고정 batch size=1
        verbose=False,
        # TensorRT 호환 설정
        operator_export_type=torch.onnx.OperatorExportTypes.ONNX,
    )

    print(f"    ✓ ONNX Export 완료!")

    # ===== 6. 파일 크기 확인 =====
    print(f"\n[6] 파일 크기")
    pt_size_mb = checkpoint_path.stat().st_size / (1024 ** 2)
    onnx_size_mb = onnx_output_path.stat().st_size / (1024 ** 2)
    print(f"    PyTorch: {pt_size_mb:.2f} MB")
    print(f"    ONNX:    {onnx_size_mb:.2f} MB")

    # ===== 7. ONNX 검증 =====
    if verify:
        try:
            import onnx
            print(f"\n[7] ONNX 검증 중...")

            onnx_model = onnx.load(str(onnx_output_path))
            onnx.checker.check_model(onnx_model)

            print(f"    ✓ ONNX 모델 검증 성공!")

            # 입출력 정보
            print(f"\n    입력 정보:")
            for inp in onnx_model.graph.input:
                shape = [dim.dim_value for dim in inp.type.tensor_type.shape.dim]
                print(f"      {inp.name}: {shape}")

            print(f"\n    출력 정보:")
            for out in onnx_model.graph.output:
                shape = [dim.dim_value for dim in out.type.tensor_type.shape.dim]
                print(f"      {out.name}: {shape}")

        except ImportError:
            print(f"\n[7] ONNX 검증 스킵 (onnx 패키지 미설치)")
            print(f"    설치: pip install onnx")

    # ===== 8. ONNX Simplifier (선택) =====
    if simplify:
        try:
            import onnx
            from onnxsim import simplify as onnx_simplify

            print(f"\n[8] ONNX Simplifier 실행 중...")

            onnx_model = onnx.load(str(onnx_output_path))
            simplified_model, check = onnx_simplify(onnx_model)

            if check:
                simplified_path = onnx_output_path.with_stem(onnx_output_path.stem + "_simplified")
                onnx.save(simplified_model, str(simplified_path))

                simplified_size_mb = simplified_path.stat().st_size / (1024 ** 2)
                print(f"    ✓ Simplifier 완료!")
                print(f"    원본:     {onnx_size_mb:.2f} MB")
                print(f"    간소화:   {simplified_size_mb:.2f} MB")
                print(f"    저장:     {simplified_path.name}")
            else:
                print(f"    ⚠️  Simplifier 검증 실패, 원본 사용 권장")

        except ImportError:
            print(f"\n[8] ONNX Simplifier 스킵 (onnx-simplifier 미설치)")
            print(f"    설치: pip install onnx-simplifier")
        except Exception as e:
            print(f"\n[8] ONNX Simplifier 실패: {e}")
            print(f"    원본 ONNX 파일을 사용하세요.")

    # ===== 9. TensorRT 변환 가이드 =====
    print("\n" + "=" * 70)
    print("Export 완료!")
    print("=" * 70)
    print(f"\n저장된 파일: {onnx_output_path}")

    print(f"\n다음 단계 (Jetson Orin Nano에서 실행):")
    print(f"\n1. TensorRT 엔진 빌드 (FP16 최적화)")
    print(f"   ```")
    print(f"   /usr/src/tensorrt/bin/trtexec \\")
    print(f"     --onnx={onnx_output_path.name} \\")
    print(f"     --saveEngine=lane_seg_fp16.trt \\")
    print(f"     --fp16 \\")
    print(f"     --workspace=4096 \\")
    print(f"     --verbose")
    print(f"   ```")

    print(f"\n2. TensorRT 엔진 빌드 (INT8 최적화, 추가 성능 향상)")
    print(f"   ```")
    print(f"   /usr/src/tensorrt/bin/trtexec \\")
    print(f"     --onnx={onnx_output_path.name} \\")
    print(f"     --saveEngine=lane_seg_int8.trt \\")
    print(f"     --int8 \\")
    print(f"     --workspace=4096 \\")
    print(f"     --verbose")
    print(f"   ```")

    print(f"\n3. 추론 성능 벤치마크")
    print(f"   ```")
    print(f"   /usr/src/tensorrt/bin/trtexec \\")
    print(f"     --loadEngine=lane_seg_fp16.trt \\")
    print(f"     --iterations=100 \\")
    print(f"     --avgRuns=10")
    print(f"   ```")

    print(f"\n예상 성능:")
    print(f"  - CPU fallback (기존):   ~2000ms")
    print(f"  - TensorRT FP16 (최적화): ~80-150ms")
    print(f"  - TensorRT INT8 (최대):   ~40-80ms")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    """
    실행 예시:
    1. 기본 실행 (Jetson에서):
       python export_to_onnx_jetson.py

    2. 특정 경로 지정:
       python export_to_onnx_jetson.py \\
         /path/to/lane_seg_epoch40.pt \\
         /output/lane_seg.onnx

    3. Opset 버전 지정:
       python export_to_onnx_jetson.py \\
         checkpoint.pt output.onnx 13
    """

    # 기본 경로 설정
    if len(sys.argv) > 1:
        CHECKPOINT_PATH = sys.argv[1]
    else:
        CHECKPOINT_PATH = "/home/roadcop/workspace/S13P31A302/emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.pt"

    if len(sys.argv) > 2:
        ONNX_OUTPUT_PATH = sys.argv[2]
    else:
        ONNX_OUTPUT_PATH = "/home/roadcop/workspace/S13P31A302/emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.onnx"

    if len(sys.argv) > 3:
        OPSET_VERSION = int(sys.argv[3])
    else:
        OPSET_VERSION = 17  # Jetson Orin Nano 권장 (TensorRT 8.6+)

    # 입력 shape (고정)
    INPUT_SHAPE = (1, 3, 360, 640)  # Batch=1, RGB, H=360, W=640

    print(f"\n[실행 설정]")
    print(f"  체크포인트:  {CHECKPOINT_PATH}")
    print(f"  ONNX 출력:   {ONNX_OUTPUT_PATH}")
    print(f"  입력 shape:  {INPUT_SHAPE}")
    print(f"  Opset 버전:  {OPSET_VERSION}")
    print()

    try:
        export_to_onnx_for_jetson(
            checkpoint_path=CHECKPOINT_PATH,
            onnx_output_path=ONNX_OUTPUT_PATH,
            input_shape=INPUT_SHAPE,
            opset_version=OPSET_VERSION,
            simplify=True,
            verify=True
        )

        print("\n✓ 모든 단계 완료!")
        print("\nJetson 담당자에게 다음 파일들을 전달하세요:")
        print("  1. lane_seg_model.py       (U-Net 모델 클래스)")
        print("  2. load_model.py           (PyTorch 로드 스크립트)")
        print("  3. export_to_onnx_jetson.py (ONNX export 스크립트)")
        print(f"  4. {Path(ONNX_OUTPUT_PATH).name}  (변환된 ONNX 파일)")

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
