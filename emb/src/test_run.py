from pathlib import Path
from video_frames import iter_video_frames

# 소스 선택: "test" | "csi" | 파일경로 | 0(웹캠)
# 1) 저장해둔 파일
# src = "test"  # "./test_cam.mp4" 사용
# 2) 실시간 카메라로 테스트하려면 아래로 바꾸기
src = "csi"

out_dir = Path("./frames_out")
save_every = 10  # 10프레임마다 한 장 저장

count = 0
for idx, ts, frame in iter_video_frames(src, target_fps=15, max_frames=180):
    print(f"frame {idx} | ts(ms)={ts} | shape={frame.shape}")
    if idx % save_every == 0:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"frame_{idx:05d}.jpg").write_bytes(
            # OpenCV imwrite보다 의존성 적게 파일 저장
            # 필요하면 cv2.imwrite로 바꿔도 됨
            __import__("cv2").imencode(".jpg", frame)[1].tobytes()
        )
    count += 1

print("total frames:", count)
