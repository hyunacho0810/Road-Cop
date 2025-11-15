import shutil
import random
from pathlib import Path

# -----------------------------------
# Settings
# -----------------------------------
YOLO_SOURCE_IMAGES = Path(r"D:\yolo_data\real_road_car\images")
YOLO_SOURCE_LABELS = Path(r"D:\yolo_data\real_road_car\labels")

OUTPUT_ROOT = Path(r"D:\yolo_data\real_road_car_split")
TRAIN_RATIO = 0.8  # 80% train, 20% valid

# -----------------------------------
# Create output directories
# -----------------------------------
for split in ["train", "valid"]:
    (OUTPUT_ROOT / split / "images").mkdir(parents=True, exist_ok=True)
    (OUTPUT_ROOT / split / "labels").mkdir(parents=True, exist_ok=True)

# -----------------------------------
# Collect files
# -----------------------------------
image_files = sorted([p for p in YOLO_SOURCE_IMAGES.glob("*") if p.suffix.lower() in [".jpg", ".jpeg", ".png"]])

print(f"[INFO] Found images: {len(image_files)}")

# random shuffle
random.seed(42)
random.shuffle(image_files)

# split index
num_train = int(len(image_files) * TRAIN_RATIO)

train_files = image_files[:num_train]
valid_files = image_files[num_train:]

# -----------------------------------
# Copy files
# -----------------------------------
def copy_pair(img_path: Path, split: str):
    label_path = YOLO_SOURCE_LABELS / (img_path.stem + ".txt")
    dst_img = OUTPUT_ROOT / split / "images" / img_path.name
    dst_lbl = OUTPUT_ROOT / split / "labels" / (img_path.stem + ".txt")

    shutil.copy2(img_path, dst_img)
    if label_path.exists():
        shutil.copy2(label_path, dst_lbl)

# Train set
print(f"[INFO] Copying train set ({len(train_files)})...")
for img in train_files:
    copy_pair(img, "train")

# Valid set
print(f"[INFO] Copying valid set ({len(valid_files)})...")
for img in valid_files:
    copy_pair(img, "valid")

# -----------------------------------
# Summary
# -----------------------------------
train_img_n = len(list((OUTPUT_ROOT / "train" / "images").glob("*")))
valid_img_n = len(list((OUTPUT_ROOT / "valid" / "images").glob("*")))

print("\n[DONE] Split Completed!")
print(f" - Train images: {train_img_n}")
print(f" - Valid images: {valid_img_n}")
print(f" - Output path: {OUTPUT_ROOT}")
