"""
다양한 전처리 기법을 적용하여 자동으로 실험을 수행하고 WandB로 비교
"""
import os
import sys
from pathlib import Path
from datetime import datetime
import argparse

from train_abnormal import AbnormalDrivingTrainer
from preprocessing import PreprocessingConfig


class ExperimentRunner:
    """전처리 실험 자동 실행"""

    def __init__(
        self,
        data_yaml: str,
        project_name: str = 'abnormal-driving-detection',
        use_wandb: bool = True
    ):
        self.data_yaml = data_yaml
        self.project_name = project_name
        self.use_wandb = use_wandb
        self.results = []

    def run_experiment(
        self,
        preset_name: str,
        model_size: str = 's',
        epochs: int = 100,
        batch: int = 16,
        **kwargs
    ):
        """단일 실험 실행"""

        # 실험명 생성
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        experiment_name = f"{preset_name}_yolov8{model_size}_{timestamp}"

        print("\n" + "=" * 80)
        print(f"실험 시작: {experiment_name}")
        print("=" * 80)
        print(f"전처리 프리셋: {preset_name}")

        # 전처리 설정
        preprocessing_config = PreprocessingConfig.get_config(preset_name)
        print(f"전처리 설정: {preprocessing_config}")

        # Trainer 초기화
        trainer = AbnormalDrivingTrainer(
            data_yaml=self.data_yaml,
            model_size=model_size,
            project_name=self.project_name,
            experiment_name=experiment_name,
            use_wandb=self.use_wandb
        )

        # 학습 실행
        try:
            results, metrics = trainer.train(
                epochs=epochs,
                batch=batch,
                preprocessing_config=preprocessing_config,
                **kwargs
            )

            # 결과 저장
            result_summary = {
                'preset': preset_name,
                'experiment_name': experiment_name,
                'mAP50': float(metrics.box.map50),
                'mAP50-95': float(metrics.box.map),
                'precision': float(metrics.box.mp),
                'recall': float(metrics.box.mr),
                'preprocessing_config': preprocessing_config
            }
            self.results.append(result_summary)

            print("\n실험 완료!")
            print(f"  mAP50: {metrics.box.map50:.4f}")
            print(f"  mAP50-95: {metrics.box.map:.4f}")

            return result_summary

        except Exception as e:
            print(f"\n실험 실패: {e}")
            return None

    def run_all_experiments(
        self,
        presets: list = None,
        model_size: str = 's',
        epochs: int = 100,
        batch: int = 16,
        **kwargs
    ):
        """모든 전처리 프리셋에 대해 실험 수행"""

        if presets is None:
            # 기본 실험 세트
            presets = [
                'none',  # Baseline
                'clahe_only',
                'denoise_only',
                'sharpen_only',
                'night_enhancement',
                'rain_fog_enhancement',
                'full_enhancement',
            ]

        print("\n" + "=" * 80)
        print(f"전체 실험 시작 - 총 {len(presets)}개 실험")
        print("=" * 80)
        print(f"실험 목록: {', '.join(presets)}")
        print("=" * 80 + "\n")

        for i, preset in enumerate(presets, 1):
            print(f"\n[{i}/{len(presets)}] {preset} 실험 시작...")

            result = self.run_experiment(
                preset_name=preset,
                model_size=model_size,
                epochs=epochs,
                batch=batch,
                **kwargs
            )

            if result:
                print(f"[{i}/{len(presets)}] {preset} 실험 완료")
            else:
                print(f"[{i}/{len(presets)}] {preset} 실험 실패")

        # 최종 결과 요약
        self.print_summary()

    def print_summary(self):
        """실험 결과 요약 출력"""
        if not self.results:
            print("\n완료된 실험이 없습니다.")
            return

        print("\n" + "=" * 80)
        print("전체 실험 결과 요약")
        print("=" * 80)

        # mAP50 기준 정렬
        sorted_results = sorted(self.results, key=lambda x: x['mAP50'], reverse=True)

        print(f"\n{'순위':<5} {'프리셋':<25} {'mAP50':<10} {'mAP50-95':<10} {'Precision':<10} {'Recall':<10}")
        print("-" * 80)

        for i, result in enumerate(sorted_results, 1):
            print(
                f"{i:<5} "
                f"{result['preset']:<25} "
                f"{result['mAP50']:<10.4f} "
                f"{result['mAP50-95']:<10.4f} "
                f"{result['precision']:<10.4f} "
                f"{result['recall']:<10.4f}"
            )

        print("=" * 80)
        print(f"\n최고 성능: {sorted_results[0]['preset']} (mAP50: {sorted_results[0]['mAP50']:.4f})")
        print("=" * 80 + "\n")


def main():
    parser = argparse.ArgumentParser(description='비정상 주행 탐지 모델 전처리 실험')

    parser.add_argument(
        '--data-yaml',
        type=str,
        default=r"D:\aihub_download\yolo_format\abnormal_driving.yaml",
        help='YOLO 데이터셋 YAML 파일 경로'
    )

    parser.add_argument(
        '--mode',
        type=str,
        choices=['single', 'all', 'custom'],
        default='single',
        help='실험 모드: single (단일 실험), all (모든 프리셋), custom (사용자 정의)'
    )

    parser.add_argument(
        '--preset',
        type=str,
        default='none',
        help='전처리 프리셋 이름 (single 모드)'
    )

    parser.add_argument(
        '--presets',
        type=str,
        nargs='+',
        help='전처리 프리셋 목록 (custom 모드)'
    )

    parser.add_argument(
        '--model-size',
        type=str,
        default='s',
        choices=['n', 's', 'm', 'l', 'x'],
        help='YOLOv8 모델 크기'
    )

    parser.add_argument(
        '--epochs',
        type=int,
        default=100,
        help='학습 에포크 수'
    )

    parser.add_argument(
        '--batch',
        type=int,
        default=16,
        help='배치 크기'
    )

    parser.add_argument(
        '--imgsz',
        type=int,
        default=640,
        help='입력 이미지 크기'
    )

    parser.add_argument(
        '--lr0',
        type=float,
        default=0.01,
        help='초기 학습률'
    )

    parser.add_argument(
        '--patience',
        type=int,
        default=50,
        help='Early stopping patience'
    )

    parser.add_argument(
        '--no-wandb',
        action='store_true',
        help='WandB 비활성화'
    )

    parser.add_argument(
        '--project-name',
        type=str,
        default='abnormal-driving-detection',
        help='WandB 프로젝트 이름'
    )

    args = parser.parse_args()

    # 데이터 YAML 파일 확인
    if not Path(args.data_yaml).exists():
        print(f"오류: 데이터 YAML 파일을 찾을 수 없습니다: {args.data_yaml}")
        print("먼저 dataset_converter.py를 실행하여 데이터를 변환하세요.")
        sys.exit(1)

    # ExperimentRunner 초기화
    runner = ExperimentRunner(
        data_yaml=args.data_yaml,
        project_name=args.project_name,
        use_wandb=not args.no_wandb
    )

    # 학습 공통 파라미터
    train_kwargs = {
        'imgsz': args.imgsz,
        'lr0': args.lr0,
        'patience': args.patience,
    }

    # 모드에 따라 실험 실행
    if args.mode == 'single':
        # 단일 실험
        print(f"\n단일 실험 모드: {args.preset}")
        runner.run_experiment(
            preset_name=args.preset,
            model_size=args.model_size,
            epochs=args.epochs,
            batch=args.batch,
            **train_kwargs
        )

    elif args.mode == 'all':
        # 모든 프리셋 실험
        print("\n전체 프리셋 실험 모드")
        runner.run_all_experiments(
            model_size=args.model_size,
            epochs=args.epochs,
            batch=args.batch,
            **train_kwargs
        )

    elif args.mode == 'custom':
        # 사용자 지정 프리셋 실험
        if not args.presets:
            print("오류: custom 모드에서는 --presets 인자가 필요합니다.")
            sys.exit(1)

        print(f"\n사용자 정의 실험 모드: {', '.join(args.presets)}")
        runner.run_all_experiments(
            presets=args.presets,
            model_size=args.model_size,
            epochs=args.epochs,
            batch=args.batch,
            **train_kwargs
        )

    print("\n모든 작업 완료!")


if __name__ == "__main__":
    # 사용 가능한 프리셋 출력
    print("\n사용 가능한 전처리 프리셋:")
    for i, preset in enumerate(PreprocessingConfig.list_presets(), 1):
        print(f"  {i}. {preset}")
    print()

    main()
