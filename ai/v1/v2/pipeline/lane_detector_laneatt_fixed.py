# pipeline/lane_detector_laneatt_fixed.py
import torch
import cv2
import numpy as np
from .model_laneatt_fixed import LaneATTFixed

class LaneDetectorFixed:
    """
    LaneATT-Fixed 추론 래퍼
    이미지 한 장 입력 → 차선 좌표 리스트 반환
    """
    def __init__(self, ckpt_path, device='cuda',
                 img_h=360, img_w=640,
                 conf=0.3, min_points=5, min_y_range=50):
        self.device = torch.device(device if torch.cuda.is_available() else 'cpu')
        self.model = LaneATTFixed(
            backbone='resnet34', pretrained=False,
            num_points=72, max_lanes=7,
            img_h=img_h, img_w=img_w
        ).to(self.device)
        # 가중치 로드
        state = torch.load(ckpt_path, map_location=self.device)
        self.model.load_state_dict(state['model_state_dict'] if 'model_state_dict' in state else state)
        self.model.eval()

        self.conf = conf
        self.min_points = min_points
        self.min_y_range = min_y_range
        self.img_h = img_h
        self.img_w = img_w

    def infer(self, bgr_frame):
        """한 장짜리 프레임 입력 → lane 좌표 리스트 출력"""
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(rgb, (self.img_w, self.img_h))
        tensor = torch.from_numpy(resized.transpose(2,0,1)).float()/255.0
        mean = torch.tensor([0.485, 0.456, 0.406]).view(3,1,1)
        std = torch.tensor([0.229, 0.224, 0.225]).view(3,1,1)
        tensor = (tensor-mean)/std
        tensor = tensor.unsqueeze(0).to(self.device)

        with torch.no_grad():
            preds = self.model(tensor)
        lanes = self.model.decode_predictions(
            preds,
            confidence_threshold=self.conf,
            min_points=self.min_points,
            min_y_range=self.min_y_range
        )[0]
        return lanes
