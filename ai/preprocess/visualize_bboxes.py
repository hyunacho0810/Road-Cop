import os
import random
from pathlib import Path

import cv2
import numpy as np

# ------------------------------------------------
# 기본 설정
# ------------------------------------------------
ROOT = Path(r"D:\yolo_data")

DATASETS = {
    "crosswalk": {
        "color": (0, 255, 0),   # 초록색
        "name": "crosswalk",
        "num_samples": 20,      # 뒤에서 20개 시각화
    },
    "stopline": {
        "color": (255, 0, 0),   # 파란색
        "name": "stopline",
        "num_samples": 20,
    },
}


def yolo_to_xyxy(norm_box, img_w, img_h):
    x_c, y_c, w, h = norm_box
    x_c *= img_w
    y_c *= img_h
    w *= img_w
    h *= img_h

    x1 = int(x_c - w / 2)
    y1 = int(y_c - h / 2)
    x2 = int(x_c + w / 2)
    y2 = int(y_c + h / 2)

    # 클램프
    x1 = max(0, min(img_w - 1, x1))
    x2 = max(0, min(img_w - 1, x2))
    y1 = max(0, min(img_h - 1, y1))
    y2 = max(0, min(img_h - 1, y2))

    return x1, y1, x2, y2


def visualize_dataset(ds_name, cfg):
    img_dir = ROOT / ds_name / "images"
    lbl_dir = ROOT / ds_name / "labels"
    out_dir = ROOT / ds_name / "vis"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 이미지 리스트 가져오기 (정렬)
    img_paths = sorted([
        p for p in img_dir.glob("*")
        if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".bmp"]
    ])

    if not img_paths:
        print(f"[WARN] {ds_name} 이미지가 없습니다: {img_dir}")
        return

    num_samples = min(cfg["num_samples"], len(img_paths))

    # 마지막 num_samples 개 선택
    samples = img_paths[-num_samples:]

    print(f"[INFO] {ds_name}: 뒤에서 {num_samples}장 시각화 (out: {out_dir})")

    for img_path in samples:
        stem = img_path.stem
        label_path = lbl_dir / f"{stem}.txt"

        if not label_path.exists():
            print(f"[WARN] 라벨 파일 없음: {label_path}")
            continue

        img = cv2.imread(str(img_path))
        if img is None:
            print(f"[WARN] 이미지 로드 실패: {img_path}")
            continue

        h, w = img.shape[:2]

        with open(label_path, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f.readlines() if ln.strip()]

        if not lines:
            print(f"[WARN] 빈 라벨 파일: {label_path}")
            continue

        for line in lines:
            parts = line.split()
            if len(parts) < 5:
                continue

            x_c = float(parts[1])
            y_c = float(parts[2])
            bw = float(parts[3])
            bh = float(parts[4])

            x1, y1, x2, y2 = yolo_to_xyxy((x_c, y_c, bw, bh), w, h)

            color = cfg["color"]
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

            cv2.putText(
                img,
                cfg["name"],
                (x1, max(0, y1 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2,
                lineType=cv2.LINE_AA,
            )

        out_path = out_dir / f"{stem}_vis{img_path.suffix.lower()}"
        cv2.imwrite(str(out_path), img)

    print(f"[DONE] {ds_name} 시각화 완료\n")


def main():
    for ds_name, cfg in DATASETS.items():
        visualize_dataset(ds_name, cfg)


if __name__ == "__main__":
    main()
