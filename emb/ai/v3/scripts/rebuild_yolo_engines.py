#!/usr/bin/env python3
"""
YOLO 모델을 현재 Jetson에서 TensorRT 엔진으로 재빌드
Ultralytics YOLO의 export 기능을 사용하여 최적화된 엔진 생성
"""

import sys
from pathlib import Path

# 프로젝트 루트 경로 추가
script_path = Path(__file__).resolve()
PROJECT_ROOT = script_path.parent.parent.parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ultralytics import YOLO

def export_yolo_to_tensorrt(model_path: str, output_name: str):
    """
    YOLO 모델을 TensorRT 엔진으로 변환

    Args:
        model_path: .pt 모델 경로
        output_name: 출력 엔진 설명
    """
    print(f"\n{'='*80}")
    print(f"🚀 {output_name} TensorRT 엔진 빌드 시작")
    print(f"{'='*80}")
    print(f"모델 경로: {model_path}")

    model_path = Path(model_path)
    if not model_path.exists():
        print(f"❌ 모델 파일을 찾을 수 없습니다: {model_path}")
        return False

    try:
        # YOLO 모델 로드
        print(f"\n1️⃣  PyTorch 모델 로드 중...")
        model = YOLO(str(model_path))

        # TensorRT 엔진으로 내보내기
        print(f"\n2️⃣  TensorRT 엔진 빌드 중...")
        print(f"   - FP16 최적화: 활성화")
        print(f"   - 디바이스: CUDA:0")
        print(f"   - Jetson GPU에 최적화된 커널 선택")

        success = model.export(
            format="engine",
            half=True,      # FP16 최적화
            device=0,       # CUDA:0
            simplify=True   # ONNX 단순화
        )

        if success:
            # 생성된 엔진 파일 경로 확인
            engine_path = model_path.with_suffix('.engine')
            print(f"\n✅ TensorRT 엔진 빌드 완료!")
            print(f"   - 엔진 경로: {engine_path}")

            # 파일 크기 확인
            if engine_path.exists():
                size_mb = engine_path.stat().st_size / (1024 * 1024)
                print(f"   - 파일 크기: {size_mb:.2f} MB")

            return True
        else:
            print(f"❌ TensorRT 엔진 빌드 실패")
            return False

    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "="*80)
    print("YOLO TensorRT 엔진 재빌드 (Jetson 최적화)")
    print("="*80)
    print("\n현재 Jetson GPU에서 최적화된 TensorRT 엔진을 새로 빌드합니다.")
    print("이렇게 하면 다른 GPU에서 빌드된 엔진보다 훨씬 빠른 성능을 얻을 수 있습니다.")

    results = []

    # 1. 차량 검출 모델
    print("\n\n" + "#"*80)
    print("# 1/2: 차량 검출 모델 (Vehicle Detection)")
    print("#"*80)

    success = export_yolo_to_tensorrt(
        model_path="emb/ai/v3/checkpoints/car_detect/yolov8n.pt",
        output_name="차량 검출 (Vehicle Detection)"
    )
    results.append(("차량 검출", success))

    # 2. 횡단보도/정지선 검출 모델
    print("\n\n" + "#"*80)
    print("# 2/2: 횡단보도/정지선 검출 모델 (Crosswalk/Stopline Detection)")
    print("#"*80)

    success = export_yolo_to_tensorrt(
        model_path="emb/ai/v3/checkpoints/yolo_crosswalk/yolov8n_crosswalk_stopline.pt",
        output_name="횡단보도/정지선 검출 (Crosswalk/Stopline Detection)"
    )
    results.append(("횡단보도/정지선 검출", success))

    # 최종 요약
    print("\n\n" + "="*80)
    print("빌드 결과 요약")
    print("="*80)

    for name, success in results:
        status = "✅ 성공" if success else "❌ 실패"
        print(f"{name:<30} {status}")

    all_success = all(s for _, s in results)

    if all_success:
        print("\n🎉 모든 모델의 TensorRT 엔진 빌드가 완료되었습니다!")
        print("\n다음 단계:")
        print("  1. model_config_optimized.yaml을 TensorRT 엔진 경로로 업데이트")
        print("  2. 전체 파이프라인 벤치마크 실행")
        print("  3. FPS 향상 확인 (예상: 7+ FPS)")
    else:
        print("\n⚠️  일부 모델 빌드에 실패했습니다. 로그를 확인하세요.")

    print("\n")
