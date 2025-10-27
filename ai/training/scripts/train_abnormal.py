"""
비정상 주행 탐지 모델 학습 스크립트 (YOLOv8-s)
WandB 연동 포함
"""
import os
import sys
from pathlib import Path
from datetime import datetime
import yaml

# Ultralytics YOLO
from ultralytics import YOLO
import wandb
import torch


class AbnormalDrivingTrainer:
    """비정상 주행 탐지 모델 학습 클래스"""

    def __init__(
        self,
        data_yaml: str,
        model_size: str = 's',
        project_name: str = 'abnormal-driving-detection',
        experiment_name: str = None,
        use_wandb: bool = True,
        device: str = None
    ):
        self.data_yaml = data_yaml
        self.model_size = model_size
        self.project_name = project_name
        self.experiment_name = experiment_name or f"yolov8{model_size}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.use_wandb = use_wandb

        # 디바이스 설정
        if device is None:
            self.device = 0 if torch.cuda.is_available() else 'cpu'
        else:
            self.device = device

        print(f"사용 디바이스: {self.device}")
        print(f"CUDA 사용 가능: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"GPU: {torch.cuda.get_device_name(0)}")

    def setup_wandb(self, config: dict):
        """WandB 초기화"""
        if self.use_wandb:
            wandb.init(
                project=self.project_name,
                name=self.experiment_name,
                config=config,
                tags=["yolov8", f"yolov8{self.model_size}", "baseline"]
            )
            print(f"WandB 초기화 완료: {self.project_name}/{self.experiment_name}")

    def train(
        self,
        epochs: int = 100,
        imgsz: int = 640,
        batch: int = 16,
        lr0: float = 0.01,
        patience: int = 50,
        augment: bool = True,
        preprocessing_config: dict = None,
        **kwargs
    ):
        """
        모델 학습

        Args:
            epochs: 학습 에포크 수
            imgsz: 입력 이미지 크기
            batch: 배치 크기
            lr0: 초기 학습률
            patience: Early stopping patience
            augment: 데이터 증강 사용 여부
            preprocessing_config: 전처리 설정 (추후 확장용)
            **kwargs: 추가 YOLO 학습 파라미터
        """

        # 학습 설정
        config = {
            'model': f'yolov8{self.model_size}',
            'epochs': epochs,
            'imgsz': imgsz,
            'batch': batch,
            'lr0': lr0,
            'patience': patience,
            'augment': augment,
            'device': self.device,
            'preprocessing': preprocessing_config or 'none',
        }
        config.update(kwargs)

        # WandB 초기화
        self.setup_wandb(config)

        # 모델 로드
        model = YOLO(f'yolov8{self.model_size}.pt')
        print(f"모델 로드 완료: YOLOv8-{self.model_size}")

        # 학습 파라미터 설정
        train_args = {
            'data': self.data_yaml,
            'epochs': epochs,
            'imgsz': imgsz,
            'batch': batch,
            'lr0': lr0,
            'patience': patience,
            'device': self.device,
            'project': f'runs/{self.project_name}',
            'name': self.experiment_name,
            'exist_ok': True,
            'pretrained': True,
            'optimizer': 'AdamW',
            'verbose': True,
            'seed': 42,
            'deterministic': True,
            'single_cls': False,
            'rect': False,
            'cos_lr': True,
            'close_mosaic': 10,
            'amp': True,  # Automatic Mixed Precision
            'fraction': 1.0,
            'profile': False,
            'overlap_mask': True,
            'mask_ratio': 4,
            'dropout': 0.0,
            'val': True,
            'save': True,
            'save_period': -1,
            'cache': False,
            'plots': True,
            'resume': False,
        }

        # 데이터 증강 설정
        if augment:
            train_args.update({
                'hsv_h': 0.015,  # HSV-Hue augmentation
                'hsv_s': 0.7,    # HSV-Saturation augmentation
                'hsv_v': 0.4,    # HSV-Value augmentation
                'degrees': 0.0,  # Rotation
                'translate': 0.1,  # Translation
                'scale': 0.5,    # Scale
                'shear': 0.0,    # Shear
                'perspective': 0.0,  # Perspective
                'flipud': 0.0,   # Vertical flip
                'fliplr': 0.5,   # Horizontal flip
                'mosaic': 1.0,   # Mosaic augmentation
                'mixup': 0.0,    # Mixup augmentation
                'copy_paste': 0.0,  # Copy-paste augmentation
            })
        else:
            # 증강 비활성화
            train_args.update({
                'hsv_h': 0.0,
                'hsv_s': 0.0,
                'hsv_v': 0.0,
                'degrees': 0.0,
                'translate': 0.0,
                'scale': 0.0,
                'shear': 0.0,
                'perspective': 0.0,
                'flipud': 0.0,
                'fliplr': 0.0,
                'mosaic': 0.0,
                'mixup': 0.0,
                'copy_paste': 0.0,
            })

        # 추가 인자 병합
        train_args.update(kwargs)

        print("\n" + "=" * 70)
        print("학습 시작")
        print("=" * 70)
        print(f"데이터: {self.data_yaml}")
        print(f"모델: YOLOv8-{self.model_size}")
        print(f"에포크: {epochs}")
        print(f"배치 크기: {batch}")
        print(f"이미지 크기: {imgsz}")
        print(f"학습률: {lr0}")
        print(f"증강: {augment}")
        print(f"전처리: {preprocessing_config or 'None (Baseline)'}")
        print("=" * 70 + "\n")

        # 학습 실행
        try:
            results = model.train(**train_args)

            print("\n" + "=" * 70)
            print("학습 완료!")
            print("=" * 70)

            # 최고 성능 모델 경로
            best_model_path = Path(model.trainer.save_dir) / 'weights' / 'best.pt'
            last_model_path = Path(model.trainer.save_dir) / 'weights' / 'last.pt'

            print(f"Best 모델: {best_model_path}")
            print(f"Last 모델: {last_model_path}")

            # WandB에 모델 저장
            if self.use_wandb:
                artifact = wandb.Artifact(
                    name=f"model-{self.experiment_name}",
                    type="model",
                    description=f"YOLOv8-{self.model_size} trained on abnormal driving dataset"
                )
                artifact.add_file(str(best_model_path))
                wandb.log_artifact(artifact)
                print("WandB에 모델 업로드 완료")

            # 검증 실행
            print("\n검증 실행 중...")
            metrics = model.val()

            # 메트릭 출력
            print("\n최종 성능:")
            print(f"  mAP50: {metrics.box.map50:.4f}")
            print(f"  mAP50-95: {metrics.box.map:.4f}")
            print(f"  Precision: {metrics.box.mp:.4f}")
            print(f"  Recall: {metrics.box.mr:.4f}")

            if self.use_wandb:
                wandb.log({
                    'final/mAP50': metrics.box.map50,
                    'final/mAP50-95': metrics.box.map,
                    'final/precision': metrics.box.mp,
                    'final/recall': metrics.box.mr,
                })
                wandb.finish()

            return results, metrics

        except Exception as e:
            print(f"\n학습 중 오류 발생: {e}")
            if self.use_wandb:
                wandb.finish(exit_code=1)
            raise


def main():
    """메인 학습 실행 함수"""

    # ============================================
    # 설정
    # ============================================

    # 데이터 경로 (dataset_converter.py 실행 후 생성된 경로)
    DATA_YAML = r"D:\aihub_download\yolo_format\abnormal_driving.yaml"

    # 학습 파라미터
    CONFIG = {
        'model_size': 's',          # YOLOv8-s
        'epochs': 100,              # 에포크
        'batch': 16,                # 배치 크기 (GPU 메모리에 따라 조정)
        'imgsz': 640,               # 이미지 크기
        'lr0': 0.01,                # 초기 학습률
        'patience': 50,             # Early stopping
        'augment': True,            # 데이터 증강 (baseline은 True로 시작)
    }

    # WandB 설정
    USE_WANDB = True
    PROJECT_NAME = 'abnormal-driving-detection'
    EXPERIMENT_NAME = f"baseline_yolov8s_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # 전처리 설정 (현재는 None, 추후 확장)
    PREPROCESSING_CONFIG = None

    # ============================================
    # 학습 실행
    # ============================================

    print("\n" + "=" * 70)
    print("비정상 주행 탐지 모델 학습")
    print("=" * 70)
    print(f"실험명: {EXPERIMENT_NAME}")
    print(f"WandB 프로젝트: {PROJECT_NAME}")
    print("=" * 70 + "\n")

    # 데이터 YAML 파일 존재 확인
    if not Path(DATA_YAML).exists():
        print(f"오류: 데이터 YAML 파일을 찾을 수 없습니다: {DATA_YAML}")
        print("먼저 dataset_converter.py를 실행하여 데이터를 변환하세요.")
        sys.exit(1)

    # Trainer 초기화
    trainer = AbnormalDrivingTrainer(
        data_yaml=DATA_YAML,
        model_size=CONFIG['model_size'],
        project_name=PROJECT_NAME,
        experiment_name=EXPERIMENT_NAME,
        use_wandb=USE_WANDB
    )

    # 학습 실행
    results, metrics = trainer.train(
        epochs=CONFIG['epochs'],
        batch=CONFIG['batch'],
        imgsz=CONFIG['imgsz'],
        lr0=CONFIG['lr0'],
        patience=CONFIG['patience'],
        augment=CONFIG['augment'],
        preprocessing_config=PREPROCESSING_CONFIG
    )

    print("\n모든 작업 완료!")


if __name__ == "__main__":
    main()
