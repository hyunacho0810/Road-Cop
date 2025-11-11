"""
번호판 인식 모듈
YOLOv8 기반 번호판 탐지 + EasyOCR 기반 문자 인식
"""
import cv2
import numpy as np
from ultralytics import YOLO
import torch


class LicensePlateDetector:
    """번호판 탐지 및 인식"""
    
    def __init__(self, model_path='models/plate_detector.pt'):
        """
        Args:
            model_path: 번호판 탐지 YOLOv8 모델 경로
        """
        print("🚗 번호판 인식기 초기화 중...")
        
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # 번호판 탐지 모델 로드
        try:
            self.plate_model = YOLO(model_path)
            self.plate_model.to(self.device)
            print(f"✓ 번호판 탐지 모델 로드 완료 (Device: {self.device})")
        except:
            print("⚠️  번호판 탐지 모델 없음. 일반 YOLO 모델 사용")
            self.plate_model = None
        
        # OCR 모델 로드 (EasyOCR)
        try:
            import easyocr
            self.reader = easyocr.Reader(['ko', 'en'], gpu=(self.device=='cuda'))
            print("✓ OCR 모델 로드 완료")
        except ImportError:
            print("⚠️  EasyOCR 미설치. OCR 기능 비활성화")
            print("   설치: pip install easyocr")
            self.reader = None
    
    def detect_plate_region(self, vehicle_img):
        """
        차량 이미지에서 번호판 영역 탐지
        
        Args:
            vehicle_img: 차량 크롭 이미지
            
        Returns:
            plate_bbox: [x1, y1, x2, y2] or None
            confidence: float
        """
        if self.plate_model is None:
            # 모델 없으면 휴리스틱 방법 사용
            return self._detect_plate_heuristic(vehicle_img)
        
        # YOLO로 번호판 탐지
        results = self.plate_model(vehicle_img, verbose=False)[0]
        
        if len(results.boxes) == 0:
            return None, 0.0
        
        # 가장 신뢰도 높은 번호판 선택
        best_idx = results.boxes.conf.argmax()
        box = results.boxes[best_idx]
        
        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
        conf = float(box.conf[0])
        
        return [int(x1), int(y1), int(x2), int(y2)], conf
    
    def _detect_plate_heuristic(self, vehicle_img):
        """
        휴리스틱 방법으로 번호판 영역 추정
        (모델이 없을 때 대비)
        """
        h, w = vehicle_img.shape[:2]
        
        # 차량 하단 1/3 영역, 중앙 2/3 영역을 번호판으로 추정
        x1 = int(w * 0.15)
        x2 = int(w * 0.85)
        y1 = int(h * 0.65)
        y2 = int(h * 0.90)
        
        return [x1, y1, x2, y2], 0.5
    
    def recognize_text(self, plate_img):
        """
        번호판 이미지에서 문자 인식
        
        Args:
            plate_img: 번호판 크롭 이미지
            
        Returns:
            text: 인식된 번호판 문자열
            confidence: 평균 신뢰도
        """
        if self.reader is None:
            return "OCR_DISABLED", 0.0
        
        # 전처리
        plate_img = self._preprocess_plate(plate_img)
        
        # OCR 수행
        try:
            results = self.reader.readtext(plate_img)
            
            if len(results) == 0:
                return "", 0.0
            
            # 결과 병합
            texts = []
            confidences = []
            
            for (bbox, text, conf) in results:
                # 한글/영문/숫자만 추출
                text = ''.join(c for c in text if c.isalnum() or ord('가') <= ord(c) <= ord('힣'))
                if text:
                    texts.append(text)
                    confidences.append(conf)
            
            if not texts:
                return "", 0.0
            
            full_text = ''.join(texts)
            avg_conf = np.mean(confidences)
            
            # 한국 번호판 형식 검증
            full_text = self._validate_korean_plate(full_text)
            
            return full_text, avg_conf
            
        except Exception as e:
            print(f"OCR 오류: {e}")
            return "ERROR", 0.0
    
    def _preprocess_plate(self, plate_img):
        """번호판 이미지 전처리"""
        # 그레이스케일 변환
        if len(plate_img.shape) == 3:
            gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
        else:
            gray = plate_img
        
        # 대비 증가
        gray = cv2.equalizeHist(gray)
        
        # 이진화
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 노이즈 제거
        kernel = np.ones((2, 2), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # 크기 조정 (OCR 성능 향상)
        h, w = binary.shape
        if w < 200:
            scale = 200 / w
            new_w = 200
            new_h = int(h * scale)
            binary = cv2.resize(binary, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
        
        return binary
    
    def _validate_korean_plate(self, text):
        """
        한국 번호판 형식 검증 및 보정
        예: 12가3456, 서울12가3456
        """
        # 공백 제거
        text = text.replace(' ', '')
        
        # 길이 체크
        if len(text) < 6:
            return text
        
        # TODO: 더 정교한 검증 로직 추가 가능
        # - 지역명 검증
        # - 숫자/문자 패턴 검증
        
        return text
    
    def process_vehicle(self, vehicle_img):
        """
        차량 이미지 전체 처리 (번호판 탐지 + 인식)
        
        Args:
            vehicle_img: 차량 크롭 이미지
            
        Returns:
            dict: {
                'plate_bbox': [x1,y1,x2,y2],
                'plate_text': str,
                'plate_conf': float,
                'ocr_conf': float
            }
        """
        # 1. 번호판 영역 탐지
        plate_bbox, plate_conf = self.detect_plate_region(vehicle_img)
        
        if plate_bbox is None:
            return {
                'plate_bbox': None,
                'plate_text': '',
                'plate_conf': 0.0,
                'ocr_conf': 0.0
            }
        
        # 2. 번호판 영역 크롭
        x1, y1, x2, y2 = plate_bbox
        h, w = vehicle_img.shape[:2]
        
        # 경계 체크
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)
        
        plate_img = vehicle_img[y1:y2, x1:x2]
        
        if plate_img.size == 0:
            return {
                'plate_bbox': plate_bbox,
                'plate_text': '',
                'plate_conf': plate_conf,
                'ocr_conf': 0.0
            }
        
        # 3. OCR 수행
        plate_text, ocr_conf = self.recognize_text(plate_img)
        
        return {
            'plate_bbox': plate_bbox,
            'plate_text': plate_text,
            'plate_conf': plate_conf,
            'ocr_conf': ocr_conf
        }
    
    def visualize(self, vehicle_img, result):
        """결과 시각화"""
        vis_img = vehicle_img.copy()
        
        if result['plate_bbox'] is not None:
            x1, y1, x2, y2 = result['plate_bbox']
            
            # 번호판 박스
            cv2.rectangle(vis_img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # 번호판 텍스트
            if result['plate_text']:
                label = f"{result['plate_text']} ({result['ocr_conf']:.2f})"
                cv2.putText(vis_img, label, (x1, y1-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return vis_img


if __name__ == "__main__":
    # 테스트 코드
    detector = LicensePlateDetector()
    
    # 샘플 이미지로 테스트
    test_img = np.zeros((200, 300, 3), dtype=np.uint8)
    result = detector.process_vehicle(test_img)
    print(f"번호판 인식 결과: {result}")
