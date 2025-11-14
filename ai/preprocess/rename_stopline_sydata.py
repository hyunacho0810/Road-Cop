import os
import shutil
from pathlib import Path

# ---------------------------
# 기존 stopline 마지막 번호
# ---------------------------
START_INDEX = 475   # stopline_000474 다음 번호

# ---------------------------
# 경로 설정
# ---------------------------
BASE = Path(r"D:\yolo_data\stopline")

SRC_IMG = BASE / "syimages"
SRC_LBL = BASE / "sylabels"

DST_IMG = BASE / "images"
DST_LBL = BASE / "labels"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def main():
    global START_INDEX

    # syimages 목록만 가져오기 (한국어 이름 포함)
    img_files = sorted([p for p in SRC_IMG.iterdir() if p.suffix.lower() in IMAGE_EXTS])

    if not img_files:
        print("[ERROR] syimages 폴더에 이미지 없음")
        return

    print(f"[INFO] 총 {len(img_files)}개의 이미지 발견")

    for img_path in img_files:
        stem = img_path.stem
        # 라벨 파일
        label_path = SRC_LBL / f"{stem}.txt"

        if not label_path.exists():
            print(f"[WARN] 라벨 없음 → 건너뜀: {label_path.name}")
            continue

        # 새 이름 생성
        new_name = f"stopline_{START_INDEX:06d}"
        new_img_name = new_name + img_path.suffix.lower()
        new_lbl_name = new_name + ".txt"

        # 목적지 경로
        dst_img_path = DST_IMG / new_img_name
        dst_lbl_path = DST_LBL / new_lbl_name

        # 복사
        shutil.copy2(img_path, dst_img_path)
        shutil.copy2(label_path, dst_lbl_path)

        print(f"[OK] {img_path.name} → {new_img_name}")

        START_INDEX += 1

    print("\n[DONE] syimages → stopline/images 로 변환 완료")


if __name__ == "__main__":
    main()
