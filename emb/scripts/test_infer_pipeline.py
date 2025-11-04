# scripts/test_infer_pipeline.py
import time
from emb.src.camera.csi_capture import CsiConfig, CsiCapture
from emb.ai_models.vehicle_detector import VehicleDetector
from emb.ai_models.lane_detector_laneatt import LaneATTDetector as LaneDetector

def main():
    # 1. 카메라 설정 (15fps)
    cfg = CsiConfig(sensor_id=0, width=1280, height=720, fps=15, flip_method=0)
    cam = CsiCapture(cfg)
    cam.open()

    # 2. 모델 불러오기
    veh_det = VehicleDetector(weights_path="emb/ai_models/weights/yolov8n.pt")
    lane_det = LaneDetector(weights_path="emb/ai_models/weights/laneatt_r34_culane.pt")

    print("[INFO] Models loaded successfully. Starting inference loop...")

    # 3. 테스트 루프 (5초 동안 추론)
    t0 = time.time()
    count = 0
    while time.time() - t0 < 5.0:
        ok, frame = cam.read()
        if not ok:
            print("[WARN] frame read failed.")
            continue

        # 추론 실행
        veh_result = veh_det.detect(frame)
        lane_result = lane_det.detect(frame)

        # 결과 출력(간단한 형태로)
        print(f"[Frame {count}] vehicle={veh_result}, lane={lane_result}")
        count += 1

    cam.close()
    print("[INFO] Test complete.")

if __name__ == "__main__":
    main()
