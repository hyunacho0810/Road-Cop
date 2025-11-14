======================================================================
🚗 Road-Cop Pipeline 초기화
======================================================================

[1/8] YOLO 검출기 초기화...
[video_test] ❌ 초기화 실패 -> 차량 모델 파일을 찾을 수 없습니다: checkpoints/car_detect/yolov8n.pt

❌ 서비스 실행 중 오류 발생: 초기화된 카메라 없음
Traceback (most recent call last):
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v3/run_integrated_service.py", line 77, in main
    service.initialize()
  File "/home/roadcop/workspace/S13P31A302/emb/ai/v3/service/integrated_service.py", line 629, in initialize
    raise RuntimeError("초기화된 카메라 없음")
RuntimeError: 초기화된 카메라 없음

🛑 서비스 종료 중...
✅ 서비스 종료 완료

