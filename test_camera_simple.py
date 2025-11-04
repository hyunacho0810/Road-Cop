#!/usr/bin/env python3
"""
간단한 CSI 카메라 테스트
"""
import cv2
import time

def test_camera():
    # GStreamer 파이프라인
    pipeline = (
        "nvarguscamerasrc sensor-id=0 ! "
        "video/x-raw(memory:NVMM),width=1280,height=720,framerate=15/1,format=NV12 ! "
        "nvvidconv flip-method=0 ! video/x-raw,format=BGRx ! "
        "videoconvert ! video/x-raw,format=BGR ! "
        "appsink sync=false drop=true max-buffers=1"
    )

    print("카메라 열기 시도...")
    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

    if not cap.isOpened():
        print("❌ 카메라 열기 실패!")
        return

    print("✅ 카메라 열기 성공!")

    # 10프레임 읽기 테스트
    success_count = 0
    for i in range(10):
        ret, frame = cap.read()
        if ret:
            success_count += 1
            print(f"Frame {i+1}: OK - shape={frame.shape}")
        else:
            print(f"Frame {i+1}: FAILED")
        time.sleep(0.1)

    cap.release()
    print(f"\n총 {success_count}/10 프레임 성공")

if __name__ == "__main__":
    test_camera()
