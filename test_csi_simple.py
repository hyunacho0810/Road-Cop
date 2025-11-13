#!/usr/bin/env python3
"""
CSI 카메라 직접 테스트
"""
import cv2

print("=" * 60)
print("CSI 카메라 직접 테스트")
print("=" * 60)

# GStreamer 파이프라인
gst_str = (
    "nvarguscamerasrc sensor-id=0 ! "
    "video/x-raw(memory:NVMM), width=1280, height=720, format=NV12, framerate=15/1 ! "
    "nvvidconv ! video/x-raw, format=BGRx ! "
    "videoconvert ! video/x-raw, format=BGR ! "
    "appsink drop=true sync=false max-buffers=1"
)

print(f"\nGStreamer 파이프라인:")
print(f"{gst_str}")

print("\n카메라 열기 시도...")
cap = cv2.VideoCapture(gst_str, cv2.CAP_GSTREAMER)

if not cap.isOpened():
    print("❌ 카메라 열기 실패!")
    print("\n해결 방법:")
    print("1. 카메라 케이블 재연결")
    print("2. sudo reboot (젯슨 재부팅)")
    print("3. ls /dev/video* 로 디바이스 확인")
    exit(1)

print("✅ 카메라 열기 성공!")

# 프레임 읽기 시도
print("\n프레임 읽기 시도 (10회)...")
for i in range(10):
    ret, frame = cap.read()
    if ret:
        print(f"  [{i+1}/10] ✅ 프레임 읽기 성공 - Shape: {frame.shape}")
    else:
        print(f"  [{i+1}/10] ❌ 프레임 읽기 실패")

cap.release()
print("\n✅ 테스트 완료!")
