# emb/src/core/pipeline.py
from __future__ import annotations
import threading, queue, time, cv2
from emb.src.camera.csi_capture import CsiConfig, CsiCapture
from emb.ai_models.vehicle_detector import VehicleDetector
from emb.ai_models.lane_detector_laneatt import LaneATTDetector

class InferencePipeline:
    def __init__(self, cfg: CsiConfig, max_queue: int = 5):
        self.cfg = cfg
        self.cap = CsiCapture(cfg)
        self.q: queue.Queue = queue.Queue(maxsize=max_queue)
        self.stop_flag = threading.Event()

        # 모델 초기화
        print("VehicleDetector initializing...")
        self.veh_model = VehicleDetector("emb/ai_models/weights/yolov8n.pt")
        print("LaneATTDetector initializing...")
        self.lane_model = LaneATTDetector("emb/ai_models/weights/laneatt_r34_culane.pt")

    def capture_loop(self):
        """프레임을 계속 읽어서 큐에 넣는 루프"""
        self.cap.open()
        print("[Capture] started.")
        while not self.stop_flag.is_set():
            ok, frame = self.cap.read()
            if not ok:
                print("[Capture] frame read failed")
                continue

            try:
                self.q.put(frame, timeout=0.2)
            except queue.Full:
                # 큐가 가득차면 오래된 프레임 버림
                _ = self.q.get_nowait()
                self.q.put(frame)

        self.cap.close()
        print("[Capture] stopped.")

    def infer_loop(self):
        """큐에서 프레임을 꺼내 추론 수행"""
        print("[Infer] started.")
        t0, frame_count = time.time(), 0
        while not self.stop_flag.is_set():
            try:
                frame = self.q.get(timeout=0.5)
            except queue.Empty:
                continue

            veh_result = self.veh_model.detect(frame)
            lane_result = self.lane_model.detect(frame)
            frame_count += 1

            # 콘솔에 추론 결과 요약 출력
            print(f"[Infer] frame {frame_count:04d} | "
                  f"vehicles={len(veh_result)} | "
                  f"lanes={len(lane_result.get('lanes', []))}")

            # 프레임 수 30개마다 FPS 찍기
            if frame_count % 30 == 0:
                fps = frame_count / (time.time() - t0)
                print(f"[Metrics] approx FPS={fps:.2f}, queue={self.q.qsize()}")

        print("[Infer] stopped.")

    def run(self):
        print("🚀 Starting InferencePipeline...")
        cap_t = threading.Thread(target=self.capture_loop, daemon=True)
        inf_t = threading.Thread(target=self.infer_loop, daemon=True)
        cap_t.start(); inf_t.start()

        try:
            while True:
                time.sleep(0.2)
        except KeyboardInterrupt:
            print("\n🛑 Stopping...")
            self.stop_flag.set()
            cap_t.join(); inf_t.join()
            print("✅ All threads stopped cleanly.")
