import os
import shutil
import random
from pathlib import Path

# 원본 경로
image_dir = Path(r"D:\aihub_download\lane_data\data")
label_dir = Path(r"D:\aihub_download\lane_data\label")

# 출력 경로
base_output = Path(r"D:\aihub_download\lane_data_splitted")
train_img_dir = base_output / "train" / "images"
train_lbl_dir = base_output / "train" / "labels"
valid_img_dir = base_output / "valid" / "images"
valid_lbl_dir = base_output / "valid" / "labels"

# 폴더 생성
for d in [train_img_dir, train_lbl_dir, valid_img_dir, valid_lbl_dir]:
    d.mkdir(parents=True, exist_ok=True)

# 이미지 목록 불러오기 (확장자 jpg/png 모두 허용)
image_files = [f for f in image_dir.iterdir() if f.suffix.lower() in [".jpg", ".png", ".jpeg"]]

# 섞기
random.seed(42)
random.shuffle(image_files)

# Split 7:3
split_idx = int(len(image_files) * 0.7)
train_files = image_files[:split_idx]
valid_files = image_files[split_idx:]

def copy_pair(image_list, img_dest, lbl_dest):
    for img_path in image_list:
        file_stem = img_path.stem
        label_path = label_dir / f"{file_stem}.json"

        # 이미지 복사
        shutil.copy(img_path, img_dest / img_path.name)

        # 라벨 존재 시 복사
        if label_path.exists():
            shutil.copy(label_path, lbl_dest / label_path.name)

# 복사 수행
copy_pair(train_files, train_img_dir, train_lbl_dir)
copy_pair(valid_files, valid_img_dir, valid_lbl_dir)

print(f"✅ Train: {len(train_files)} images")
print(f"✅ Valid: {len(valid_files)} images")
print("📁 Split complete!")
