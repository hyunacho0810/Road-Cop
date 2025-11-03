import time, cv2
from emb.src.camera.csi_capture import CsiConfig, CsiCapture

cfg = CsiConfig(sensor_id=0, width=1280, height=720, fps=15, flip_method=0)
cap = CsiCapture(cfg)
cap.open()

n = 0
t0 = time.time()
while time.time() - t0 < 5.0:
    ok, frame = cap.read()
    if not ok or frame is None:
        continue
    n += 1
t1 = time.time()
cap.close()

fps = n / (t1 - t0)
print(f"Frames in {t1-t0:.2f}s = {n}  → approx FPS = {fps:.2f}")
