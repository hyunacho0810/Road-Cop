#!/usr/bin/env python3
"""
HLS 스트림 연결 테스트
GStreamer 파이프라인으로 HLS 스트림을 받아서 프레임을 읽는지 확인
"""
import cv2
import time

def test_hls_stream():
    url = "https://its.jinju.go.kr/its/cctv/1000001200.stream/playlist.m3u8"

    print("=" * 60)
    print("🧪 HLS 스트림 연결 테스트")
    print("=" * 60)
    print(f"URL: {url}\n")

    # 방법 1: OpenCV 직접 URL 읽기 (FFmpeg 사용)
    print("📡 방법 1: OpenCV VideoCapture 직접 사용")
    print("🔌 스트림 연결 시도 중...")
    cap = cv2.VideoCapture(url)

    if not cap.isOpened():
        print("❌ 스트림 연결 실패!")
        return False

    print("✅ 스트림 연결 성공!\n")

    # 프레임 읽기 테스트 (10초 또는 30프레임)
    print("📹 프레임 읽기 테스트 시작 (최대 10초)...")

    start_time = time.time()
    frame_count = 0
    success_count = 0

    while time.time() - start_time < 10 and frame_count < 30:
        ret, frame = cap.read()
        frame_count += 1

        if ret and frame is not None:
            success_count += 1
            if success_count == 1:
                h, w = frame.shape[:2]
                print(f"✅ 첫 프레임 수신 성공!")
                print(f"   해상도: {w}x{h}")
                print(f"   형식: {frame.dtype}, shape: {frame.shape}\n")

        if frame_count % 5 == 0:
            elapsed = time.time() - start_time
            fps = success_count / elapsed if elapsed > 0 else 0
            print(f"[진행] 시도: {frame_count}, 성공: {success_count}, FPS: {fps:.2f}")

        # 약간의 딜레이
        time.sleep(0.1)

    cap.release()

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
    print("=" * 60)

    if success_count > 0:
        print("\n✅ HLS 스트림 테스트 성공!")
        return True
    else:
        print("\n❌ HLS 스트림 테스트 실패!")
        return False


if __name__ == "__main__":
    try:
        success = test_hls_stream()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  사용자에 의해 중단됨")
        exit(1)
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
