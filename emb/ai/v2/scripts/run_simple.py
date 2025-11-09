"""
Road-Cop Pipeline 간단 실행 스크립트
단순히 test_data를 처리하는 스크립트
"""
import sys
from pathlib import Path

# 프로젝트 루트 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def main():
    print("\n🚗 Road-Cop Pipeline 간단 실행")
    print("=" * 70)
    
    # 기본 경로
    test_data = "test_data"
    output = "test_outputs"
    
    # 인자가 있으면 사용
    if len(sys.argv) > 1:
        test_data = sys.argv[1]
    if len(sys.argv) > 2:
        output = sys.argv[2]
    
    print(f"Test data: {test_data}")
    print(f"Output: {output}")
    print()
    
    # test_pipeline 모듈 import
    try:
        from scripts.test_pipeline import test_pipeline_with_images
        
        # 실행
        test_pipeline_with_images(
            image_dir=test_data,
            output_dir=output,
            save_visualization=True
        )
    except ImportError as e:
        print(f"❌ Import 오류: {e}")
        print("\n대신 직접 실행해주세요:")
        print(f"  python scripts/test_pipeline.py --image-dir {test_data} --output-dir {output}")


if __name__ == "__main__":
    main()