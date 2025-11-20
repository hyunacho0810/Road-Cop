"""
lane_seg_epoch40.pt PyTorch 모델 로드 스크립트
Jetson Orin Nano에서 실행 가능

이 스크립트는:
1. lane_seg_model.py에서 U-Net 모델 클래스 임포트
2. lane_seg_epoch40.pt 체크포인트 로드
3. 모델 검증 및 추론 테스트
"""
import torch
import numpy as np
from pathlib import Path
import sys

# 현재 디렉토리에서 모델 클래스 임포트
from lane_seg_model import UNet, get_model_info


def load_lane_segmentation_model(
    checkpoint_path: str,
    device: str = 'cuda',
    verbose: bool = True
) -> torch.nn.Module:
    """
    lane_seg_epoch40.pt 모델 로드

    Args:
        checkpoint_path: .pt 파일 경로
        device: 'cuda' 또는 'cpu'
        verbose: 로딩 정보 출력 여부

    Returns:
        model: 로드된 U-Net 모델 (eval mode)
    """
    if verbose:
        print("=" * 70)
        print("LaneSeg PyTorch 모델 로딩")
        print("=" * 70)

    # 경로 확인
    checkpoint_path = Path(checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"체크포인트 파일을 찾을 수 없습니다: {checkpoint_path}")

    if verbose:
        print(f"\n[1] 체크포인트 파일")
        print(f"    경로: {checkpoint_path}")
        print(f"    크기: {checkpoint_path.stat().st_size / (1024**2):.2f} MB")

    # 디바이스 설정
    if device == 'cuda' and not torch.cuda.is_available():
        print(f"    ⚠️  CUDA 사용 불가, CPU로 전환합니다.")
        device = 'cpu'

    if verbose:
        print(f"\n[2] 디바이스: {device}")
        if device == 'cuda':
            print(f"    GPU: {torch.cuda.get_device_name(0)}")
            print(f"    CUDA Version: {torch.version.cuda}")

    # 모델 초기화
    if verbose:
        print(f"\n[3] U-Net 모델 초기화 (n_channels=3, n_classes=5)")

    model = UNet(n_channels=3, n_classes=5)

    # 체크포인트 로드
    if verbose:
        print(f"\n[4] 체크포인트 로드 중...")

    checkpoint = torch.load(
        checkpoint_path,
        map_location=device,
        weights_only=False  # 전체 체크포인트 로드 (optimizer 등 포함 가능)
    )

    # state_dict 추출
    if 'model_state_dict' in checkpoint:
        state_dict = checkpoint['model_state_dict']
    elif 'state_dict' in checkpoint:
        state_dict = checkpoint['state_dict']
    else:
        # 체크포인트가 state_dict 자체인 경우
        state_dict = checkpoint

    # 모델에 가중치 로드
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()  # 평가 모드로 전환 (BatchNorm, Dropout 비활성화)

    if verbose:
        print(f"    ✓ 가중치 로드 완료")

        # 체크포인트 메타데이터 출력
        if isinstance(checkpoint, dict):
            print(f"\n[5] 체크포인트 메타데이터")
            if 'epoch' in checkpoint:
                print(f"    Epoch: {checkpoint['epoch']}")
            if 'loss' in checkpoint:
                print(f"    Loss: {checkpoint['loss']:.4f}")
            if 'optimizer_state_dict' in checkpoint:
                print(f"    Optimizer 상태: 포함됨")

        # 모델 정보 출력
        print(f"\n[6] 모델 정보")
        info = get_model_info(model)
        for key, value in info.items():
            if isinstance(value, float):
                print(f"    {key}: {value:.2f}")
            else:
                print(f"    {key}: {value}")

    if verbose:
        print("\n" + "=" * 70)
        print("모델 로드 완료!")
        print("=" * 70)

    return model


def test_model_inference(
    model: torch.nn.Module,
    device: str = 'cuda',
    input_shape: tuple = (1, 3, 360, 640)
):
    """
    모델 추론 테스트

    Args:
        model: 로드된 모델
        device: 디바이스
        input_shape: 입력 shape (batch, channels, height, width)
    """
    print("\n" + "=" * 70)
    print("추론 테스트")
    print("=" * 70)

    # 더미 입력 생성
    print(f"\n[1] 더미 입력 생성: {input_shape}")
    dummy_input = torch.randn(*input_shape, device=device)

    # 추론 실행
    print(f"\n[2] 추론 실행 중...")
    with torch.no_grad():
        output = model(dummy_input)

    print(f"    ✓ 추론 완료")
    print(f"\n[3] 출력 정보")
    print(f"    출력 shape: {output.shape}")
    print(f"    예상 shape: torch.Size([1, 5, 360, 640])")
    print(f"    데이터 타입: {output.dtype}")
    print(f"    디바이스: {output.device}")

    # Softmax 적용 후 예측 클래스
    probs = torch.softmax(output, dim=1)
    pred_mask = output.argmax(dim=1).squeeze(0).cpu().numpy()

    print(f"\n[4] 예측 결과")
    print(f"    확률 범위: [{probs.min():.4f}, {probs.max():.4f}]")
    print(f"    예측 마스크 shape: {pred_mask.shape}")
    print(f"    클래스 분포:")

    class_names = ['background', 'white_solid', 'white_dotted', 'yellow_solid', 'yellow_dotted']
    for i in range(5):
        pixel_count = (pred_mask == i).sum()
        percentage = pixel_count / pred_mask.size * 100
        print(f"      Class {i} ({class_names[i]:14s}): {pixel_count:6d} pixels ({percentage:5.2f}%)")

    print("\n" + "=" * 70)
    print("테스트 완료!")
    print("=" * 70)


if __name__ == "__main__":
    """
    실행 예시:
    1. Jetson에서 직접 실행:
       python load_model.py

    2. 특정 경로 지정:
       python load_model.py /path/to/lane_seg_epoch40.pt

    3. CPU 모드:
       python load_model.py /path/to/lane_seg_epoch40.pt cpu
    """

    # 기본 경로 설정
    if len(sys.argv) > 1:
        CHECKPOINT_PATH = sys.argv[1]
    else:
        # 상대 경로 (Jetson에서 실행 시)
        CHECKPOINT_PATH = "/home/roadcop/workspace/S13P31A302/emb/ai/v5/checkpoints/line_detect/lane_seg_epoch40.pt"

    # 디바이스 설정
    if len(sys.argv) > 2:
        DEVICE = sys.argv[2]
    else:
        DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

    print(f"\n[설정]")
    print(f"  체크포인트: {CHECKPOINT_PATH}")
    print(f"  디바이스: {DEVICE}")
    print()

    try:
        # 모델 로드
        model = load_lane_segmentation_model(
            checkpoint_path=CHECKPOINT_PATH,
            device=DEVICE,
            verbose=True
        )

        # 추론 테스트
        test_model_inference(model, device=DEVICE)

        print("\n✓ 모든 테스트 통과!")
        print("\n다음 단계:")
        print("  → export_to_onnx_jetson.py를 실행하여 ONNX로 변환")

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
