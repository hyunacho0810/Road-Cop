"""
수정된 LaneATT 모델
Forward에서 sigmoid 제거 → Loss에서 처리
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision.models import resnet18, resnet34, resnet50
import numpy as np


class LaneATTFixed(nn.Module):
    """
    LaneATT (수정 버전)
    - Forward에서 scaling 제거
    - Raw logit 출력
    """
    
    def __init__(self,
                 backbone='resnet34',
                 pretrained=True,
                 num_points=72,
                 max_lanes=7,
                 img_h=360,
                 img_w=640):
        super(LaneATTFixed, self).__init__()
        
        self.num_points = num_points
        self.max_lanes = max_lanes
        self.img_h = img_h
        self.img_w = img_w
        
        # 백본
        if backbone == 'resnet34':
            self.backbone = resnet34(pretrained=pretrained)
            self.feature_dim = 512
        else:
            raise ValueError(f"지원하지 않는 백본: {backbone}")
        
        self.backbone = nn.Sequential(*list(self.backbone.children())[:-2])
        
        # FPN
        self.fpn = nn.Sequential(
            nn.Conv2d(self.feature_dim, 256, 1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True)
        )
        
        # Lane Head
        self.lane_head = nn.Sequential(
            nn.Conv2d(256, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten()
        )
        
        # 출력 레이어
        self.output_layer = nn.Linear(64, max_lanes * (num_points + 1))
        
        print(f"✓ LaneATTFixed 초기화 (Raw logit 출력)")
        print(f"  - Backbone: {backbone}")
        print(f"  - Image size: {img_w}x{img_h}")
        print(f"  - Max lanes: {max_lanes}")
        print(f"  - Points per lane: {num_points}")
        
    def forward(self, x):
        """
        Args:
            x: [B, 3, H, W]
            
        Returns:
            predictions: [B, max_lanes, num_points+1] (RAW LOGITS)
        """
        batch_size = x.size(0)
        
        # Feature extraction
        features = self.backbone(x)
        features = self.fpn(features)
        lane_features = self.lane_head(features)
        
        # 출력 (RAW, scaling 없음)
        output = self.output_layer(lane_features)
        output = output.view(batch_size, self.max_lanes, self.num_points + 1)
        
        return output  # ← Raw logits 반환
    
    def decode_predictions(self, predictions, confidence_threshold=0.3,
                          min_points=5, min_y_range=50):
        """
        Raw logits를 차선으로 디코딩
        
        Args:
            predictions: [B, max_lanes, num_points+1] (RAW LOGITS)
        """
        batch_size = predictions.size(0)
        y_samples = torch.linspace(0, self.img_h - 1, self.num_points,
                                   device=predictions.device)
        
        batch_lanes = []
        
        for b in range(batch_size):
            lanes = []
            
            for lane_idx in range(self.max_lanes):
                lane_pred = predictions[b, lane_idx]
                
                # 1. 존재 확률
                existence_logit = lane_pred[0]
                existence_prob = torch.sigmoid(existence_logit).item()
                
                if existence_prob < confidence_threshold:
                    continue
                
                # 2. X 좌표 (sigmoid + scaling)
                x_logits = lane_pred[1:]
                x_coords = (torch.sigmoid(x_logits) * self.img_w).detach().cpu().numpy()
                y_coords = y_samples.cpu().numpy()
                
                # 3. 유효한 점들
                valid_points = []
                for x, y in zip(x_coords, y_coords):
                    if 0 <= x < self.img_w and y > self.img_h * 0.3:
                        valid_points.append((float(x), float(y)))
                
                # 4. 필터링
                if len(valid_points) < min_points:
                    continue
                
                if len(valid_points) >= 2:
                    y_values = [p[1] for p in valid_points]
                    if max(y_values) - min(y_values) < min_y_range:
                        continue
                
                lanes.append(valid_points)
            
            batch_lanes.append(lanes)
        
        return batch_lanes


class LaneATTLossFixed(nn.Module):
    """
    수정된 Loss (Raw logit 입력)
    """
    
    def __init__(self, 
                 cls_loss_weight=1.0,
                 reg_loss_weight=5.0,  # ← 증가
                 img_w=640):
        super(LaneATTLossFixed, self).__init__()
        
        self.cls_loss_weight = cls_loss_weight
        self.reg_loss_weight = reg_loss_weight
        self.img_w = img_w
        
        print(f"✓ LaneATTLossFixed 초기화")
        print(f"  - Cls weight: {cls_loss_weight}")
        print(f"  - Reg weight: {reg_loss_weight}")
    
    def forward(self, predictions, targets):
        """
        Args:
            predictions: [B, max_lanes, num_points+1] (RAW LOGITS)
            targets: [B, max_lanes, num_points]
                     -2: 차선 없음
                     -1: 보이지 않음
                     0~W: x 좌표
        """
        batch_size, max_lanes, _ = predictions.shape
        num_points = targets.size(2)
        
        # Classification target
        cls_target = (targets >= -1).any(dim=2).float()
        
        # Classification Loss (BCE)
        cls_pred = predictions[:, :, 0]
        cls_loss = F.binary_cross_entropy_with_logits(
            cls_pred, cls_target, reduction='mean'
        )
        
        # Regression target
        reg_pred_logits = predictions[:, :, 1:]  # [B, L, P] (RAW)
        
        # Sigmoid + scaling
        reg_pred = torch.sigmoid(reg_pred_logits) * self.img_w  # 0~640
        
        # Target 처리
        reg_target = targets.clone()
        reg_mask = (reg_target >= 0).float()
        reg_target = torch.clamp(reg_target, min=0, max=self.img_w)
        
        # Smooth L1 Loss (절대 좌표, 정규화 안 함)
        diff = (reg_pred - reg_target) / self.img_w  # ← 여기서만 정규화
        abs_diff = torch.abs(diff)
        
        loss = torch.where(abs_diff < 1.0,
                          0.5 * diff ** 2,
                          abs_diff - 0.5)
        
        loss = loss * reg_mask
        
        num_valid = reg_mask.sum()
        reg_loss = loss.sum() / num_valid if num_valid > 0 else torch.tensor(0.0, device=loss.device)
        
        # Total
        total_loss = (self.cls_loss_weight * cls_loss +
                     self.reg_loss_weight * reg_loss)
        
        return {
            'total_loss': total_loss,
            'cls_loss': cls_loss,
            'reg_loss': reg_loss
        }


if __name__ == "__main__":
    # 테스트
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    model = LaneATTFixed(backbone='resnet34', pretrained=True).to(device)
    criterion = LaneATTLossFixed(reg_loss_weight=5.0)
    
    # 더미 입력
    dummy_input = torch.randn(2, 3, 360, 640).to(device)
    dummy_target = torch.randn(2, 7, 72).to(device) * 640
    dummy_target[dummy_target < 0] = -2
    
    # Forward
    output = model(dummy_input)
    print(f"\n출력 shape: {output.shape}")
    print(f"출력 범위: [{output.min():.2f}, {output.max():.2f}]")
    
    # Loss
    loss_dict = criterion(output, dummy_target)
    print(f"\nLoss:")
    for k, v in loss_dict.items():
        print(f"  {k}: {v.item():.4f}")
    
    # Decode
    lanes = model.decode_predictions(output)
    print(f"\n배치 0의 차선 수: {len(lanes[0])}")
    
    print("\n✓ 테스트 완료")