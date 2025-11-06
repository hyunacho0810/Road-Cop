#!/usr/bin/env python3
"""
RealVNC 환경에서 OpenCV 디스플레이 테스트
"""
import cv2
import numpy as np
import os

print("=" * 60)
print("OpenCV 디스플레이 테스트")
print("=" * 60)

# 환경 정보
print(f"\n환경변수:")
print(f"  DISPLAY: {os.environ.get('DISPLAY', '(없음)')}")
print(f"  OpenCV 버전: {cv2.__version__}")
print(f"  OpenCV 빌드 정보:")
print(f"    - GUI: {cv2.getBuildInformation()}")

# 간단한 테스트 이미지 생성
print("\n테스트 이미지 생성 중...")
test_img = np.zeros((480, 640, 3), dtype=np.uint8)
cv2.putText(test_img, "RealVNC Display Test", (100, 240),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

# 디스플레이 시도
print("cv2.imshow() 시도 중...")
try:
    cv2.imshow('Test Window', test_img)
    print("✅ 윈도우 생성 성공!")
    print("\n지시사항:")
    print("  1. RealVNC 화면에서 'Test Window'가 보이는지 확인하세요")
    print("  2. 아무 키나 누르면 종료됩니다")
    print("  3. 5초 후 자동 종료됩니다")

    key = cv2.waitKey(5000)
    print(f"\n눌린 키: {key}")
    cv2.destroyAllWindows()
    print("✅ 테스트 완료 - 디스플레이 정상 작동!")

except cv2.error as e:
    print(f"\n❌ OpenCV 에러: {e}")
    print("\n해결 방법:")
    print("  1. export DISPLAY=:0")
    print("  2. export OPENCV_VIDEOIO_PRIORITY_MSMF=0")
    print("  3. 다시 실행해보세요")
except Exception as e:
    print(f"\n❌ 예외 발생: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
