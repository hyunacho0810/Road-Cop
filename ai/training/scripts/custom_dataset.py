"""
전처리가 적용된 커스텀 YOLO 데이터셋
On-the-fly 전처리를 위한 데이터 로더
"""
import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Dict
from ultralytics.data import YOLODataset
from preprocessing import PreprocessingPipeline


class PreprocessedYOLODataset(YOLODataset):
    """전처리가 적용된 YOLO 데이터셋"""

    def __init__(self, *args, preprocessing_config: Optional[Dict] = None, **kwargs):
        """
        Args:
            preprocessing_config: 전처리 설정 딕셔너리
            *args, **kwargs: YOLODataset의 기본 인자
        """
        super().__init__(*args, **kwargs)

        # 전처리 파이프라인 초기화
        self.preprocessing_pipeline = None
        if preprocessing_config:
            self.preprocessing_pipeline = PreprocessingPipeline(preprocessing_config)
            print(f"전처리 파이프라인 활성화: {preprocessing_config}")

    def load_image(self, i):
        """
        이미지 로드 시 전처리 적용

        Args:
            i: 이미지 인덱스

        Returns:
            전처리된 이미지 (numpy array)
        """
        # 부모 클래스의 load_image 호출
        image = super().load_image(i)

        # 전처리 적용
        if self.preprocessing_pipeline is not None:
            image = self.preprocessing_pipeline(image)

        return image


def create_preprocessed_dataloaders(
    data_yaml: str,
    preprocessing_config: Optional[Dict] = None,
    batch_size: int = 16,
    imgsz: int = 640,
    **kwargs
):
    """
    전처리가 적용된 데이터로더 생성

    Args:
        data_yaml: YOLO 데이터셋 YAML 파일 경로
        preprocessing_config: 전처리 설정
        batch_size: 배치 크기
        imgsz: 이미지 크기
        **kwargs: 추가 데이터로더 인자

    Returns:
        train_loader, val_loader
    """
    from ultralytics.data.build import build_dataloader
    from ultralytics.utils import RANK

    # 학습 데이터로더
    train_loader = build_dataloader(
        dataset=PreprocessedYOLODataset,
        batch=batch_size,
        img_size=imgsz,
        preprocessing_config=preprocessing_config,
        rank=RANK,
        **kwargs
    )

    # 검증 데이터로더
    val_loader = build_dataloader(
        dataset=PreprocessedYOLODataset,
        batch=batch_size,
        img_size=imgsz,
        preprocessing_config=None,  # 검증 시에는 전처리 미적용
        rank=RANK,
        **kwargs
    )

    return train_loader, val_loader


if __name__ == "__main__":
    # 테스트 코드
    from preprocessing import PreprocessingConfig

    print("커스텀 데이터셋 테스트")
    print("=" * 50)

    # 전처리 설정
    config = PreprocessingConfig.get_config('clahe_only')
    print(f"전처리 설정: {config}")

    # 샘플 데이터셋 생성 (실제 경로로 변경 필요)
    # dataset = PreprocessedYOLODataset(
    #     img_path="path/to/images",
    #     preprocessing_config=config
    # )

    print("\n전처리 파이프라인 초기화 완료")
