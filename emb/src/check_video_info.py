import cv2

video_path = "/home/roadcop/workspace/roadcop/emb/tests/fixtures/sample.mp4"  # 네 영상 경로

cap = cv2.VideoCapture(video_path)
print("원본 FPS:", cap.get(cv2.CAP_PROP_FPS))
print("총 프레임 수:", cap.get(cv2.CAP_PROP_FRAME_COUNT))
print("길이(초):", cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS))
cap.release()
