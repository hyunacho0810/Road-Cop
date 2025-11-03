from video_frames import iter_video_frames

video_path = "/home/roadcop/workspace/roadcop/emb/tests/fixtures/sample.mp4"  # 네 영상 경로로 수정
count = 0

for idx, ts, frame in iter_video_frames(video_path):
    print(f"frame {idx} | timestamp={ts} | shape={frame.shape}")
    count += 1

print("total frames:", count)
