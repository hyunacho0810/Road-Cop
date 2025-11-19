"""
test_segmentation_polyline_v5.py
Segmentation → Polyline V5
- column-wise centerline 기반 polyline 추출
- multi-lane 지원
- 세로 길이 / 가로 폭 / 위치 기반 노이즈 필터링
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "1"

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import numpy as np
from pathlib import Path
import cv2
import wandb
from scipy import ndimage
from sklearn.metrics import jaccard_score, precision_score, recall_score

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


# ============================================================================
# Dataset
# ============================================================================
class LaneSegmentationDataset:
    def __init__(self, img_dir, mask_dir, transform=None):
        self.img_dir = Path(img_dir)
        self.mask_dir = Path(mask_dir)
        self.transform = transform

        self.img_files = sorted(list(self.img_dir.glob('*_bev.jpg')))
        print(f"📂 이미지 개수: {len(self.img_files)}")

    def __len__(self):
        return len(self.img_files)

    def __getitem__(self, idx):
        img_path = self.img_files[idx]
        img = Image.open(img_path).convert('RGB')

        stem = img_path.stem.replace('_bev', '')
        mask_path = self.mask_dir / f"{stem}_mask.png"
        mask = cv2.imread(str(mask_path), 0)

        if self.transform:
            img_tensor = self.transform(img)
        else:
            img_tensor = transforms.ToTensor()(img)

        mask_tensor = torch.from_numpy(mask).long()

        return img_tensor, mask_tensor, str(img_path.stem)


# ============================================================================
# 시각화 V5
# ============================================================================
def tensor_to_bgr(img_tensor):
    img_np = img_tensor.cpu().numpy().transpose(1, 2, 0)
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    img_np = (img_np * std + mean) * 255
    img_np = np.clip(img_np, 0, 255).astype(np.uint8)
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    return img_bgr


def visualize_polylines_v5(img_tensor, mask, class_names):
    """V5: column-wise centerline + multi-lane 시각화"""
    img_bgr = tensor_to_bgr(img_tensor)
    result = img_bgr.copy()
    polylines_dict = {}

    colors = {
        1: (255, 255, 255),
        2: (200, 200, 200),
        3: (0, 255, 255),
        4: (0, 220, 220)
    }

    for class_id in range(1, 5):
        polylines = mask_to_polyline_v5(
            mask,
            class_id,
            step_x=3,
            min_area=50,
            base_min_vertical_span=35,
            roi_ratio=0.10,
            poly_order=2,
            max_dx_per_step=10,
            sample_step_y=3
        )

        for k, polyline in enumerate(polylines):
            class_name = class_names[class_id]
            key = f"{class_name}_{k}"
            polylines_dict[key] = polyline

            color = colors[class_id]
            thickness = 4 if 'solid' in class_name else 3
            pts = np.array(polyline, np.int32).reshape((-1, 1, 2))

            # dotted/solid 구분
            if 'dotted' in class_name:
                seg_len = 15
                for i in range(0, len(polyline) - 1, seg_len * 2):
                    end_idx = min(i + seg_len, len(polyline) - 1)
                    seg = np.array(polyline[i:end_idx + 1],
                                   np.int32).reshape((-1, 1, 2))
                    cv2.polylines(result, [seg], False,
                                  color, thickness, lineType=cv2.LINE_AA)
            else:
                cv2.polylines(result, [pts], False,
                              color, thickness, lineType=cv2.LINE_AA)

            # 시작점
            cv2.circle(result, polyline[0], 6,
                       color, -1, lineType=cv2.LINE_AA)

            # 타입 라벨
            if len(polyline) > 10:
                mid_idx = len(polyline) // 2
                label_pos = polyline[mid_idx]

                label_text = class_name.replace('_', ' ').upper()
                (tw, th), _ = cv2.getTextSize(
                    label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
                )

                cv2.rectangle(
                    result,
                    (label_pos[0] - 5, label_pos[1] - th - 10),
                    (label_pos[0] + tw + 5, label_pos[1] + 5),
                    (0, 0, 0),
                    -1
                )

                cv2.putText(
                    result,
                    label_text,
                    (label_pos[0], label_pos[1] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    1,
                    cv2.LINE_AA
                )

    return result, polylines_dict


def create_4panel_comparison_v5(img_tensor, pred_mask, gt_mask, class_names):
    """Original | GT | Prediction | Polyline V5"""
    img_bgr = tensor_to_bgr(img_tensor)

    # GT
    gt_vis = np.zeros_like(img_bgr)
    gt_vis[gt_mask == 1] = [255, 255, 255]
    gt_vis[gt_mask == 2] = [200, 200, 200]
    gt_vis[gt_mask == 3] = [0, 255, 255]
    gt_vis[gt_mask == 4] = [0, 220, 220]

    gt_overlay = cv2.addWeighted(img_bgr, 0.4, gt_vis, 0.6, 0)
    gt_result = img_bgr.copy()
    gt_result[gt_mask > 0] = gt_overlay[gt_mask > 0]

    # Pred
    pred_vis = np.zeros_like(img_bgr)
    pred_vis[pred_mask == 1] = [255, 255, 255]
    pred_vis[pred_mask == 2] = [200, 200, 200]
    pred_vis[pred_mask == 3] = [0, 255, 255]
    pred_vis[pred_mask == 4] = [0, 220, 220]

    pred_overlay = cv2.addWeighted(img_bgr, 0.4, pred_vis, 0.6, 0)
    pred_result = img_bgr.copy()
    pred_result[pred_mask > 0] = pred_overlay[pred_mask > 0]

    # Polyline V5
    polyline_result, polylines_dict = visualize_polylines_v5(
        img_tensor, pred_mask, class_names
    )

    comparison = np.hstack([img_bgr, gt_result, pred_result, polyline_result])

    h, w = img_bgr.shape[:2]
    for i in range(1, 4):
        cv2.line(comparison, (w * i, 0), (w * i, h),
                 (255, 255, 255), 3)

    cv2.putText(comparison, 'Original', (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(comparison, 'Ground Truth', (w + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(comparison, 'Prediction', (w * 2 + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(comparison, 'Polyline V5', (w * 3 + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (255, 255, 255), 2, cv2.LINE_AA)

    return comparison, polylines_dict


# ============================================================================
# 평가 메트릭
# ============================================================================
def calculate_metrics(pred_mask, gt_mask, num_classes=5):
    metrics = {}

    pred_flat = pred_mask.flatten()
    gt_flat = gt_mask.flatten()

    metrics['overall_iou'] = jaccard_score(
        gt_flat, pred_flat, average='weighted', zero_division=0)
    metrics['overall_precision'] = precision_score(
        gt_flat, pred_flat, average='weighted', zero_division=0)
    metrics['overall_recall'] = recall_score(
        gt_flat, pred_flat, average='weighted', zero_division=0)

    for class_id in range(1, num_classes):
        pred_binary = (pred_flat == class_id).astype(int)
        gt_binary = (gt_flat == class_id).astype(int)

        iou = jaccard_score(gt_binary, pred_binary, zero_division=0)
        prec = precision_score(gt_binary, pred_binary, zero_division=0)
        rec = recall_score(gt_binary, pred_binary, zero_division=0)

        metrics[f'class_{class_id}_iou'] = iou
        metrics[f'class_{class_id}_precision'] = prec
        metrics[f'class_{class_id}_recall'] = rec

    return metrics


print("✅ Polyline V5 로드 완료!")
print("\n🔧 V5 개선사항:")
print("  1. skeleton 대신 column-wise centerline 사용")
print("  2. 한 클래스에서 여러 lane polyline 추출")
print("  3. 세로 길이/가로 폭 기반으로 벽·노이즈 필터링")
print("  4. 상단 ROI 제거로 원근 수렴 영역 안정화")


# ============================================================================
# 메인 실행
# ============================================================================
def main():
    print("\n" + "=" * 80)
    print("🎨 Polyline V5 테스트 시작")
    print("=" * 80)

    DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    MODEL_PATH = Path(__file__).parent.parent / 'checkpoints' / 'line_detect' / 'lane_seg_epoch40.pt'
    BASE_PATH = Path.home() / '1030/fine-tuning/valid/lane_data'

    # WandB 초기화
    wandb.init(
        project="lane-detection-model",
        name="polyline-v5-test",
        config={
            'version': 'v5',
            'polyline_method': 'columnwise_centerline',
            'min_area': 50,
            'min_vertical_span': 35,
            'roi_ratio': 0.10
        }
    )

    # 모델 로드
    print(f"\n📦 모델 로드: {MODEL_PATH}")
    checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=False)

    model = UNet(n_channels=3, n_classes=5)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.to(DEVICE)
    model.eval()

    print("✅ 모델 로드 완료!")
    print(f"  Epoch: {checkpoint['epoch']}")
    if 'best_miou' in checkpoint:
        print(f"  Best mIoU: {checkpoint['best_miou']:.2f}%")

    # Valid 데이터셋
    print("\n" + "=" * 80)
    print("🎨 Valid 데이터셋 평가 (V5)")
    print("=" * 80)

    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225])
    ])

    valid_dataset = LaneSegmentationDataset(
        img_dir=BASE_PATH / 'valid' / 'ipm_images',
        mask_dir=BASE_PATH / 'valid' / 'masks',
        transform=transform
    )

    output_dir = Path('segmentation_polyline_results_v5/valid')
    output_dir.mkdir(parents=True, exist_ok=True)

    class_names = ['background', 'white_solid',
                   'white_dotted', 'yellow_solid', 'yellow_dotted']

    valid_samples = []
    all_metrics = []

    print("\n처리 중...")
    for i in range(min(20, len(valid_dataset))):
        img_tensor, gt_mask, filename = valid_dataset[i]

        with torch.no_grad():
            img_input = img_tensor.unsqueeze(0).to(DEVICE)
            output = model(img_input)
            pred_mask = output.argmax(dim=1).squeeze(0).cpu().numpy()

        gt_mask_np = gt_mask.numpy()
        metrics = calculate_metrics(pred_mask, gt_mask_np)
        all_metrics.append(metrics)

        comparison, polylines_dict = create_4panel_comparison_v5(
            img_tensor, pred_mask, gt_mask_np, class_names
        )

        output_path = output_dir / f"{filename}_v5.jpg"
        cv2.imwrite(str(output_path), comparison)

        print(f"\n  ✅ {filename}")
        print(f"      검출 차선: {list(polylines_dict.keys())}")
        print(f"      IoU: {metrics['overall_iou']:.3f} | "
              f"Prec: {metrics['overall_precision']:.3f} | "
              f"Rec: {metrics['overall_recall']:.3f}")

        vis_rgb = cv2.cvtColor(comparison, cv2.COLOR_BGR2RGB)
        valid_samples.append(
            wandb.Image(vis_rgb,
                        caption=f"{filename} | IoU: {metrics['overall_iou']:.3f}")
        )

    # 평균 메트릭
    avg_metrics = {}
    for key in all_metrics[0].keys():
        avg_metrics[f'avg_{key}'] = np.mean([m[key] for m in all_metrics])

    print("\n" + "=" * 80)
    print("📊 전체 평균 성능 (V5)")
    print("=" * 80)
    print(f"  Overall IoU: {avg_metrics['avg_overall_iou']:.3f}")
    print(f"  Overall Precision: {avg_metrics['avg_overall_precision']:.3f}")
    print(f"  Overall Recall: {avg_metrics['avg_overall_recall']:.3f}")

    for class_id in range(1, 5):
        print(f"\n  Class {class_id} ({class_names[class_id]}):")
        print(f"    IoU: {avg_metrics[f'avg_class_{class_id}_iou']:.3f}")
        print(f"    Precision: {avg_metrics[f'avg_class_{class_id}_precision']:.3f}")
        print(f"    Recall: {avg_metrics[f'avg_class_{class_id}_recall']:.3f}")

    wandb.log({"valid_samples_v5": valid_samples})
    wandb.log(avg_metrics)

    print(f"\n✅ Valid 결과 저장: {output_dir}")

    # Test 이미지
    print("\n" + "=" * 80)
    print("🎨 Test 이미지 평가 (V5)")
    print("=" * 80)

    output_dir_test = Path('segmentation_polyline_results_v5/test')
    output_dir_test.mkdir(parents=True, exist_ok=True)

    test_img_dir = BASE_PATH / 'test'
    if not test_img_dir.exists():
        test_img_dir = BASE_PATH / 'valid' / 'images'
        print("⚠️  test 폴더 없음, valid/images 사용")

    test_images = sorted(list(test_img_dir.glob('*.jpg'))) + \
                  sorted(list(test_img_dir.glob('*.png')))

    if len(test_images) > 0:
        print(f"\n📂 Test 이미지: {len(test_images)}개")

        def apply_ipm_simple(img):
            h, w = img.shape[:2]
            src_points = np.float32([
                [0, h * 0.80],
                [w, h * 0.80],
                [w * 0.35, h * 0.35],
                [w * 0.65, h * 0.35]
            ])
            dst_w, dst_h = 640, 360
            dst_points = np.float32([
                [dst_w * 0.2, dst_h],
                [dst_w * 0.8, dst_h],
                [dst_w * 0.2, 0],
                [dst_w * 0.8, 0]
            ])
            M = cv2.getPerspectiveTransform(src_points, dst_points)
            warped = cv2.warpPerspective(
                img, M, (dst_w, dst_h), flags=cv2.INTER_LINEAR)
            return warped

        test_samples = []

        for img_path in test_images[:15]:
            print(f"\n📸 {img_path.name}")

            img = cv2.imread(str(img_path))
            if img is None:
                continue

            warped_img = apply_ipm_simple(img)
            img_pil = Image.fromarray(cv2.cvtColor(warped_img,
                                                   cv2.COLOR_BGR2RGB))
            img_tensor = transform(img_pil).unsqueeze(0).to(DEVICE)

            with torch.no_grad():
                output = model(img_tensor)
                pred_mask = output.argmax(dim=1).squeeze(0).cpu().numpy()

            img_bgr = tensor_to_bgr(img_tensor.squeeze(0))

            # Pred 세그
            pred_vis = np.zeros_like(img_bgr)
            pred_vis[pred_mask == 1] = [255, 255, 255]
            pred_vis[pred_mask == 2] = [200, 200, 200]
            pred_vis[pred_mask == 3] = [0, 255, 255]
            pred_vis[pred_mask == 4] = [0, 220, 220]

            pred_overlay = cv2.addWeighted(
                img_bgr, 0.4, pred_vis, 0.6, 0)
            pred_result = img_bgr.copy()
            pred_result[pred_mask > 0] = pred_overlay[pred_mask > 0]

            # Polyline V5
            polyline_result, polylines_dict = visualize_polylines_v5(
                img_tensor.squeeze(0), pred_mask, class_names
            )

            comparison = np.hstack([img_bgr, pred_result, polyline_result])

            h, w = img_bgr.shape[:2]
            cv2.line(comparison, (w, 0), (w, h),
                     (255, 255, 255), 3)
            cv2.line(comparison, (w * 2, 0), (w * 2, h),
                     (255, 255, 255), 3)

            cv2.putText(comparison, 'Original', (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(comparison, 'Prediction', (w + 10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(comparison, 'Polyline V5', (w * 2 + 10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (255, 255, 255), 2, cv2.LINE_AA)

            output_path = output_dir_test / f"{img_path.stem}_v5.jpg"
            cv2.imwrite(str(output_path), comparison)

            print(f"  ✅ 검출: {list(polylines_dict.keys())}")

            vis_rgb = cv2.cvtColor(comparison, cv2.COLOR_BGR2RGB)
            test_samples.append(
                wandb.Image(vis_rgb, caption=img_path.name)
            )

        wandb.log({"test_samples_v5": test_samples})
        print(f"\n✅ Test 결과 저장: {output_dir_test}")

    print(f"\n🌐 WandB: {wandb.run.url}")
    print("=" * 80)

    wandb.finish()


if __name__ == '__main__':
    main()
