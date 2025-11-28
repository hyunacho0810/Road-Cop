def __init__(self, model_path: str, config_path: str, device: str = 'cuda', use_attention: bool = True):
        """
        Args:
            model_path: CRNN 모델 가중치 경로
            config_path: Config JSON 경로
            device: 'cuda' or 'cpu'
            use_attention: Attention 사용 여부 (True for CRNNWithAttention)
            
        한국 번호판 인식 통합 파이프라인
        Detection (YOLO/Faster R-CNN) → Crop → OCR (CRNN)
        """

import torch
import torch.nn as nn
import cv2
import numpy as np
from pathlib import Path
import json
import time
from typing import List, Tuple, Dict
import matplotlib.pyplot as plt
import os
import platform



# 한글 폰트 설정
def setup_korean_font():
    """matplotlib 한글 폰트 설정"""
    system = platform.system()
    
    try:
        if system == 'Windows':
            font_name = 'Malgun Gothic'
        elif system == 'Darwin':  # macOS
            font_name = 'AppleGothic'
        else:  # Linux
            font_name = 'NanumGothic'
        
        plt.rcParams['font.family'] = font_name
        plt.rcParams['axes.unicode_minus'] = False
        
    except:
        # 폰트 설정 실패 시 사용 가능한 한글 폰트 찾기
        fonts = [f.name for f in fm.fontManager.ttflist if 'Gothic' in f.name or 'Nanum' in f.name]
        if fonts:
            plt.rcParams['font.family'] = fonts[0]
            plt.rcParams['axes.unicode_minus'] = False
        else:
            print("⚠️  한글 폰트를 찾을 수 없습니다. 한글이 깨져 보일 수 있습니다.")


# ============================================================
# 1. CRNN 모델 정의 (OCR)
# ============================================================

class CRNN(nn.Module):
    """CRNN for License Plate OCR"""
    
    def __init__(self, img_height, img_width, num_chars, use_attention=False):
        super(CRNN, self).__init__()
        
        self.img_height = img_height
        self.img_width = img_width
        self.num_chars = num_chars
        self.use_attention = use_attention
        
        # CNN
        self.cnn = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(128, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.Conv2d(256, 256, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=(1, 2), stride=(1, 2)),
            
            nn.Conv2d(256, 512, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
            nn.Conv2d(512, 512, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=(1, 2), stride=(1, 2)),
            
            nn.Conv2d(512, 512, kernel_size=2, stride=1, padding=1),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
        )
        
        # CNN 출력 크기 계산
        with torch.no_grad():
            dummy = torch.zeros(1, 1, img_height, img_width)
            cnn_out = self.cnn(dummy)
            _, c, h, w = cnn_out.size()
            self.rnn_input_size = c * h
        
        # Map to sequence
        self.map_to_seq = nn.Linear(self.rnn_input_size, 64)
        
        # Bidirectional LSTM
        self.rnn1 = nn.LSTM(64, 256, bidirectional=True, batch_first=True)
        self.rnn2 = nn.LSTM(512, 256, bidirectional=True, batch_first=True)
        
        # Attention (optional)
        if use_attention:
            self.attention = nn.MultiheadAttention(
                embed_dim=512,
                num_heads=8,
                dropout=0.1,
                batch_first=True
            )
        
        self.bn_rnn = nn.BatchNorm1d(512)
        
        # FC
        self.fc = nn.Linear(512, num_chars)
    
    def forward(self, x):
        # CNN
        conv = self.cnn(x)
        b, c, h, w = conv.size()
        
        # Reshape
        conv = conv.permute(0, 3, 1, 2)
        conv = conv.contiguous().view(b, w, c * h)
        
        # Map to sequence
        seq = self.map_to_seq(conv)
        
        # RNN
        rnn_out, _ = self.rnn1(seq)
        rnn_out, _ = self.rnn2(rnn_out)
        
        # Attention (optional)
        if self.use_attention:
            rnn_out, _ = self.attention(rnn_out, rnn_out, rnn_out)
        
        # Batch Normalization
        rnn_out = rnn_out.permute(0, 2, 1)
        rnn_out = self.bn_rnn(rnn_out)
        rnn_out = rnn_out.permute(0, 2, 1)
        
        # FC
        output = self.fc(rnn_out)
        
        return output


# ============================================================
# 2. OCR 엔진
# ============================================================

class OCREngine:
    """번호판 OCR 엔진"""
    
    def __init__(self, model_path: str, config_path: str, device: str = 'cuda', use_attention: bool = True):
        """
        Args:
            model_path: CRNN 모델 가중치 경로
            config_path: Config JSON 경로
            device: 'cuda' or 'cpu'
            use_attention: Attention 사용 여부
        """
        self.device = torch.device(device if torch.cuda.is_available() else 'cpu')
        
        # Config 로드
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        # 모델 로드
        self.model = CRNN(
            img_height=self.config['img_height'],
            img_width=self.config['img_width'],
            num_chars=self.config['num_classes'],
            use_attention=use_attention
        ).to(self.device)
        
        checkpoint = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
        
        # 문자 매핑
        self.idx_to_char = {int(k): v for k, v in self.config['idx_to_char'].items()}
        self.blank_idx = self.config['blank_idx']
        
        print(f"✅ OCR 모델 로드 완료 (device: {self.device}, attention: {use_attention})")
    
    def preprocess(self, image: np.ndarray) -> torch.Tensor:
        """이미지 전처리"""
        # Grayscale 변환
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 리사이즈
        image = cv2.resize(image, (self.config['img_width'], self.config['img_height']))
        
        # 정규화
        image = image.astype(np.float32) / 255.0
        
        # Tensor 변환
        image_tensor = torch.FloatTensor(image).unsqueeze(0).unsqueeze(0)
        
        return image_tensor.to(self.device)
    
    def decode_prediction(self, indices: List[int]) -> str:
        """CTC 디코딩"""
        chars = []
        prev_idx = None
        
        for idx in indices:
            if idx == self.blank_idx:
                prev_idx = None
                continue
            if idx != prev_idx:
                chars.append(self.idx_to_char[idx])
                prev_idx = idx
        
        return ''.join(chars)
    
    def predict(self, image: np.ndarray) -> Tuple[str, float]:
        """
        번호판 이미지에서 텍스트 추론
        
        Args:
            image: 번호판 crop 이미지 (numpy array)
        
        Returns:
            text: 인식된 번호판 텍스트
            confidence: 신뢰도 (0~1)
        """
        # 전처리
        image_tensor = self.preprocess(image)
        
        # 추론
        with torch.no_grad():
            output = self.model(image_tensor)
            probs = torch.softmax(output, dim=2)
            _, pred = output.max(2)
        
        # 디코딩
        pred_indices = pred[0].cpu().tolist()
        text = self.decode_prediction(pred_indices)
        
        # 신뢰도 계산
        confidence = probs[0].max(dim=1)[0].mean().item()
        
        return text, confidence


# ============================================================
# 3. Detection 모델 래퍼 (YOLO/Faster R-CNN)
# ============================================================

class DetectionEngine:
    """번호판 Detection 엔진"""
    
    def __init__(self, model_path: str, model_type: str = 'yolov8', device: str = 'cuda'):
        """
        Args:
            model_path: Detection 모델 가중치 경로
            model_type: 'yolov5', 'yolov8', 'fasterrcnn'
            device: 'cuda' or 'cpu'
        """
        self.device = device
        self.model_type = model_type
        
        if model_type == 'yolov8':
            # YOLOv8 (ultralytics)
            from ultralytics import YOLO
            self.model = YOLO(model_path)
            self.model.conf = 0.3  # Confidence threshold
            self.model.iou = 0.45   # NMS IoU threshold
        
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
        
        print(f"✅ Detection 모델 로드 완료 ({model_type}, device: {device})")
    
    def detect(self, image: np.ndarray, conf_threshold: float = 0.5) -> List[Dict]:
        """
        번호판 탐지
        
        Args:
            image: 입력 이미지 (numpy array, BGR)
            conf_threshold: 신뢰도 임계값
        
        Returns:
            detections: [{
                'bbox': [x1, y1, x2, y2],
                'confidence': float,
                'class': int
            }, ...]
        """
        if self.model_type == 'yolov8':
            # YOLOv8 추론
            results = self.model(image, conf=conf_threshold, verbose=False)
            detections = []
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = box.conf[0].cpu().numpy()
                    cls = box.cls[0].cpu().numpy()
                    
                    if conf >= conf_threshold:
                        detections.append({
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': float(conf),
                            'class': int(cls)
                        })
            
            return detections
        
        return []
    
    def crop_plate(self, image: np.ndarray, bbox: List[int], 
                   padding: int = 5) -> np.ndarray:
        """
        번호판 영역 crop
        
        Args:
            image: 원본 이미지
            bbox: [x1, y1, x2, y2]
            padding: 여백 추가 (픽셀)
        
        Returns:
            cropped: crop된 번호판 이미지
        """
        x1, y1, x2, y2 = bbox
        h, w = image.shape[:2]
        
        # 패딩 추가 (이미지 경계 고려)
        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(w, x2 + padding)
        y2 = min(h, y2 + padding)
        
        cropped = image[y1:y2, x1:x2]
        
        return cropped


# ============================================================
# 4. 번호판 검출 + OCR 통합 클래스 (OutputGenerator용)
# ============================================================

class LicensePlateDetector:
    """
    번호판 검출 + OCR 통합 클래스
    OutputGenerator에서 사용하기 위한 간단한 인터페이스 제공
    """

    def __init__(self,
                 model_path: str,
                 device: str = 'cuda',
                 confidence_threshold: float = 0.25):
        """
        Args:
            model_path: 번호판 검출 YOLO 모델 경로 (checkpoints/license_plate_detect/...)
            device: 'cuda' or 'cpu'
            confidence_threshold: 번호판 검출 신뢰도 임계값
        """
        self.device = device
        self.confidence_threshold = confidence_threshold

        # YOLO 번호판 검출 모델 로드
        from ultralytics import YOLO
        self.detection_model = YOLO(model_path)
        self.detection_model.conf = confidence_threshold

        # CRNN OCR 엔진 로드
        # config 경로 자동 설정 (model_path의 상위 디렉토리 기준)
        model_dir = Path(model_path).parent.parent  # checkpoints/license_plate_detect -> checkpoints -> ai/v5
        ocr_model_path = model_dir / 'ocr' / 'crnn_ocr_model.pth'
        ocr_config_path = model_dir.parent / 'config' / 'crnn_config.json'

        self.ocr_engine = OCREngine(
            model_path=str(ocr_model_path),
            config_path=str(ocr_config_path),
            device=device,
            use_attention=False  # Attention 사용 안 함
        )

        print(f"✅ LicensePlateDetector 초기화 완료 (device: {device})")

    def detect(self, image: np.ndarray) -> List[Dict]:
        """
        차량 이미지에서 번호판 검출 + OCR

        Args:
            image: 차량 crop 이미지 (numpy array, BGR)

        Returns:
            plates: [{
                'bbox': [x1, y1, x2, y2],
                'detection_conf': float,
                'plate_image': np.ndarray,
                'plate_text': str or None,
                'ocr_confidence': float or None
            }, ...]
        """
        print(f"    🔍 LicensePlateDetector.detect() 시작")
        print(f"    📐 입력 이미지 크기: {image.shape}")
        print(f"    ⚙️  conf_threshold: {self.confidence_threshold}")

        # YOLO로 번호판 영역 검출 (TensorRT 엔진 크기: height=384, width=640)
        results = self.detection_model(image, conf=self.confidence_threshold, verbose=False)

        print(f"    📦 YOLO 결과 개수: {len(results)}")

        plates = []

        for result in results:
            boxes = result.boxes
            print(f"    📦 검출된 박스 개수: {len(boxes)}")
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                det_conf = box.conf[0].cpu().numpy()

                print(f"    ✅ 번호판 검출됨 - Conf: {det_conf:.3f}, BBox: [{x1:.0f}, {y1:.0f}, {x2:.0f}, {y2:.0f}]")

                # 번호판 영역 crop
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)

                # 경계 체크
                h, w = image.shape[:2]
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(w, x2)
                y2 = min(h, y2)

                if x2 <= x1 or y2 <= y1:
                    continue

                plate_crop = image[y1:y2, x1:x2]

                # OCR 인식
                plate_text = None
                ocr_conf = None

                try:
                    plate_text, ocr_conf = self.ocr_engine.predict(plate_crop)
                except Exception as e:
                    print(f"  ⚠️ OCR 인식 실패: {e}")

                plates.append({
                    'bbox': [x1, y1, x2, y2],
                    'detection_conf': float(det_conf),
                    'plate_image': plate_crop,
                    'plate_text': plate_text,
                    'ocr_confidence': ocr_conf
                })

        return plates


# ============================================================
# 5. 통합 파이프라인 (detection_ocr.py의 main용)
# ============================================================

class LicensePlateRecognitionPipeline:
    """번호판 인식 통합 파이프라인"""
    
    def __init__(self, 
                 detection_model_path: str,
                 ocr_model_path: str,
                 ocr_config_path: str,
                 detection_type: str = 'yolov8',
                 device: str = 'cuda',
                 use_attention: bool = True):
        """
        Args:
            detection_model_path: Detection 모델 경로
            ocr_model_path: OCR 모델 경로
            ocr_config_path: OCR config 경로
            detection_type: 'yolov5', 'yolov8', 'fasterrcnn'
            device: 'cuda' or 'cpu'
            use_attention: OCR 모델에 Attention 사용 여부
        """
        self.detector = DetectionEngine(detection_model_path, detection_type, device)
        self.ocr = OCREngine(ocr_model_path, ocr_config_path, device, use_attention)
        
        print("=" * 60)
        print("🚀 번호판 인식 파이프라인 준비 완료!")
        print("=" * 60)
    
    def process(self, 
                image_path: str, 
                conf_threshold: float = 0.5,
                visualize: bool = True) -> List[Dict]:
        """
        전체 파이프라인 실행
        
        Args:
            image_path: 입력 이미지 경로
            conf_threshold: Detection 신뢰도 임계값
            visualize: 결과 시각화 여부
        
        Returns:
            results: [{
                'bbox': [x1, y1, x2, y2],
                'text': str,
                'det_conf': float,
                'ocr_conf': float,
                'plate_image': np.ndarray
            }, ...]
        """
        start_time = time.time()
        
        # 1. 이미지 로드
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"이미지 로드 실패: {image_path}")
        
        # 2. 번호판 탐지
        detections = self.detector.detect(image, conf_threshold=0.1)
        
        # 3. 각 번호판에 대해 OCR
        results = []
        for det in detections:
            bbox = det['bbox']
            plate_img = self.detector.crop_plate(image, bbox, padding=5)
            text, ocr_conf = self.ocr.predict(plate_img)
        
            # 2) OCR 신뢰도 기준 추가
            if ocr_conf < 0.8:
                continue
        
            results.append({
                'bbox': bbox,
                'text': text,
                'det_conf': det['confidence'],
                'ocr_conf': ocr_conf,
                'plate_image': plate_img
            })
        
        elapsed = time.time() - start_time
        
        # 4. 시각화
        if visualize:
            self.visualize_results(image, results, image_path, elapsed)
        
        return results

    
    def visualize_results(self, image: np.ndarray, results: List[Dict], 
                         image_path: str, elapsed: float):
        """결과 시각화"""
        # 원본 이미지에 바운딩 박스 그리기
        vis_image = image.copy()
        
        for i, result in enumerate(results):
            x1, y1, x2, y2 = result['bbox']
            text = result['text']
            det_conf = result['det_conf']
            ocr_conf = result['ocr_conf']
            
            # 바운딩 박스
            color = (0, 255, 0)  # Green
            cv2.rectangle(vis_image, (x1, y1), (x2, y2), color, 2)
            
            # 텍스트
            label = f"{text} (D:{det_conf:.2f}, O:{ocr_conf:.2f})"
            cv2.putText(vis_image, label, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Matplotlib으로 표시
        fig, axes = plt.subplots(1, len(results) + 1, 
                                figsize=(5 * (len(results) + 1), 5))
        
        if len(results) == 0:
            axes = [axes]
        elif len(results) == 1:
            axes = [axes[0], axes[1]]
        
        # 전체 이미지
        axes[0].imshow(cv2.cvtColor(vis_image, cv2.COLOR_BGR2RGB))
        axes[0].set_title(f"Detection Results\n({len(results)} plates, {elapsed:.2f}s)")
        axes[0].axis('off')
        
        # 각 번호판
        for i, result in enumerate(results):
            if i + 1 < len(axes):
                plate_rgb = cv2.cvtColor(result['plate_image'], cv2.COLOR_BGR2RGB)
                axes[i + 1].imshow(plate_rgb, cmap='gray')
                axes[i + 1].set_title(f"Plate {i+1}\n{result['text']}\n"
                                     f"OCR Conf: {result['ocr_conf']:.3f}")
                axes[i + 1].axis('off')
        
        plt.tight_layout()
        
        # 저장
        output_path = PROJECT_ROOT / 'result_img' /f"result_{Path(image_path).stem}.png"
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.show()
        
        print(f"\n✅ 결과 저장: {output_path}")
    
    def batch_process(self, image_dir: str, output_csv: str = 'results.csv'):
        """배치 처리"""
        import pandas as pd
        
        image_paths = list(Path(image_dir).glob('*.jpg')) + \
                     list(Path(image_dir).glob('*.png'))
        
        all_results = []
        
        for img_path in image_paths:
            try:
                results = self.process(str(img_path), visualize=False)
                
                for result in results:
                    all_results.append({
                        'image': img_path.name,
                        'text': result['text'],
                        'det_conf': result['det_conf'],
                        'ocr_conf': result['ocr_conf'],
                        'bbox': result['bbox']
                    })
            except Exception as e:
                print(f"❌ {img_path.name} 처리 실패: {e}")
        
        # CSV 저장
        df = pd.DataFrame(all_results)
        df.to_csv(output_csv, index=False, encoding='utf-8-sig')
        
        print(f"\n✅ 배치 처리 완료: {output_csv}")
        return df


# ============================================================
# 5. 사용 예시
# ============================================================

if __name__ == '__main__':
    
    PROJECT_ROOT = Path(os.getcwd()).parent if 'pipeline' in os.getcwd() else Path(os.getcwd())

    print(f'PROJECT_ROOT: {PROJECT_ROOT}')
    
    # 파이프라인 초기화 (YOLOv8)
    pipeline = LicensePlateRecognitionPipeline(
        detection_model_path= PROJECT_ROOT / 'checkpoints/license_plate_detect/kr_license_plate_detector.pt',
        ocr_model_path= PROJECT_ROOT / 'checkpoints/ocr/crnn_ocr_model.pth',
        ocr_config_path= PROJECT_ROOT / 'config/crnn_config.json',
        detection_type='yolov8',  # YOLOv8 사용
        device='cuda',
        use_attention=False  # Attention 사용 X
    )
    
    # # 단일 이미지 처리
    # results = pipeline.process(
    #     image_path= PROJECT_ROOT/'test_image/image_2.png',
    #     conf_threshold=0.5,
    #     visualize=True
    # )

    
    # 테스트 이미지 디렉토리
    test_image_dir = PROJECT_ROOT / 'test_image'
    
    # 이미지 파일 수집
    image_files = []
    for ext in ['.jpg', '.jpeg', '.png', '.bmp']:
        image_files.extend(test_image_dir.glob(f'*{ext}'))
        image_files.extend(test_image_dir.glob(f'*{ext.upper()}'))
    
    image_files = sorted(image_files)
    
    print("=" * 60)
    print(f"🚀 전체 테스트 시작: {len(image_files)}개 이미지")
    print("=" * 60)
    
    all_results = []
    
    # 각 이미지 처리
    for i, image_path in enumerate(image_files, 1):
        print(f"\n[{i}/{len(image_files)}] {image_path.name}")
        
        try:
            results = pipeline.process(
                image_path=str(image_path),
                conf_threshold=0.3,
                visualize=True  # True: 시각화 O, False: 빠르게
            )
            
            if results:
                for j, result in enumerate(results, 1):
                    print(f"  ✅ 번호판 {j}: {result['text']} "
                          f"(Det: {result['det_conf']:.2f}, OCR: {result['ocr_conf']:.2f})")
                    
                    all_results.append({
                        'image': image_path.name,
                        'text': result['text'],
                        'det_conf': result['det_conf'],
                        'ocr_conf': result['ocr_conf']
                    })
            else:
                print("  ⚠️  번호판 없음")
                
        except Exception as e:
            print(f"  ❌ 에러: {e}")
    
    # 결과 저장
    if all_results:
        print("\n" + "=" * 60)
        print("🎉 전체 테스트 완료!")
        print("=" * 60)
        print(f"총 발견 번호판: {len(all_results)}개")
        print("=" * 60)
