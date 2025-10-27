"""
AIHub 비정상 주행 데이터셋을 YOLO 형식으로 변환하는 스크립트
AIHub label의 json 파일은 YOLO에 호환되지 않음. 
"""
import json
import os
from pathlib import Path
from typing import Dict, List, Tuple
import shutil
from tqdm import tqdm


class AIHubToYOLOConverter:
    """AIHub JSON 레이블을 YOLO 형식으로 변환"""

    def __init__(self, data_root: str, output_root: str):
        self.data_root = Path(data_root)
        self.output_root = Path(output_root)

        # YOLO 클래스 매핑 (비정상 주행 유형별 분류)
        # 0: 정상, 1-7: 비정상 주행 타입
        self.driving_type_map = {
            "정상": 0,
            "방향지시등 불이행": 1,           # Type1
            "실선구간 차선변경": 2,            # Type2
            "동시 차로변경": 3,                # Type3
            "차선끼어들기": 4,                 # Type4
            "2개차로 연속변경": 5,             # Type5
            "정체구간 차선변경": 6,            # Type6
            "안전거리 미확보 차선변경": 7,     # Type7
            # Fallback - JSON에 "비정상"으로만 되어있는 경우
            "비정상": 8
        }

        # 차량 카테고리 매핑 (현재 사용 안 함, 추후 확장 가능)
        self.category_map = {
            "승용차": 0,
            "SUV": 1,
            "승합차": 2,
            "화물차": 3,
            "특수차": 4,
            "이륜차": 5
        }

    def convert_bbox_to_yolo(self, bbox: List[int], img_width: int, img_height: int) -> Tuple[float, float, float, float]:
        """
        AIHub bbox [x, y, w, h] -> YOLO format [x_center, y_center, width, height] (normalized)
        """
        x, y, w, h = bbox
        x_center = (x + w / 2) / img_width
        y_center = (y + h / 2) / img_height
        width = w / img_width
        height = h / img_height
        return x_center, y_center, width, height

    def parse_label_file(self, label_path: Path) -> Dict:
        """JSON 레이블 파일 파싱"""
        with open(label_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def convert_single_file(self, label_path: Path, image_path: Path, output_dir: Path) -> bool:
        """단일 레이블 파일 변환"""
        try:
            label_data = self.parse_label_file(label_path)

            # 이미지 정보
            img_width = label_data['imageInfo']['width']
            img_height = label_data['imageInfo']['height']

            # YOLO 레이블 생성
            yolo_labels = []

            for obj in label_data.get('annotation', []):
                # DrivingType이 비정상인 것만 학습 (또는 전체)
                driving_type = obj.get('DrivingType', '정상')
                category = obj.get('category', '승용차')
                bbox = obj.get('bbox', [])

                if len(bbox) != 4:
                    continue

                # 클래스 ID (비정상 주행 여부를 클래스로 사용)
                class_id = self.driving_type_map.get(driving_type, 0)

                # YOLO 형식으로 변환
                x_center, y_center, width, height = self.convert_bbox_to_yolo(
                    bbox, img_width, img_height
                )

                yolo_labels.append(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}")

            # YOLO 레이블 파일 저장
            if yolo_labels:
                label_output_path = output_dir / 'labels' / f"{image_path.stem}.txt"
                label_output_path.parent.mkdir(parents=True, exist_ok=True)

                with open(label_output_path, 'w') as f:
                    f.write('\n'.join(yolo_labels))

                # 이미지 복사
                image_output_path = output_dir / 'images' / image_path.name
                image_output_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(image_path, image_output_path)

                return True

            return False

        except Exception as e:
            print(f"Error processing {label_path}: {e}")
            return False

    def convert_dataset(self, split: str = 'train'):
        """전체 데이터셋 변환"""
        data_dir = self.data_root / 'data'
        label_dir = self.data_root / 'label'
        output_dir = self.output_root / split

        print(f"\n{split} 데이터셋 변환 시작...")
        print(f"데이터 경로: {data_dir}")
        print(f"레이블 경로: {label_dir}")
        print(f"출력 경로: {output_dir}")

        # 모든 레이블 파일 찾기
        label_files = list(label_dir.rglob("*.json"))
        print(f"총 {len(label_files)}개의 레이블 파일 발견")

        success_count = 0

        for label_path in tqdm(label_files, desc=f"Converting {split}"):
            # 대응되는 이미지 파일 찾기
            relative_path = label_path.relative_to(label_dir)
            image_name = label_path.stem + '.png'  # 또는 .jpg

            # 이미지 경로 구성 (동일한 폴더 구조 유지)
            image_path = data_dir / relative_path.parent / image_name

            if not image_path.exists():
                # .jpg도 시도
                image_path = data_dir / relative_path.parent / (label_path.stem + '.jpg')

            if image_path.exists():
                if self.convert_single_file(label_path, image_path, output_dir):
                    success_count += 1

        print(f"\n변환 완료: {success_count}/{len(label_files)} 파일")
        print(f"출력 위치: {output_dir}")

        return success_count


def create_yolo_yaml(output_root: Path, dataset_name: str = "abnormal_driving"):
    """YOLO 학습용 YAML 파일 생성"""
    yaml_content = f"""# Abnormal Driving Detection Dataset
path: {output_root.absolute()}
train: train/images
val: valid/images

# Classes (비정상 주행 유형별 분류)
# 총 9개 클래스: 정상(0) + 비정상 7가지 타입(1-7) + 기타 비정상(8)
names:
  0: normal
  1: no_turn_signal               # 방향지시등 불이행
  2: solid_lane_change            # 실선구간 차선변경
  3: simultaneous_lane_change     # 동시 차로변경
  4: lane_cutting                 # 차선끼어들기
  5: double_lane_change           # 2개차로 연속변경
  6: congestion_lane_change       # 정체구간 차선변경
  7: unsafe_distance_change       # 안전거리 미확보 차선변경
  8: abnormal_other               # 기타 비정상
"""

    yaml_path = output_root / f"{dataset_name}.yaml"
    with open(yaml_path, 'w', encoding='utf-8') as f:
        f.write(yaml_content)

    print(f"\nYAML 설정 파일 생성: {yaml_path}")
    return yaml_path


if __name__ == "__main__":
    # 데이터 경로 설정
    TRAIN_DATA_ROOT = r"D:\aihub_download\splitted_data\test"
    VALID_DATA_ROOT = r"D:\aihub_download\splitted_data\valid"
    OUTPUT_ROOT = r"D:\aihub_download\yolo_format"

    # 변환기 생성 및 실행
    print("=" * 50)
    print("AIHub to YOLO Dataset Converter")
    print("=" * 50)

    # Train 데이터셋 변환
    train_converter = AIHubToYOLOConverter(TRAIN_DATA_ROOT, OUTPUT_ROOT)
    train_converter.convert_dataset('train')

    # Valid 데이터셋 변환
    valid_converter = AIHubToYOLOConverter(VALID_DATA_ROOT, OUTPUT_ROOT)
    valid_converter.convert_dataset('valid')

    # YAML 파일 생성
    yaml_path = create_yolo_yaml(Path(OUTPUT_ROOT))

    print("\n" + "=" * 50)
    print("변환 완료!")
    print(f"YAML 파일: {yaml_path}")
    print("=" * 50)
