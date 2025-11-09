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


class LaneATTFixed(nn.Module):
    """
    LaneATT (Fixed 버전)
    - Raw logit 출력
    - Loss에서 sigmoid 처리
    """
    
    def __init__(self,
                 backbone='resnet34',
                 pretrained=False,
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
        
        return output  # Raw logits 반환
    
    def decode_predictions(self, predictions, confidence_threshold=0.3,
                          min_points=5, min_y_range=50):
        """
        Raw logits를 차선으로 디코딩
        
        Args:
            predictions: [B, max_lanes, num_points+1] (RAW LOGITS)
            confidence_threshold: 차선 존재 확률 임계값
            min_points: 최소 유효 포인트 수
            min_y_range: 최소 Y 범위 (픽셀)
        
        Returns:
            batch_lanes: 배치별 차선 리스트
                [[[(x1,y1), (x2,y2), ...], ...], ...]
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


class LaneDetector:
    """
    LaneATT 기반 차선 검출기 (Wrapper)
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
            model_path: 학습된 LaneATT 모델 경로 (.pth)
            device: 'cuda' or 'cpu'
            confidence_threshold: 차선 존재 확률 임계값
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
        
        print(f"🛣️  LaneATT 모델 로드 중: {model_path}")
        self.model = LaneATTFixed(
            backbone='resnet34',
            pretrained=False,
            num_points=72,
            max_lanes=7,
            img_h=img_h,
            img_w=img_w
        ).to(device)
        
        checkpoint = torch.load(model_path, map_location=device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
        
        # Normalization 파라미터
        self.mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1).to(device)
        self.std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1).to(device)
        
        print(f"✓ LaneATT 초기화 완료")
        print(f"  - Device: {device}")
        print(f"  - Input size: {img_w}x{img_h}")
        print(f"  - Confidence threshold: {confidence_threshold}")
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
    
    def detect(self, frame: np.ndarray) -> List[List[Tuple[float, float]]]:
        """
        프레임에서 차선 검출
        
        Args:
            frame: BGR 이미지 (H, W, 3)
        
        Returns:
            lanes: 차선 리스트
                [[(x1,y1), (x2,y2), ...], ...]
        """
        # 전처리
        img_tensor = self.preprocess(frame)
        
        # 추론
        with torch.no_grad():
            predictions = self.model(img_tensor)
        
        # 디코딩
        batch_lanes = self.model.decode_predictions(
            predictions,
            confidence_threshold=self.confidence_threshold,
            min_points=self.min_points,
            min_y_range=self.min_y_range
        )
        
        lanes = batch_lanes[0]
        
        # 원본 해상도로 스케일링
        orig_h, orig_w = frame.shape[:2]
        scale_x = orig_w / self.img_w
        scale_y = orig_h / self.img_h
        
        scaled_lanes = []
        for lane in lanes:
            scaled_lane = [(x * scale_x, y * scale_y) for x, y in lane]
            scaled_lanes.append(scaled_lane)
        
        return scaled_lanes
    
    def set_confidence_threshold(self, threshold: float):
        """신뢰도 임계값 변경"""
        self.confidence_threshold = threshold
    
    def get_model_info(self) -> Dict:
        """모델 정보 반환"""
        return {
            'device': self.device,
            'confidence_threshold': self.confidence_threshold,
            'min_points': self.min_points,
            'min_y_range': self.min_y_range,
            'input_size': (self.img_w, self.img_h)
        }


if __name__ == "__main__":
    # 테스트 코드
    model_path = "checkpoints/laneatt_fixed/best_model_fixed.pth"
    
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