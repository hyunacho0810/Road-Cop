import os
import json
import shutil
from pathlib import Path

# --------------------
# 기본 경로 설정 (네 상황에 맞게 수정 완료)
# --------------------
IMAGE_ROOT = Path(r"D:\yolo_data\real_car")  # 원본 실제 도로 이미지 폴더
JSON_FILES = [
    Path(r"C:\Users\SSAFY\Downloads\real_car.json")  # COCO 형식 JSON
]

OUT_ROOT = Path(r"D:\yolo_data\real_road_car")  # YOLO 변환 결과 폴더

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}

# YOLO class = car(0)
YOLO_CLASS_ID = 0


# --------------------
# 유틸 함수
# --------------------
def index_images(image_root: Path):
    """image_root 안 모든 이미지 경로를 {파일명: 전체경로} dict로 생성"""
    mapping = {}
    for p in image_root.rglob("*"):
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS:
            mapping[p.name] = p
    return mapping


def coco_bbox_to_yolo(bbox, img_w, img_h):
    """COCO bbox -> YOLO bbox"""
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
    """YOLO images, labels 폴더 생성"""
    (OUT_ROOT / "images").mkdir(parents=True, exist_ok=True)
    (OUT_ROOT / "labels").mkdir(parents=True, exist_ok=True)


# --------------------
# 메인 변환 로직
# --------------------
def main():
    print("[INFO] 이미지 인덱싱 중...")
    image_index = index_images(IMAGE_ROOT)
    print(f"[INFO] 이미지 개수: {len(image_index)}")

    ensure_dirs()

    counter = 0
    missing_images = []

    for json_path in JSON_FILES:
        print(f"[INFO] JSON 로드: {json_path}")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # categories → {id: name}
        categories = {c["id"]: c["name"] for c in data.get("categories", [])}

        # car 카테고리 ID 찾기
        car_cat_ids = [cid for cid, cname in categories.items() if "car" in cname.lower()]
        if not car_cat_ids:
            raise ValueError("JSON 안에 'car' 카테고리를 찾을 수 없습니다.")
        car_cat_id = car_cat_ids[0]
        print(f"[INFO] car 카테고리 ID = {car_cat_id}")

        # 이미지 정보
        images_info = {img["id"]: img for img in data.get("images", [])}

        # annotation을 이미지별로 정리
        anns_by_image = {}
        for ann in data.get("annotations", []):
            anns_by_image.setdefault(ann["image_id"], []).append(ann)

        # 변환 시작
        for img_id, img_info in images_info.items():
            anns = anns_by_image.get(img_id, [])
            car_anns = [a for a in anns if a["category_id"] == car_cat_id]
            if not car_anns:
                continue  # 이 이미지엔 car 없음

            file_name = img_info["file_name"]
            img_w = img_info["width"]
            img_h = img_info["height"]

            src_path = image_index.get(file_name)
            if src_path is None:
                missing_images.append(file_name)
                continue

            # 새 파일명: realcar_000001.jpg
            counter += 1
            base = f"realcar_{counter:06d}"
            ext = src_path.suffix.lower()

            out_img_path = OUT_ROOT / "images" / (base + ext)
            out_label_path = OUT_ROOT / "labels" / (base + ".txt")

            # 이미지 복사
            shutil.copy2(src_path, out_img_path)

            # YOLO 라벨 파일 작성
            lines = []
            for ann in car_anns:
                x_c, y_c, w_n, h_n = coco_bbox_to_yolo(ann["bbox"], img_w, img_h)
                line = f"{YOLO_CLASS_ID} {x_c:.6f} {y_c:.6f} {w_n:.6f} {h_n:.6f}"
                lines.append(line)

            with open(out_label_path, "w", encoding="utf-8") as lf:
                lf.write("\n".join(lines))

    # 요약
    print("\n[DONE] 변환 완료!")
    print(f" - 총 car 포함 이미지 수: {counter}")
    print(f" - 저장 위치: {OUT_ROOT}")

    if missing_images:
        print("\n[WARN] JSON에는 있지만 실제 폴더에 없는 이미지:")
        for fn in sorted(set(missing_images))[:20]:
            print("   ", fn)


if __name__ == "__main__":
    main()
