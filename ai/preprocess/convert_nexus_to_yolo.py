import os
import json
import shutil
from pathlib import Path

# --------------------
# 기본 경로 설정
# --------------------
IMAGE_ROOT = Path(r"D:\yolo_data\image_folder")  # 원본 이미지 폴더
JSON_FILES = [
    Path(r"D:\yolo_data\63.json"),
    Path(r"D:\yolo_data\83.json"),
    Path(r"D:\yolo_data\100.json"),
]

OUT_ROOT = Path(r"D:\yolo_data")
DATASETS = {
    "crosswalk": {"category_name": "crosswalk"},  # YOLO class 0
    "stopline": {"category_name": "stopline"},    # YOLO class 0
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


# --------------------
# 유틸 함수들
# --------------------
def index_images(image_root: Path):
    """
    image_folder 안의 모든 이미지 파일을 파일명 기준으로 매핑.
    - key: 파일명 (예: 'xxx_bev.jpg')
    - value: 전체 경로 Path 객체
    """
    mapping = {}
    for p in image_root.rglob("*"):
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS:
            mapping[p.name] = p
    return mapping


def coco_bbox_to_yolo(bbox, img_w, img_h):
    """
    COCO bbox -> YOLO 형식으로 변환
    COCO: [x_min, y_min, width, height] (절대 좌표)
    YOLO: [x_center/img_w, y_center/img_h, width/img_w, height/img_h]
    """
    x, y, w, h = bbox
    x_center = x + w / 2.0
    y_center = y + h / 2.0

    return (
        x_center / img_w,
        y_center / img_h,
        w / img_w,
        h / img_h,
    )


def ensure_dirs():
    """crosswalk/stopline 각각 images/labels 폴더 생성"""
    for ds_name in DATASETS.keys():
        (OUT_ROOT / ds_name / "images").mkdir(parents=True, exist_ok=True)
        (OUT_ROOT / ds_name / "labels").mkdir(parents=True, exist_ok=True)


# --------------------
# 메인 로직
# --------------------
def main():
    # 1) 이미지 인덱싱 (파일명 -> 경로)
    print("[INFO] 이미지 인덱싱 중...")
    image_index = index_images(IMAGE_ROOT)
    print(f"[INFO] 발견한 이미지 개수: {len(image_index)}")

    # 2) 출력 폴더 준비
    ensure_dirs()

    # crosswalk / stopline 각각 새 이름을 위한 카운터
    counters = {ds_name: 0 for ds_name in DATASETS.keys()}

    # 통계
    stats = {ds_name: 0 for ds_name in DATASETS.keys()}
    missing_images = []

    # 3) JSON 파일들 순회
    for json_path in JSON_FILES:
        print(f"[INFO] JSON 로드: {json_path}")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 카테고리 이름 -> id 매핑
        categories = data.get("categories", [])
        cat_name_to_id = {c["name"]: c["id"] for c in categories}

        # 이미지 정보 매핑: image_id -> (file_name, width, height)
        images_info = {}
        for img in data.get("images", []):
            images_info[img["id"]] = {
                "file_name": img["file_name"],
                "width": img["width"],
                "height": img["height"],
            }

        # 이미지별 annotation 모으기
        anns_by_image = {}
        for ann in data.get("annotations", []):
            img_id = ann["image_id"]
            anns_by_image.setdefault(img_id, []).append(ann)

        # --------------------
        # 각 dataset(crosswalk/stopline)별로 처리
        # --------------------
        for ds_name, cfg in DATASETS.items():
            cat_name = cfg["category_name"]
            if cat_name not in cat_name_to_id:
                print(f"[WARN] {json_path} 안에 '{cat_name}' 카테고리가 없음. 건너뜀.")
                continue

            target_cat_id = cat_name_to_id[cat_name]

            for img_id, img_info in images_info.items():
                # 해당 이미지에 이 카테고리 annotation이 있는지 확인
                anns = anns_by_image.get(img_id, [])
                target_anns = [a for a in anns if a["category_id"] == target_cat_id]
                if not target_anns:
                    continue  # 이 이미지에는 해당 클래스 없음

                file_name = img_info["file_name"]
                img_w = img_info["width"]
                img_h = img_info["height"]

                # 원본 이미지 경로 찾기
                src_path = image_index.get(file_name)
                if src_path is None:
                    # 혹시 파일명이 약간 다르면 여기서 로깅해서 확인 가능
                    missing_images.append(file_name)
                    continue

                # 새 파일명 (영어/숫자만) - 예: crosswalk_000001.jpg
                counters[ds_name] += 1
                new_base = f"{ds_name}_{counters[ds_name]:06d}"
                ext = src_path.suffix.lower()
                new_img_name = new_base + ext
                new_label_name = new_base + ".txt"

                out_img_path = OUT_ROOT / ds_name / "images" / new_img_name
                out_label_path = OUT_ROOT / ds_name / "labels" / new_label_name

                # 이미지 복사
                shutil.copy2(src_path, out_img_path)

                # 라벨 txt 작성 (YOLO 포맷, class_id는 0 고정)
                lines = []
                for ann in target_anns:
                    bbox = ann["bbox"]  # [x, y, w, h] in pixels
                    x_c, y_c, w_n, h_n = coco_bbox_to_yolo(bbox, img_w, img_h)
                    line = f"0 {x_c:.6f} {y_c:.6f} {w_n:.6f} {h_n:.6f}"
                    lines.append(line)

                with open(out_label_path, "w", encoding="utf-8") as lf:
                    lf.write("\n"+ "\n".join(lines) if False else "\n".join(lines))

                stats[ds_name] += 1

    # --------------------
    # 요약 출력
    # --------------------
    print("\n[DONE] 변환 완료!")
    for ds_name in DATASETS.keys():
        img_dir = OUT_ROOT / ds_name / "images"
        lbl_dir = OUT_ROOT / ds_name / "labels"
        num_imgs = len(list(img_dir.glob("*")))
        num_lbls = len(list(lbl_dir.glob("*")))
        print(f" - {ds_name}: images={num_imgs}, labels={num_lbls}")

    if missing_images:
        print("\n[WARN] JSON에는 있지만 image_folder에서 찾지 못한 파일들 (일부만 출력):")
        for fn in sorted(set(missing_images))[:20]:
            print("   ", fn)
        print("  -> 파일명이 실제 폴더와 다른 경우가 있는지 확인 필요.")


if __name__ == "__main__":
    main()
