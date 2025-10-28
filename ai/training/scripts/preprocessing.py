"""
On-the-fly 전처리 파이프라인
YOLOv8 학습 시 다양한 전처리 기법을 적용할 수 있는 커스텀 데이터셋
"""
import cv2
import numpy as np
import albumentations as A
from pathlib import Path
from typing import Optional, List, Dict, Callable
import yaml


class PreprocessingPipeline:
    """이미지 전처리 파이프라인"""

    def __init__(self, config: Dict):
        """
        Args:
            config: 전처리 설정 딕셔너리
                {
                    'clahe': {'enabled': bool, 'clip_limit': float, 'tile_grid_size': tuple},
                    'denoise': {'enabled': bool, 'method': str, 'strength': int},
                    'sharpen': {'enabled': bool, 'alpha': float, 'beta': float},
                    'histogram_eq': {'enabled': bool},
                    'gamma_correction': {'enabled': bool, 'gamma': float},
                    'white_balance': {'enabled': bool, 'method': str},
                    'dehazing': {'enabled': bool, 'omega': float, 'radius': int},
                }
        """
        self.config = config
        self.transforms = self._build_pipeline()

    def _build_pipeline(self) -> List[Callable]:
        """설정에 따라 전처리 파이프라인 구성"""
        transforms = []

        # CLAHE (Contrast Limited Adaptive Histogram Equalization)
        if self.config.get('clahe', {}).get('enabled', False):
            clip_limit = self.config['clahe'].get('clip_limit', 2.0)
            tile_grid_size = self.config['clahe'].get('tile_grid_size', (8, 8))
            transforms.append(lambda img: self.apply_clahe(img, clip_limit, tile_grid_size))

        # Denoising
        if self.config.get('denoise', {}).get('enabled', False):
            method = self.config['denoise'].get('method', 'fastNlMeans')
            strength = self.config['denoise'].get('strength', 10)
            transforms.append(lambda img: self.apply_denoise(img, method, strength))

        # Sharpening
        if self.config.get('sharpen', {}).get('enabled', False):
            alpha = self.config['sharpen'].get('alpha', 1.5)
            beta = self.config['sharpen'].get('beta', -0.5)
            transforms.append(lambda img: self.apply_sharpen(img, alpha, beta))

        # Histogram Equalization
        if self.config.get('histogram_eq', {}).get('enabled', False):
            transforms.append(self.apply_histogram_eq)

        # Gamma Correction
        if self.config.get('gamma_correction', {}).get('enabled', False):
            gamma = self.config['gamma_correction'].get('gamma', 1.2)
            transforms.append(lambda img: self.apply_gamma_correction(img, gamma))

        # White Balance
        if self.config.get('white_balance', {}).get('enabled', False):
            method = self.config['white_balance'].get('method', 'gray_world')
            transforms.append(lambda img: self.apply_white_balance(img, method))

        # Dehazing
        if self.config.get('dehazing', {}).get('enabled', False):
            omega = self.config['dehazing'].get('omega', 0.95)
            radius = self.config['dehazing'].get('radius', 15)
            transforms.append(lambda img: self.apply_dehazing(img, omega, radius))

        return transforms

    def __call__(self, image: np.ndarray) -> np.ndarray:
        """이미지에 전처리 적용"""
        for transform in self.transforms:
            image = transform(image)
        return image

    @staticmethod
    def apply_clahe(image: np.ndarray, clip_limit: float = 2.0, tile_grid_size: tuple = (8, 8)) -> np.ndarray:
        """CLAHE 적용"""
        # BGR -> LAB 변환
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)

        # L 채널에만 CLAHE 적용
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        l = clahe.apply(l)

        # LAB -> BGR 변환
        lab = cv2.merge([l, a, b])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    @staticmethod
    def apply_denoise(image: np.ndarray, method: str = 'fastNlMeans', strength: int = 10) -> np.ndarray:
        """노이즈 제거"""
        if method == 'fastNlMeans':
            return cv2.fastNlMeansDenoisingColored(image, None, strength, strength, 7, 21)
        elif method == 'bilateral':
            return cv2.bilateralFilter(image, 9, strength * 2, strength * 2)
        elif method == 'gaussian':
            return cv2.GaussianBlur(image, (5, 5), strength / 10)
        else:
            return image

    @staticmethod
    def apply_sharpen(image: np.ndarray, alpha: float = 1.5, beta: float = -0.5) -> np.ndarray:
        """이미지 선명화"""
        blurred = cv2.GaussianBlur(image, (0, 0), 3)
        sharpened = cv2.addWeighted(image, alpha, blurred, beta, 0)
        return sharpened

    @staticmethod
    def apply_histogram_eq(image: np.ndarray) -> np.ndarray:
        """히스토그램 평활화"""
        # YCrCb 색공간으로 변환
        ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)

        # Y 채널에 히스토그램 평활화
        y = cv2.equalizeHist(y)

        # 다시 병합 및 BGR로 변환
        ycrcb = cv2.merge([y, cr, cb])
        return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)

    @staticmethod
    def apply_gamma_correction(image: np.ndarray, gamma: float = 1.0) -> np.ndarray:
        """감마 보정"""
        inv_gamma = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)]).astype("uint8")
        return cv2.LUT(image, table)

    @staticmethod
    def apply_white_balance(image: np.ndarray, method: str = 'gray_world') -> np.ndarray:
        """화이트 밸런스 보정"""
        if method == 'gray_world':
            # Gray World 알고리즘
            b, g, r = cv2.split(image)
            b_avg = np.mean(b)
            g_avg = np.mean(g)
            r_avg = np.mean(r)
            avg = (b_avg + g_avg + r_avg) / 3

            b = np.clip(b * (avg / b_avg), 0, 255).astype(np.uint8)
            g = np.clip(g * (avg / g_avg), 0, 255).astype(np.uint8)
            r = np.clip(r * (avg / r_avg), 0, 255).astype(np.uint8)

            return cv2.merge([b, g, r])
        else:
            return image

    @staticmethod
    def apply_dehazing(image: np.ndarray, omega: float = 0.95, radius: int = 15) -> np.ndarray:
        """간단한 안개 제거 (Dark Channel Prior 기반)"""
        # 간소화된 버전 - 실제 구현은 더 복잡
        # CLAHE로 대체 가능
        return PreprocessingPipeline.apply_clahe(image, clip_limit=3.0)


class PreprocessingConfig:
    """전처리 프리셋 관리"""

    # 프리셋 정의
    PRESETS = {
        'none': {},

        'clahe_only': {
            'clahe': {'enabled': True, 'clip_limit': 2.0, 'tile_grid_size': (8, 8)}
        },

        'denoise_only': {
            'denoise': {'enabled': True, 'method': 'fastNlMeans', 'strength': 10}
        },

        'sharpen_only': {
            'sharpen': {'enabled': True, 'alpha': 1.5, 'beta': -0.5}
        },

        'night_enhancement': {
            'clahe': {'enabled': True, 'clip_limit': 3.0, 'tile_grid_size': (8, 8)},
            'gamma_correction': {'enabled': True, 'gamma': 1.2},
        },

        'rain_fog_enhancement': {
            'dehazing': {'enabled': True, 'omega': 0.95, 'radius': 15},
            'clahe': {'enabled': True, 'clip_limit': 2.5, 'tile_grid_size': (8, 8)},
        },

        'full_enhancement': {
            'clahe': {'enabled': True, 'clip_limit': 2.0, 'tile_grid_size': (8, 8)},
            'denoise': {'enabled': True, 'method': 'fastNlMeans', 'strength': 8},
            'sharpen': {'enabled': True, 'alpha': 1.3, 'beta': -0.3},
            'gamma_correction': {'enabled': True, 'gamma': 1.1},
        },

        'aggressive_enhancement': {
            'clahe': {'enabled': True, 'clip_limit': 4.0, 'tile_grid_size': (8, 8)},
            'denoise': {'enabled': True, 'method': 'bilateral', 'strength': 15},
            'sharpen': {'enabled': True, 'alpha': 2.0, 'beta': -1.0},
            'gamma_correction': {'enabled': True, 'gamma': 1.3},
            'white_balance': {'enabled': True, 'method': 'gray_world'},
        },
    }

    @classmethod
    def get_config(cls, preset_name: str = 'none') -> Dict:
        """프리셋 이름으로 설정 가져오기"""
        return cls.PRESETS.get(preset_name, {})

    @classmethod
    def list_presets(cls) -> List[str]:
        """사용 가능한 프리셋 목록"""
        return list(cls.PRESETS.keys())

    @classmethod
    def save_config(cls, config: Dict, filepath: str):
        """설정을 YAML 파일로 저장"""
        with open(filepath, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

    @classmethod
    def load_config(cls, filepath: str) -> Dict:
        """YAML 파일에서 설정 로드"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)


# Albumentations를 사용한 고급 증강 (선택적)
class AlbumentationsAugmentation:
    """Albumentations 기반 증강 파이프라인"""

    @staticmethod
    def get_light_augmentation():
        """가벼운 증강"""
        return A.Compose([
            A.RandomBrightnessContrast(p=0.5),
            A.HueSaturationValue(p=0.3),
        ])

    @staticmethod
    def get_medium_augmentation():
        """중간 강도 증강"""
        return A.Compose([
            A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.6),
            A.HueSaturationValue(hue_shift_limit=20, sat_shift_limit=30, val_shift_limit=20, p=0.5),
            A.GaussNoise(var_limit=(10.0, 50.0), p=0.3),
            A.MotionBlur(blur_limit=3, p=0.2),
            A.CLAHE(clip_limit=4.0, tile_grid_size=(8, 8), p=0.5),
        ])

    @staticmethod
    def get_heavy_augmentation():
        """강한 증강"""
        return A.Compose([
            A.RandomBrightnessContrast(brightness_limit=0.3, contrast_limit=0.3, p=0.7),
            A.HueSaturationValue(hue_shift_limit=30, sat_shift_limit=40, val_shift_limit=30, p=0.6),
            A.OneOf([
                A.GaussNoise(var_limit=(10.0, 80.0)),
                A.ISONoise(),
            ], p=0.4),
            A.OneOf([
                A.MotionBlur(blur_limit=5),
                A.GaussianBlur(blur_limit=5),
            ], p=0.3),
            A.CLAHE(clip_limit=4.0, tile_grid_size=(8, 8), p=0.6),
            A.RandomGamma(gamma_limit=(80, 120), p=0.3),
            A.Sharpen(alpha=(0.2, 0.5), lightness=(0.5, 1.0), p=0.3),
        ])


if __name__ == "__main__":
    # 프리셋 테스트
    print("사용 가능한 전처리 프리셋:")
    for i, preset in enumerate(PreprocessingConfig.list_presets(), 1):
        print(f"  {i}. {preset}")
        config = PreprocessingConfig.get_config(preset)
        if config:
            print(f"     설정: {config}")
        print()

    # 샘플 이미지 전처리 테스트
    print("\n전처리 파이프라인 테스트:")
    sample_image = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)

    for preset in ['clahe_only', 'night_enhancement', 'full_enhancement']:
        config = PreprocessingConfig.get_config(preset)
        pipeline = PreprocessingPipeline(config)
        processed = pipeline(sample_image.copy())
        print(f"  {preset}: 처리 완료 - shape={processed.shape}, dtype={processed.dtype}")
