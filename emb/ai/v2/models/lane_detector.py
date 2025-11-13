"""
LaneATT 차선 검출 모듈
학습된 LaneATT-Fixed 모델을 사용하여 차선 검출
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision.models import resnet34
import numpy as np
import cv2
from pathlib import Path
from typing import List, Dict, Tuple


def _resolve_path(p: str):
    """
    경로 해석 규칙 (절대경로 우선):
      - 절대경로면 그대로 사용
      - 파일명만 오면: <프로젝트루트>/models/<파일>
      - models/ | checkpoints/ | config/ | test_data/ 로 시작하면: <프로젝트루트>/<해당경로>
      - 그 외: 현재 파일이 있는 디렉터리 기준으로 join

    중요: 여기서는 symlink를 굳이 따라가지 않기 위해 .resolve()를 쓰지 않는다.
    """
    from pathlib import Path
    path = Path(p)
    if path.is_absolute():
        return path

    root = Path(__file__).resolve().parents[1]  # .../emb/ai/v2

    # 파일명만
    if len(path.parts) == 1:
        return root / "models" / path

    # 루트 기준으로 신뢰하는 접두어들
    if path.parts and path.parts[0] in ("models", "checkpoints", "config", "test_data"):
        return root / path

    # 그 외는 현재 파일(models 디렉토리) 기준
    return Path(__file__).resolve().parent / path
    root = Path(__file__).resolve().parents[1]  # .../emb/ai/v2
    if path.parts and path.parts[0] in ("models", "checkpoints", "config", "test_data"):
        return (root / path).resolve()
    return (Path(__file__).resolve().parent / path).resolve()

class LaneATTFixed(nn.Module):
    """
    LaneATT (Fixed 버전)
    - Raw logit 출력
    - Loss에서 sigmoid 처리
    """

    def __init__(
        self,
        backbone: str = "resnet34",
        pretrained: bool = False,
        num_points: int = 72,
        max_lanes: int = 7,
        img_h: int = 360,
        img_w: int = 640,
    ):
        super().__init__()

        self.num_points = num_points
        self.max_lanes = max_lanes
        self.img_h = img_h
        self.img_w = img_w

        if backbone == "resnet34":
            self.backbone = resnet34(pretrained=pretrained)
            self.feature_dim = 512
        else:
            raise ValueError(f"지원하지 않는 백본: {backbone}")

        self.backbone = nn.Sequential(*list(self.backbone.children())[:-2])

        self.fpn = nn.Sequential(
            nn.Conv2d(self.feature_dim, 256, 1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
        )

        self.lane_head = nn.Sequential(
            nn.Conv2d(256, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten(),
        )

        self.output_layer = nn.Linear(64, max_lanes * (num_points + 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [B, 3, H, W]
        Returns:
            predictions: [B, max_lanes, num_points+1] (RAW LOGITS)
        """
        b = x.size(0)
        feats = self.backbone(x)
        feats = self.fpn(feats)
        lane_feats = self.lane_head(feats)
        out = self.output_layer(lane_feats)
        out = out.view(b, self.max_lanes, self.num_points + 1)
        return out  # Raw logits

    def decode_predictions(
        self,
        predictions: torch.Tensor,
        confidence_threshold: float = 0.3,
        min_points: int = 5,
        min_y_range: int = 50,
    ) -> List[List[Tuple[float, float]]]:
        """
        Raw logits를 차선으로 디코딩
        Returns:
            batch_lanes: [[(x1,y1), ...], ...] * batch
        """
        b = predictions.size(0)
        y_samples = torch.linspace(0, self.img_h - 1, self.num_points, device=predictions.device)

        batch_lanes: List[List[Tuple[float, float]]] = []

        for bi in range(b):
            lanes: List[Tuple[float, float]] = []

            for li in range(self.max_lanes):
                lane_pred = predictions[bi, li]

                # 존재 확률
                existence_logit = lane_pred[0]
                existence_prob = torch.sigmoid(existence_logit).item()
                if existence_prob < confidence_threshold:
                    continue

                # X 좌표 (sigmoid + scaling)
                x_logits = lane_pred[1:]
                x_coords = (torch.sigmoid(x_logits) * self.img_w).detach().cpu().numpy()
                y_coords = y_samples.detach().cpu().numpy()

                valid_points: List[Tuple[float, float]] = []
                for x, y in zip(x_coords, y_coords):
                    if 0 <= x < self.img_w and y > self.img_h * 0.3:
                        valid_points.append((float(x), float(y)))

                if len(valid_points) < min_points:
                    continue

                if len(valid_points) >= 2:
                    ys = [p[1] for p in valid_points]
                    if max(ys) - min(ys) < min_y_range:
                        continue

                lanes.append(valid_points)

            batch_lanes.append(lanes)

        return batch_lanes


class LaneDetector:
    """
    LaneATT 기반 차선 검출기 (Wrapper)
    """

    def __init__(
        self,
        model_path: str,
        device: str = "cuda",
        confidence_threshold: float = 0.3,
        min_points: int = 5,
        min_y_range: int = 50,
        img_h: int = 360,
        img_w: int = 640,
    ):
        """
        Args:
            model_path: 학습된 LaneATT 모델 경로 (.pth)
            device: 'cuda' or 'cpu'
        """
        self.device = device
        self.confidence_threshold = confidence_threshold
        self.min_points = min_points
        self.min_y_range = min_y_range
        self.img_h = img_h
        self.img_w = img_w

        model_path = _resolve_path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {model_path}")

        print(f"🛣️  LaneATT 모델 로드 중: {model_path}")
        self.model = LaneATTFixed(
            backbone="resnet34",
            pretrained=False,
            num_points=72,
            max_lanes=7,
            img_h=img_h,
            img_w=img_w,
        )

        # 장치 세팅
        try:
            self.model.to(device)
        except Exception:
            self.model.to("cpu")
            self.device = "cpu"

        # 다양한 체크포인트 포맷 대응
        checkpoint = torch.load(str(model_path), map_location=self.device)
        if isinstance(checkpoint, dict):
            state = checkpoint.get("model_state_dict") or checkpoint.get("state_dict") or checkpoint
            self.model.load_state_dict(state, strict=False)
        else:
            self.model.load_state_dict(checkpoint, strict=False)
        self.model.eval()

        # Normalization 파라미터
        self.mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1).to(self.device)
        self.std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1).to(self.device)

        print("✓ LaneATT 초기화 완료")
        print(f"  - Device: {self.device}")
        print(f"  - Input size: {img_w}x{img_h}")
        print(f"  - Confidence threshold: {confidence_threshold}")

    def preprocess(self, frame: np.ndarray) -> torch.Tensor:
        """
        BGR 이미지 → 텐서 전처리
        Returns: [1, 3, img_h, img_w]
        """
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_resized = cv2.resize(img_rgb, (self.img_w, self.img_h))
        img_tensor = torch.from_numpy(img_resized).float() / 255.0
        img_tensor = img_tensor.permute(2, 0, 1).unsqueeze(0).to(self.device)
        img_tensor = (img_tensor - self.mean) / self.std
        return img_tensor

    def detect(self, frame: np.ndarray) -> List[List[Tuple[float, float]]]:
        """
        프레임에서 차선 검출
        Returns:
            lanes: [[(x1,y1), ...], ...]
        """
        img_tensor = self.preprocess(frame)
        with torch.no_grad():
            predictions = self.model(img_tensor)

        batch_lanes = self.model.decode_predictions(
            predictions,
            confidence_threshold=self.confidence_threshold,
            min_points=self.min_points,
            min_y_range=self.min_y_range,
        )
        lanes = batch_lanes[0] if batch_lanes else []

        # 원본 해상도로 스케일링
        h, w = frame.shape[:2]
        sx = w / self.img_w
        sy = h / self.img_h

        scaled_lanes: List[List[Tuple[float, float]]] = []
        for lane in lanes:
            scaled_lanes.append([(x * sx, y * sy) for x, y in lane])

        return scaled_lanes

    def set_confidence_threshold(self, threshold: float):
        self.confidence_threshold = threshold

    def get_model_info(self) -> Dict:
        return {
            "device": self.device,
            "confidence_threshold": self.confidence_threshold,
            "min_points": self.min_points,
            "min_y_range": self.min_y_range,
            "input_size": (self.img_w, self.img_h),
        }


if __name__ == "__main__":
    # 간단 자가 테스트
    import numpy as np

    detector = LaneDetector(model_path="models/best_model_fixed.pth", device="cuda", confidence_threshold=0.3)
    dummy = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    lanes = detector.detect(dummy)
    print(len(lanes))