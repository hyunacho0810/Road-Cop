#!/usr/bin/env python3
"""
번호판 Detection + OCR 통합 시스템
YOLO 모델로 번호판 탐지 후 EasyOCR로 문자 인식
"""

try:
    from ultralytics import YOLO
    import easyocr
    import cv2
    import numpy as np
    import matplotlib.pyplot as plt
    from pathlib import Path
    from typing import List, Dict
    import platform
except ImportError as e:
    print(f"❌ 필수 라이브러리 누락: {e}")
    print("다음 명령어로 설치하세요:")
    print("pip install ultralytics easyocr opencv-python numpy matplotlib")
    exit(1)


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


class LicensePlateDetector:
    """번호판 탐지 및 인식 클래스"""
    
    def __init__(self,
                 model_path: str,
                 device: str = 'cuda',
                 confidence_threshold: float = 0.25):
        """
        Args:
            model_path: YOLO 모델 경로 (.pt 파일)
            device: 'cuda' or 'cpu' (OCR에만 적용)
            confidence_threshold: 탐지 신뢰도 임계값
        """
        self.confidence_threshold = confidence_threshold
        self.device = device
        
        print("🚗🔍 번호판 Detection + OCR 통합 시스템")
        print("=" * 60)
        
        # YOLO 모델 로드
        model_path = Path(model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {model_path}")
        
        print(f"📥 YOLO 모델 로딩: {model_path}")
        self.yolo_model = YOLO(str(model_path))
        
        # OCR 모델 로드
        print("📥 OCR 모델 로딩...")
        use_gpu = (device == 'cuda')
        self.ocr_reader = easyocr.Reader(['ko'], gpu=use_gpu)
        
        print("✅ 준비 완료!\n")
    
    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        프레임에서 번호판 검출 및 문자 인식
        
        Args:
            frame: BGR 이미지 (H, W, 3)
        
        Returns:
            plates: 번호판 정보 리스트
                [
                    {
                        'bbox': (x1, y1, x2, y2),
                        'detection_conf': float,
                        'plate_image': np.ndarray,
                        'ocr_results': [{'text': str, 'confidence': float}, ...],
                        'plate_text': str,
                        'ocr_confidence': float
                    },
                    ...
                ]
        """
        # YOLO 번호판 탐지
        results = self.yolo_model.predict(
            source=frame,
            conf=self.confidence_threshold,
            save=False,
            verbose=False
        )
        
        result = results[0]
        plates_info = []
        
        # 탐지된 번호판 처리
        if len(result.boxes) > 0:
            for i, box in enumerate(result.boxes):
                # 바운딩 박스 좌표
                xyxy = box.xyxy[0].cpu().numpy()
                x1, y1, x2, y2 = map(int, xyxy)
                conf = float(box.conf[0])
                
                # 번호판 영역 크롭
                plate_img = frame[y1:y2, x1:x2]
                
                # OCR 수행
                ocr_results = self.ocr_reader.readtext(plate_img)
                
                # OCR 결과 정리
                texts = []
                for bbox, text, ocr_conf in ocr_results:
                    # 한글, 영문, 숫자만 추출
                    cleaned_text = ''.join(
                        c for c in text 
                        if c.isalnum() or ord('가') <= ord(c) <= ord('힣')
                    )
                    if cleaned_text:
                        texts.append({
                            'text': cleaned_text,
                            'confidence': float(ocr_conf)
                        })
                
                # 전체 번호판 텍스트 조합
                plate_text = ''.join([t['text'] for t in texts])
                avg_ocr_conf = np.mean([t['confidence'] for t in texts]) if texts else 0.0
                
                plates_info.append({
                    'bbox': (x1, y1, x2, y2),
                    'detection_conf': conf,
                    'plate_image': plate_img,
                    'ocr_results': texts,
                    'plate_text': plate_text,
                    'ocr_confidence': float(avg_ocr_conf)
                })
        
        return plates_info
    
    def set_confidence_threshold(self, threshold: float):
        """신뢰도 임계값 변경"""
        self.confidence_threshold = threshold
    
    def get_model_info(self) -> Dict:
        """모델 정보 반환"""
        return {
            'device': self.device,
            'confidence_threshold': self.confidence_threshold,
            'model_type': 'YOLO + EasyOCR'
        }


if __name__ == "__main__":
    
    # 모델 경로 설정
    PROJECT_ROOT = Path(__file__).parent.parent
    print(PROJECT_ROOT)
    model_path = PROJECT_ROOT / "models" / "kr_license_plate_detector.pt"
    
    # 폰트 설정
    setup_korean_font()
    
    # 검출기 초기화
    detector = LicensePlateDetector(
        model_path=str(model_path),
        device='cuda',
        confidence_threshold=0.25
    )
    
    # 테스트 이미지 경로
    TEST_IMG_DIR = PROJECT_ROOT / 'test_data' / 'ocr_image'
    test_images = list(TEST_IMG_DIR.rglob('*.png'))[:2]
    
    print(f"📸 테스트 이미지: {len(test_images)}개\n")
    
    for img_path in test_images:
        print(f"\n{'='*60}")
        print(f"📷 {img_path.name}")
        print('='*60)
        
        # 이미지 읽기
        frame = cv2.imread(str(img_path))
        if frame is None:
            print(f"❌ 이미지를 읽을 수 없습니다: {img_path}")
            continue
        
        # Detection + OCR
        plates = detector.detect(frame)
        
        if plates:
            print(f"✅ {len(plates)}개 번호판 탐지 및 인식!")
            
            # 결과 시각화
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            fig, axes = plt.subplots(1, len(plates) + 1, 
                                     figsize=(6 * (len(plates) + 1), 6))
            if len(plates) == 1:
                axes = [axes[0], axes[1]]
            
            # 원본 + 박스
            img_display = img_rgb.copy()
            for plate in plates:
                x1, y1, x2, y2 = plate['bbox']
                cv2.rectangle(img_display, (x1, y1), (x2, y2), (0, 255, 0), 3)
                
                # 텍스트 표시
                text = plate['plate_text'] if plate['plate_text'] else "인식실패"
                cv2.putText(img_display, text, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            axes[0].imshow(img_display)
            axes[0].set_title('전체 이미지', fontsize=12, weight='bold')
            axes[0].axis('off')
            
            # 각 번호판 크롭 + OCR 결과
            for i, plate in enumerate(plates):
                plate_img_rgb = cv2.cvtColor(plate['plate_image'], cv2.COLOR_BGR2RGB)
                
                axes[i + 1].imshow(plate_img_rgb)
                title = f"번호판 {i+1}\n"
                title += f"인식: {plate['plate_text']}\n" if plate['plate_text'] else "인식 실패\n"
                title += f"신뢰도: {plate['ocr_confidence']:.2%}"
                
                axes[i + 1].set_title(title, fontsize=11, weight='bold',
                                     color='green' if plate['plate_text'] else 'red')
                axes[i + 1].axis('off')
                
                # 콘솔 출력
                print(f"\n  번호판 {i+1}:")
                print(f"    위치: {plate['bbox']}")
                print(f"    탐지 신뢰도: {plate['detection_conf']:.2%}")
                print(f"    인식 결과: '{plate['plate_text']}'")
                print(f"    OCR 신뢰도: {plate['ocr_confidence']:.2%}")
                
                if plate['ocr_results']:
                    print(f"    상세:")
                    for j, ocr in enumerate(plate['ocr_results'], 1):
                        print(f"      {j}. '{ocr['text']}' ({ocr['confidence']:.2%})")
            
            plt.tight_layout()
            plt.show()
            
        else:
            print("❌ 번호판을 탐지하지 못했습니다.")
            
            # 원본 이미지만 표시
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            plt.figure(figsize=(10, 6))
            plt.imshow(img_rgb)
            plt.title('탐지 실패', fontsize=14, color='red', weight='bold')
            plt.axis('off')
            plt.show()
    
    print("\n" + "=" * 60)
    print("✅ 모든 테스트 완료!")
    print("=" * 60)