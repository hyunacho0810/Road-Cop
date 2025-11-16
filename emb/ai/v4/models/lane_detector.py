"""
U-Net Segmentation 차선 검출 모듈
학습된 U-Net segmentation 모델을 사용하여 차선 검출 후 polyline으로 변환
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import cv2
from pathlib import Path
from typing import List, Dict, Tuple
from scipy import ndimage


# ============================================================================
# Polyline 변환 V5 (column-wise centerline)
# ============================================================================
def mask_to_polyline_v5(mask,
                        class_id,
                        step_x=3,
                        min_area=50,
                        base_min_vertical_span=35,
                        roi_ratio=0.10,
                        poly_order=2,
                        max_dx_per_step=10,
                        sample_step_y=3):
    """
    V5:
    - column-wise centerline 샘플 + y 기준 다항식 피팅(x(y))
    - 컴포넌트별 multi-lane
    - 세로 길이 / 가로 폭 / 위치 기반 필터링
    - 연속 점 사이의 Δx 제한해서 갑자기 꺾이는 것 방지
    """
    h, w = mask.shape
    binary = (mask == class_id).astype(np.uint8)

    # 상단 일부 제거 (원근 수렴 영역에서 노이즈 감소)
    if roi_ratio > 0:
        cut_h = int(h * roi_ratio)
        binary[:cut_h, :] = 0

    if binary.sum() < min_area:
        return []

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    polylines = []

    for lab in range(1, num_labels):
        area = stats[lab, cv2.CC_STAT_AREA]
        x, y, bw, bh, _ = stats[lab]

        if area < min_area:
            continue

        # 컴포넌트의 위치에 따라 min_vertical_span 조정
        comp_center_y = y + bh / 2
        # 화면 위쪽에 있을수록 조금 더 작은 span 허용 (0.7~1.0)
        pos_factor = 0.7 + 0.3 * (comp_center_y / h)
        min_vertical_span = base_min_vertical_span * pos_factor

        if bh < min_vertical_span:
            continue

        # 벽/바닥 등 가로로 넓은 영역 제거
        if bw > bh * 3:
            continue

        comp_mask = (labels == lab).astype(np.uint8)

        # 1) column-wise centerline 샘플
        xs = np.arange(x, x + bw, step_x)
        raw_pts = []

        for cx in xs:
            ys = np.where(comp_mask[:, cx] > 0)[0]
            if len(ys) == 0:
                continue
            cy = ys.mean()
            raw_pts.append([cx, cy])

        if len(raw_pts) < 5:
            continue

        raw_pts = np.array(raw_pts, dtype=np.float32)

        # 2) y 기준 정렬 (y가 증가하는 방향으로 lane을 따라감)
        raw_pts = raw_pts[np.argsort(raw_pts[:, 1])]

        # 3) median filter로 y smoothing
        raw_pts[:, 1] = ndimage.median_filter(raw_pts[:, 1], size=7)

        # 4) 다시 세로 길이 체크
        if raw_pts[:, 1].max() - raw_pts[:, 1].min() < min_vertical_span:
            continue

        # 5) 다항식 피팅: x = f(y)
        ys = raw_pts[:, 1]
        xs_fit = raw_pts[:, 0]

        # 포인트가 적으면 직선(1차), 많으면 곡선(2차)
        deg = 1 if len(raw_pts) < 10 else poly_order
        try:
            coeffs = np.polyfit(ys, xs_fit, deg=deg)
        except np.linalg.LinAlgError:
            # 피팅 실패하면 raw pts 사용
            fitted_x = xs_fit
            fitted_y = ys
        else:
            y_min, y_max = ys.min(), ys.max()
            fitted_y = np.arange(y_min, y_max + 1, sample_step_y)
            poly = np.poly1d(coeffs)
            fitted_x = poly(fitted_y)

        # 6) 기울기 제한 (연속 점 사이 Δx 제한)
        fitted_x = np.array(fitted_x, dtype=np.float32)
        fitted_y = np.array(fitted_y, dtype=np.float32)

        for i in range(1, len(fitted_x)):
            dx = fitted_x[i] - fitted_x[i - 1]
            if abs(dx) > max_dx_per_step:
                fitted_x[i] = fitted_x[i - 1] + np.clip(dx, -max_dx_per_step, max_dx_per_step)

        # 7) 이미지 범위로 클램프
        fitted_x = np.clip(fitted_x, 0, w - 1)
        fitted_y = np.clip(fitted_y, 0, h - 1)

        # 8) 최종 polyline
        polyline = [(int(px), int(py)) for px, py in zip(fitted_x, fitted_y)]
        if len(polyline) >= 5:
            polylines.append(polyline)

    return polylines


# ============================================================================
# U-Net 모델
# ============================================================================
class DoubleConv(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.double_conv = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, 3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, 3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        return self.double_conv(x)


class UNet(nn.Module):
    def __init__(self, n_channels=3, n_classes=5):
        super().__init__()

        self.inc = DoubleConv(n_channels, 64)
        self.down1 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(64, 128))
        self.down2 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(128, 256))
        self.down3 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(256, 512))
        self.down4 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(512, 1024))

        self.up1 = nn.ConvTranspose2d(1024, 512, 2, stride=2)
        self.conv1 = DoubleConv(1024, 512)

        self.up2 = nn.ConvTranspose2d(512, 256, 2, stride=2)
        self.conv2 = DoubleConv(512, 256)

        self.up3 = nn.ConvTranspose2d(256, 128, 2, stride=2)
        self.conv3 = DoubleConv(256, 128)

        self.up4 = nn.ConvTranspose2d(128, 64, 2, stride=2)
        self.conv4 = DoubleConv(128, 64)

        self.outc = nn.Conv2d(64, n_classes, 1)

    def forward(self, x):
        x1 = self.inc(x)
        x2 = self.down1(x1)
        x3 = self.down2(x2)
        x4 = self.down3(x3)
        x5 = self.down4(x4)

        x = self.up1(x5)
        diffY = x4.size()[2] - x.size()[2]
        diffX = x4.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])
        x = torch.cat([x, x4], dim=1)
        x = self.conv1(x)

        x = self.up2(x)
        diffY = x3.size()[2] - x.size()[2]
        diffX = x3.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])
        x = torch.cat([x, x3], dim=1)
        x = self.conv2(x)

        x = self.up3(x)
        diffY = x2.size()[2] - x.size()[2]
        diffX = x2.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])
        x = torch.cat([x, x2], dim=1)
        x = self.conv3(x)

        x = self.up4(x)
        diffY = x1.size()[2] - x.size()[2]
        diffX = x1.size()[3] - x.size()[3]
        x = F.pad(x, [diffX // 2, diffX - diffX // 2,
                      diffY // 2, diffY - diffY // 2])
        x = torch.cat([x, x1], dim=1)
        x = self.conv4(x)

        logits = self.outc(x)
        return logits


class LaneDetector:
    """
    U-Net Segmentation 기반 차선 검출기 (Wrapper)
    """

    def __init__(self,
                 model_path: str,
                 device: str = 'cuda',
                 confidence_threshold: float = 0.3,
                 min_points: int = 5,
                 min_y_range: int = 50,
                 img_h: int = 360,
                 img_w: int = 640):
        """
        Args:
            model_path: 학습된 U-Net segmentation 모델 경로 (.pt)
            device: 'cuda' or 'cpu'
            confidence_threshold: 차선 존재 확률 임계값 (사용 안 함, 호환성 유지)
            min_points: 최소 유효 포인트 수
            min_y_range: 최소 Y 범위
            img_h, img_w: 모델 입력 이미지 크기
        """
        self.device = device
        self.confidence_threshold = confidence_threshold
        self.min_points = min_points
        self.min_y_range = min_y_range
        self.img_h = img_h
        self.img_w = img_w

        # 모델 로드
        model_path = Path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {model_path}")

        print(f"🛣️  U-Net Segmentation 모델 로드 중: {model_path}")
        self.model = UNet(n_channels=3, n_classes=5).to(device)

        checkpoint = torch.load(model_path, map_location=device, weights_only=False)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()

        # Normalization 파라미터
        self.mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1).to(device)
        self.std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1).to(device)

        # Class names
        self.class_names = ['background', 'white_solid', 'white_dotted', 'yellow_solid', 'yellow_dotted']

        print(f"✓ U-Net Segmentation 초기화 완료")
        print(f"  - Device: {device}")
        print(f"  - Input size: {img_w}x{img_h}")
        print(f"  - Epoch: {checkpoint.get('epoch', '?')}")

    def preprocess(self, frame: np.ndarray) -> torch.Tensor:
        """
        이미지 전처리

        Args:
            frame: BGR 이미지 (H, W, 3)

        Returns:
            tensor: [1, 3, img_h, img_w]
        """
        # BGR → RGB
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Resize
        img_resized = cv2.resize(img_rgb, (self.img_w, self.img_h))

        # Normalize
        img_tensor = torch.from_numpy(img_resized).float() / 255.0
        img_tensor = img_tensor.permute(2, 0, 1).unsqueeze(0).to(self.device)
        img_tensor = (img_tensor - self.mean) / self.std

        return img_tensor

    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        프레임에서 차선 검출

        Args:
            frame: BGR 이미지 (H, W, 3)

        Returns:
            lanes: 차선 정보 리스트
                [
                    {
                        'points': [(x1,y1), (x2,y2), ...],
                        'lane_type': 'white_solid' | 'white_dotted' | 'yellow_solid' | 'yellow_dotted'
                    },
                    ...
                ]
        """
        # 전처리
        img_tensor = self.preprocess(frame)

        # 추론
        with torch.no_grad():
            output = self.model(img_tensor)
            pred_mask = output.argmax(dim=1).squeeze(0).cpu().numpy()

        # Segmentation mask를 polyline으로 변환
        all_lanes = []

        # 각 클래스별로 polyline 추출 (class_id 1~4: 차선들)
        for class_id in range(1, 5):
            polylines = mask_to_polyline_v5(
                pred_mask,
                class_id,
                step_x=3,
                min_area=50,
                base_min_vertical_span=35,
                roi_ratio=0.10,
                poly_order=2,
                max_dx_per_step=10,
                sample_step_y=3
            )

            # 원본 해상도로 스케일링 및 타입 정보 추가
            orig_h, orig_w = frame.shape[:2]
            scale_x = orig_w / self.img_w
            scale_y = orig_h / self.img_h

            lane_type = self.class_names[class_id]  # 'white_solid', 'white_dotted', etc.

            for polyline in polylines:
                scaled_points = [(x * scale_x, y * scale_y) for x, y in polyline]
                all_lanes.append({
                    'points': scaled_points,
                    'lane_type': lane_type
                })

        return all_lanes

    def set_confidence_threshold(self, threshold: float):
        """신뢰도 임계값 변경 (호환성 유지용, 실제로는 사용 안 함)"""
        self.confidence_threshold = threshold

    def get_model_info(self) -> Dict:
        """모델 정보 반환"""
        return {
            'device': self.device,
            'confidence_threshold': self.confidence_threshold,
            'min_points': self.min_points,
            'min_y_range': self.min_y_range,
            'input_size': (self.img_w, self.img_h),
            'model_type': 'U-Net Segmentation'
        }


if __name__ == "__main__":
    # 테스트 코드
    model_path = "checkpoints/line_detect/lane_seg_epoch40.pt"

    # 검출기 초기화
    detector = LaneDetector(
        model_path=model_path,
        device='cuda',
        confidence_threshold=0.3
    )

    # 테스트 이미지 생성
    test_frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)

    # 검출 실행
    lanes = detector.detect(test_frame)

    print(f"\n검출 결과:")
    print(f"  차선: {len(lanes)}개")

    if lanes:
        print(f"\n첫 번째 차선 포인트 수: {len(lanes[0])}")
