import os
import json
import shutil
import random
from pathlib import Path

# --------------------
# 기본 경로 설정
# --------------------
IMAGE_ROOT = Path(r"D:\yolo_data\real_ccar")  # 원본 이미지 전체 폴더
JSON_FILE = Path(r"C:\Users\SSAFY\Downloads\real_car.json")  # COCO 형식 라벨 파일

# crosswalk / stopline 출력 경로 (train만 사용)
CROSSWALK_TRAIN_ROOT = Path(r"D:\yolo_data\crosswalk_split\train")
STOPLINE_TRAIN_ROOT = Path(r"D:\yolo_data\stopline_split\train")

# car 출력 경로 (train / valid 9:1 split)
CAR_SPLIT_ROOT = Path(r"D:\yolo_data\car_split")

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


# --------------------
# 유틸 함수들
# --------------------
def index_images(image_root: Path):
    """
    image_root 안의 모든 이미지 파일을 파일명 기준으로 매핑.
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
    """
    필요한 출력 폴더들 생성
    (기존 파일이 있으면 그대로 두고, 없으면 새로 만든다)
    """
    # crosswalk / stopline (train만)
    (CROSSWALK_TRAIN_ROOT / "images").mkdir(parents=True, exist_ok=True)
    (CROSSWALK_TRAIN_ROOT / "labels").mkdir(parents=True, exist_ok=True)

    (STOPLINE_TRAIN_ROOT / "images").mkdir(parents=True, exist_ok=True)
    (STOPLINE_TRAIN_ROOT / "labels").mkdir(parents=True, exist_ok=True)

    # car (train / valid)
    for split in ["train", "valid"]:
        (CAR_SPLIT_ROOT / split / "images").mkdir(parents=True, exist_ok=True)
        (CAR_SPLIT_ROOT / split / "labels").mkdir(parents=True, exist_ok=True)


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

    # 통계
    stats_crosswalk = 0
    stats_stopline = 0
    missing_images = set()

    # 3) JSON 로드
    print(f"[INFO] JSON 로드: {JSON_FILE}")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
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
    # 4) crosswalk / stopline 처리 (각각 단일 클래스 YOLO, train만)
    # --------------------
    crosswalk_counter = 0
    stopline_counter = 0

    # crosswalk 처리
    if "crosswalk" in cat_name_to_id:
        crosswalk_cat_id = cat_name_to_id["crosswalk"]
        print("[INFO] crosswalk 변환 시작...")
        for img_id, img_info in images_info.items():
            anns = anns_by_image.get(img_id, [])
            target_anns = [a for a in anns if a["category_id"] == crosswalk_cat_id]
            if not target_anns:
                continue

            file_name = img_info["file_name"]
            img_w = img_info["width"]
            img_h = img_info["height"]

            src_path = image_index.get(file_name)
            if src_path is None:
                missing_images.add(file_name)
                continue

            crosswalk_counter += 1
            new_base = f"crosswalk_{crosswalk_counter:06d}"
            ext = src_path.suffix.lower()
            new_img_name = new_base + ext
            new_label_name = new_base + ".txt"

            out_img_path = CROSSWALK_TRAIN_ROOT / "images" / new_img_name
            out_label_path = CROSSWALK_TRAIN_ROOT / "labels" / new_label_name

            shutil.copy2(src_path, out_img_path)

            lines = []
            for ann in target_anns:
                bbox = ann["bbox"]
                x_c, y_c, w_n, h_n = coco_bbox_to_yolo(bbox, img_w, img_h)
                # 단일 클래스이므로 class_id = 0
                line = f"0 {x_c:.6f} {y_c:.6f} {w_n:.6f} {h_n:.6f}"
                lines.append(line)

            with open(out_label_path, "w", encoding="utf-8") as lf:
                lf.write("\n".join(lines))

            stats_crosswalk += 1
    else:
        print("[WARN] 'crosswalk' 카테고리가 JSON에 없습니다.")

    # stopline 처리
    if "stopline" in cat_name_to_id:
        stopline_cat_id = cat_name_to_id["stopline"]
        print("[INFO] stopline 변환 시작...")
        for img_id, img_info in images_info.items():
            anns = anns_by_image.get(img_id, [])
            target_anns = [a for a in anns if a["category_id"] == stopline_cat_id]
            if not target_anns:
                continue

            file_name = img_info["file_name"]
            img_w = img_info["width"]
            img_h = img_info["height"]

            src_path = image_index.get(file_name)
            if src_path is None:
                missing_images.add(file_name)
                continue

            stopline_counter += 1
            new_base = f"stopline_{stopline_counter:06d}"
            ext = src_path.suffix.lower()
            new_img_name = new_base + ext
            new_label_name = new_base + ".txt"

            out_img_path = STOPLINE_TRAIN_ROOT / "images" / new_img_name
            out_label_path = STOPLINE_TRAIN_ROOT / "labels" / new_label_name

            shutil.copy2(src_path, out_img_path)

            lines = []
            for ann in target_anns:
                bbox = ann["bbox"]
                x_c, y_c, w_n, h_n = coco_bbox_to_yolo(bbox, img_w, img_h)
                # 단일 클래스이므로 class_id = 0
                line = f"0 {x_c:.6f} {y_c:.6f} {w_n:.6f} {h_n:.6f}"
                lines.append(line)

            with open(out_label_path, "w", encoding="utf-8") as lf:
                lf.write("\n".join(lines))

            stats_stopline += 1
    else:
        print("[WARN] 'stopline' 카테고리가 JSON에 없습니다.")

    # --------------------
    # 5) car 처리 + 9:1 train/valid split
    # --------------------
    car_entries = []

    if "car" in cat_name_to_id:
        car_cat_id = cat_name_to_id["car"]
        print("[INFO] car 데이터 수집 중...")
        for img_id, img_info in images_info.items():
            anns = anns_by_image.get(img_id, [])
            target_anns = [a for a in anns if a["category_id"] == car_cat_id]
            if not target_anns:
                continue

            file_name = img_info["file_name"]
            img_w = img_info["width"]
            img_h = img_info["height"]

            src_path = image_index.get(file_name)
            if src_path is None:
                missing_images.add(file_name)
                continue

            car_entries.append({
                "src_path": src_path,
                "img_w": img_w,
                "img_h": img_h,
                "anns": target_anns,
            })
    else:
        print("[WARN] 'car' 카테고리가 JSON에 없습니다.")

    # car 데이터가 있다면 split 진행
    random.seed(42)
    total_car = len(car_entries)
    print(f"[INFO] car 이미지 개수: {total_car}")

    if total_car > 0:
        random.shuffle(car_entries)
        num_train = int(total_car * 0.9)
        if num_train == 0 and total_car > 1:
            num_train = total_car - 1  # 최소 1장은 valid로 보내기

        car_counter = 0
        for idx, entry in enumerate(car_entries):
            split = "train" if idx < num_train else "valid"

            src_path = entry["src_path"]
            img_w = entry["img_w"]
            img_h = entry["img_h"]
            anns = entry["anns"]

            car_counter += 1
            new_base = f"car_{car_counter:06d}"
            ext = src_path.suffix.lower()
            new_img_name = new_base + ext
            new_label_name = new_base + ".txt"

            out_img_path = CAR_SPLIT_ROOT / split / "images" / new_img_name
            out_label_path = CAR_SPLIT_ROOT / split / "labels" / new_label_name

            shutil.copy2(src_path, out_img_path)

            lines = []
            for ann in anns:
                bbox = ann["bbox"]
                x_c, y_c, w_n, h_n = coco_bbox_to_yolo(bbox, img_w, img_h)
                # 단일 클래스이므로 class_id = 0
                line = f"0 {x_c:.6f} {y_c:.6f} {w_n:.6f} {h_n:.6f}"
                lines.append(line)

            with open(out_label_path, "w", encoding="utf-8") as lf:
                lf.write("\n".join(lines))

        print(f"[DONE] car split 완료: train={num_train}, valid={total_car - num_train}")

    # --------------------
    # 6) 요약 출력
    # --------------------
    print("\n[DONE] 전체 변환 완료!")
    print(f" - crosswalk train 이미지 수: {stats_crosswalk}")
    print(f" - stopline train 이미지 수: {stats_stopline}")

    # 실제 폴더 안 파일 개수도 같이 확인
    cw_img_n = len(list((CROSSWALK_TRAIN_ROOT / 'images').glob("*")))
    cw_lbl_n = len(list((CROSSWALK_TRAIN_ROOT / 'labels').glob("*")))
    sp_img_n = len(list((STOPLINE_TRAIN_ROOT / 'images').glob("*")))
    sp_lbl_n = len(list((STOPLINE_TRAIN_ROOT / 'labels').glob("*")))

    print(f"   crosswalk_split/train: images={cw_img_n}, labels={cw_lbl_n}")
    print(f"   stopline_split/train:  images={sp_img_n}, labels={sp_lbl_n}")

    train_img_n = len(list((CAR_SPLIT_ROOT / 'train' / 'images').glob("*")))
    train_lbl_n = len(list((CAR_SPLIT_ROOT / 'train' / 'labels').glob("*")))
    valid_img_n = len(list((CAR_SPLIT_ROOT / 'valid' / 'images').glob("*")))
    valid_lbl_n = len(list((CAR_SPLIT_ROOT / 'valid' / 'labels').glob("*")))

    print(f"   car_split/train: images={train_img_n}, labels={train_lbl_n}")
    print(f"   car_split/valid: images={valid_img_n}, labels={valid_lbl_n}")

    if missing_images:
        print("\n[WARN] JSON에는 있지만 IMAGE_ROOT에서 찾지 못한 파일들 (일부만 출력):")
        for fn in sorted(missing_images)[:20]:
            print("   ", fn)
        print("  -> 파일명이 실제 폴더와 다른 경우가 있는지 확인 필요.")


if __name__ == "__main__":
    main()
