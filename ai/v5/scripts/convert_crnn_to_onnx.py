"""
CRNN OCR 모델을 ONNX 포맷으로 변환하는 스크립트

Usage:
    python convert_crnn_to_onnx.py
"""

import sys
import os
import io

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import torch
import torch.onnx
import json
from pathlib import Path

# 현재 디렉토리를 sys.path에 추가 (CRNN 클래스 import를 위해)
sys.path.append(str(Path(__file__).parent / 'pipeline'))

from pipeline.detection_ocr import CRNN


def convert_crnn_to_onnx(
    pth_path: str,
    config_path: str,
    output_path: str,
    use_attention: bool = False,
    opset_version: int = 11,
    verbose: bool = True
):
    """
    CRNN 모델을 ONNX로 변환

    Args:
        pth_path: .pth 가중치 파일 경로
        config_path: config JSON 경로
        output_path: 출력 ONNX 파일 경로
        use_attention: Attention 사용 여부
        opset_version: ONNX opset 버전 (기본값: 11)
        verbose: 상세 출력 여부
    """

    print("=" * 60)
    print("🚀 CRNN 모델 ONNX 변환 시작")
    print("=" * 60)

    # 1. Config 로드
    print(f"\n📄 Config 로드 중: {config_path}")
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    img_height = config['img_height']
    img_width = config['img_width']
    num_classes = config['num_classes']

    print(f"   - 이미지 크기: {img_height} x {img_width}")
    print(f"   - 클래스 수: {num_classes}")
    print(f"   - Attention: {use_attention}")

    # 2. 모델 생성
    print(f"\n🏗️  모델 아키텍처 생성 중...")
    model = CRNN(
        img_height=img_height,
        img_width=img_width,
        num_chars=num_classes,
        use_attention=use_attention
    )

    # 3. 가중치 로드
    print(f"\n💾 가중치 로드 중: {pth_path}")
    checkpoint = torch.load(pth_path, map_location='cpu')
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()

    if 'model_info' in config:
        info = config['model_info']
        print(f"   - 정확도: {info.get('accuracy', 'N/A')}%")
        print(f"   - 문자 정확도: {info.get('char_accuracy', 'N/A')}%")
        print(f"   - Epoch: {info.get('epoch', 'N/A')}")

    # 4. 더미 입력 생성
    print(f"\n🎯 더미 입력 생성 중...")
    dummy_input = torch.randn(1, 1, img_height, img_width)
    print(f"   - 입력 shape: {list(dummy_input.shape)}")

    # 5. 모델 테스트 (ONNX 변환 전 검증)
    print(f"\n🧪 모델 테스트 중...")
    with torch.no_grad():
        output = model(dummy_input)
    print(f"   - 출력 shape: {list(output.shape)}")
    print(f"   ✅ 모델 정상 동작 확인")

    # 6. ONNX 변환
    print(f"\n⚙️  ONNX 변환 중...")
    torch.onnx.export(
        model,
        dummy_input,
        output_path,
        export_params=True,
        opset_version=opset_version,
        do_constant_folding=True,
        input_names=['input'],
        output_names=['output'],
        dynamic_axes={
            'input': {0: 'batch_size'},
            'output': {0: 'batch_size'}
        },
        verbose=verbose
    )

    print(f"\n✅ ONNX 변환 완료!")
    print(f"   - 저장 경로: {output_path}")
    print(f"   - Opset 버전: {opset_version}")

    # 7. 파일 크기 확인
    file_size = Path(output_path).stat().st_size / (1024 * 1024)
    print(f"   - 파일 크기: {file_size:.2f} MB")

    # 8. ONNX 모델 검증 (optional)
    try:
        import onnx
        print(f"\n🔍 ONNX 모델 검증 중...")
        onnx_model = onnx.load(output_path)
        onnx.checker.check_model(onnx_model)
        print(f"   ✅ ONNX 모델 유효성 검증 완료")
    except ImportError:
        print(f"\n⚠️  onnx 패키지가 설치되어 있지 않습니다.")
        print(f"   검증을 건너뜁니다. (선택사항)")
    except Exception as e:
        print(f"\n⚠️  ONNX 모델 검증 실패: {e}")

    # 9. 요약
    print("\n" + "=" * 60)
    print("📊 변환 요약")
    print("=" * 60)
    print(f"입력:")
    print(f"  - PyTorch 모델: {pth_path}")
    print(f"  - Config: {config_path}")
    print(f"출력:")
    print(f"  - ONNX 모델: {output_path}")
    print(f"  - 크기: {file_size:.2f} MB")
    print(f"모델 스펙:")
    print(f"  - 입력 shape: [batch_size, 1, {img_height}, {img_width}]")
    print(f"  - 출력 shape: [batch_size, seq_length, {num_classes}]")
    print("=" * 60)


def verify_onnx_inference(onnx_path: str, config_path: str, test_image_path: str = None):
    """
    변환된 ONNX 모델로 추론 테스트

    Args:
        onnx_path: ONNX 모델 경로
        config_path: Config JSON 경로
        test_image_path: 테스트 이미지 경로 (optional)
    """
    try:
        import onnxruntime as ort
        import numpy as np

        print("\n" + "=" * 60)
        print("🧪 ONNX 모델 추론 테스트")
        print("=" * 60)

        # Config 로드
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        # ONNX Runtime 세션 생성
        print(f"\n📦 ONNX Runtime 세션 생성 중...")
        session = ort.InferenceSession(onnx_path)

        # 입력/출력 정보 출력
        print(f"\n입력 정보:")
        for inp in session.get_inputs():
            print(f"  - 이름: {inp.name}, Shape: {inp.shape}, Type: {inp.type}")

        print(f"\n출력 정보:")
        for out in session.get_outputs():
            print(f"  - 이름: {out.name}, Shape: {out.shape}, Type: {out.type}")

        # 더미 입력으로 추론 테스트
        print(f"\n🎯 더미 입력으로 추론 테스트 중...")
        dummy_input = np.random.randn(1, 1, config['img_height'], config['img_width']).astype(np.float32)

        outputs = session.run(None, {'input': dummy_input})
        print(f"   ✅ 추론 성공!")
        print(f"   - 출력 shape: {outputs[0].shape}")

        # 실제 이미지 테스트 (optional)
        if test_image_path:
            import cv2
            print(f"\n📸 실제 이미지로 테스트 중: {test_image_path}")

            # 이미지 로드 및 전처리
            image = cv2.imread(test_image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                print(f"   ⚠️  이미지 로드 실패")
            else:
                # 리사이즈
                image = cv2.resize(image, (config['img_width'], config['img_height']))
                # 정규화
                image = image.astype(np.float32) / 255.0
                # Reshape
                image = image.reshape(1, 1, config['img_height'], config['img_width'])

                # 추론
                outputs = session.run(None, {'input': image})

                # 결과 디코딩
                pred_indices = outputs[0].argmax(axis=2)[0]

                # CTC 디코딩
                idx_to_char = {int(k): v for k, v in config['idx_to_char'].items()}
                blank_idx = config['blank_idx']

                chars = []
                prev_idx = None
                for idx in pred_indices:
                    if idx == blank_idx:
                        prev_idx = None
                        continue
                    if idx != prev_idx:
                        chars.append(idx_to_char[idx])
                        prev_idx = idx

                text = ''.join(chars)
                print(f"   ✅ 인식 결과: {text}")

        print("\n" + "=" * 60)
        print("✅ ONNX 모델 추론 테스트 완료!")
        print("=" * 60)

    except ImportError:
        print("\n⚠️  onnxruntime 패키지가 설치되어 있지 않습니다.")
        print("   설치: pip install onnxruntime")
    except Exception as e:
        print(f"\n❌ ONNX 추론 테스트 실패: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    # 프로젝트 루트 경로
    PROJECT_ROOT = Path(__file__).parent

    # 입력 파일 경로
    pth_path = PROJECT_ROOT / 'checkpoints/ocr/crnn_ocr_model.pth'
    config_path = PROJECT_ROOT / 'config/crnn_config.json'

    # 출력 파일 경로
    output_path = PROJECT_ROOT / 'checkpoints/ocr/crnn_ocr_model.onnx'

    # 변환 실행
    convert_crnn_to_onnx(
        pth_path=str(pth_path),
        config_path=str(config_path),
        output_path=str(output_path),
        use_attention=False,  # Attention 사용 여부
        opset_version=11,
        verbose=False  # ONNX 변환 시 상세 로그 출력 (True: 매우 많은 로그)
    )

    # ONNX 모델 추론 테스트 (optional)
    verify_onnx_inference(
        onnx_path=str(output_path),
        config_path=str(config_path),
        test_image_path=None  # 테스트 이미지 경로 (optional)
    )

    print("\n✅ 모든 작업 완료!")
