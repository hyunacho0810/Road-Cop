#!/usr/bin/env python3
"""
HlsCapture 클래스 테스트
실제 HLS 스트림을 HlsCapture로 읽어서 동작 확인
"""
import sys
import time
from pathlib import Path

# 프로젝트 루트 추가
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from emb.src.camera.hls_capture import HlsCapture


def test_hls_capture():
    url = "https://its.jinju.go.kr/its/cctv/1000001200.stream/playlist.m3u8"

    print("=" * 60)
    print("🧪 HlsCapture 클래스 테스트")
    print("=" * 60)
    print(f"URL: {url}\n")

    # HlsCapture 생성
    capture = HlsCapture(url=url, buffer_size=1)

    try:
        # 열기
        print("🔌 스트림 열기 시도...")
        capture.open()

        # 스트림 정보 출력
        info = capture.get_stream_info()
        print(f"\n📊 스트림 정보:")
        print(f"   해상도: {info['width']}x{info['height']}")
        print(f"   FPS: {info['fps']:.2f}")
        print(f"   URL: {info['url']}\n")

        # 프레임 읽기 테스트
        print("📹 프레임 읽기 테스트 (최대 10초 또는 50프레임)...")

        start_time = time.time()
        frame_count = 0
        success_count = 0

        while time.time() - start_time < 10 and frame_count < 50:
            ret, frame = capture.read()
            frame_count += 1

            if ret and frame is not None:
                success_count += 1

                if success_count == 1:
                    h, w = frame.shape[:2]
                    print(f"✅ 첫 프레임 수신!")
                    print(f"   실제 해상도: {w}x{h}")
                    print(f"   데이터 타입: {frame.dtype}\n")

            if frame_count % 10 == 0:
                elapsed = time.time() - start_time
                fps = success_count / elapsed if elapsed > 0 else 0
                print(f"[진행] 시도: {frame_count}, 성공: {success_count}, FPS: {fps:.2f}")

            # 약간의 딜레이
            time.sleep(0.05)

        # 결과
        elapsed = time.time() - start_time
        fps = success_count / elapsed if elapsed > 0 else 0

        print("\n" + "=" * 60)
        print("📊 테스트 결과")
        print("=" * 60)
        print(f"소요 시간: {elapsed:.2f}초")
        print(f"읽기 시도: {frame_count}회")
        print(f"성공: {success_count}회")
        print(f"실패: {frame_count - success_count}회")
        print(f"평균 FPS: {fps:.2f}")
        print(f"HlsCapture 내부 카운트: {capture.get_frame_count()}")
        print("=" * 60)

        if success_count > 0:
            print("\n✅ HlsCapture 테스트 성공!")
            return True
        else:
            print("\n❌ HlsCapture 테스트 실패!")
            return False

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        # 닫기
        print("\n🔌 스트림 닫는 중...")
        capture.close()


if __name__ == "__main__":
    try:
        success = test_hls_capture()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  사용자에 의해 중단됨")
        exit(1)
