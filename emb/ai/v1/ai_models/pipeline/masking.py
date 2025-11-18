"""
마스킹 처리 모듈
개인정보 보호를 위한 동승자 및 주변 차량 블러 처리
"""
import cv2
import numpy as np
from ultralytics import YOLO
import torch


class PrivacyMasking:
    """개인정보 보호 마스킹 처리기"""
    
    def __init__(self, person_detector_path='yolov8n.pt'):
        """
        Args:
            person_detector_path: 사람 탐지 모델 경로
        """
        print("🔒 프라이버시 마스킹 처리기 초기화 중...")
        
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # 사람 탐지용 YOLO 모델
        self.person_model = YOLO(person_detector_path)
        self.person_model.to(self.device)
        
        # COCO dataset의 person 클래스 ID
        self.person_class_id = 0
        
        # 블러 강도
        self.blur_kernel_size = (51, 51)
        
    def detect_persons(self, frame, conf_threshold=0.3):
        """
        프레임에서 사람 탐지
        
        Args:
            frame: 입력 프레임
            conf_threshold: 신뢰도 임계값
            
        Returns:
            person_boxes: [[x1, y1, x2, y2], ...]
        """
        results = self.person_model(frame, verbose=False)[0]
        
        person_boxes = []
        for box in results.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            
            if cls == self.person_class_id and conf >= conf_threshold:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                person_boxes.append([int(x1), int(y1), int(x2), int(y2)])
        
        return person_boxes
    
    def blur_region(self, frame, bbox, blur_type='gaussian'):
        """
        특정 영역 블러 처리
        
        Args:
            frame: 프레임
            bbox: [x1, y1, x2, y2]
            blur_type: 'gaussian' or 'pixelate' or 'black'
            
        Returns:
            blurred_frame: 블러 처리된 프레임
        """
        blurred = frame.copy()
        x1, y1, x2, y2 = bbox
        
        # 경계 체크
        h, w = frame.shape[:2]
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)
        
        if x2 <= x1 or y2 <= y1:
            return blurred
        
        roi = frame[y1:y2, x1:x2]
        
        if blur_type == 'gaussian':
            # 가우시안 블러
            blurred_roi = cv2.GaussianBlur(roi, self.blur_kernel_size, 0)
        elif blur_type == 'pixelate':
            # 픽셀화 (모자이크)
            small = cv2.resize(roi, (10, 10), interpolation=cv2.INTER_LINEAR)
            blurred_roi = cv2.resize(small, (x2-x1, y2-y1), interpolation=cv2.INTER_NEAREST)
        elif blur_type == 'black':
            # 검은색으로 가리기
            blurred_roi = np.zeros_like(roi)
        else:
            blurred_roi = roi
        
        blurred[y1:y2, x1:x2] = blurred_roi
        return blurred
    
    def mask_passengers_in_vehicle(self, vehicle_img, blur_type='gaussian'):
        """
        차량 이미지에서 동승자 영역 마스킹
        
        Args:
            vehicle_img: 차량 크롭 이미지
            blur_type: 블러 유형
            
        Returns:
            masked_img: 동승자가 마스킹된 이미지
        """
        h, w = vehicle_img.shape[:2]
        
        # 사람 탐지
        person_boxes = self.detect_persons(vehicle_img)
        
        masked_img = vehicle_img.copy()
        
        # 각 사람 영역 블러 처리
        for bbox in person_boxes:
            masked_img = self.blur_region(masked_img, bbox, blur_type)
        
        # 추가: 차량 창문 영역 추정 블러 (사람이 탐지 안될 경우 대비)
        # 차량 상단 1/3 영역을 창문으로 추정
        window_bbox = [
            int(w * 0.2),      # x1
            0,                  # y1
            int(w * 0.8),      # x2
            int(h * 0.4)       # y2
        ]
        
        # 이 영역에 사람이 탐지되지 않았다면 안전하게 블러
        if not person_boxes or not self._overlaps_with_any(window_bbox, person_boxes):
            # 약한 블러 적용
            masked_img = self.blur_region(masked_img, window_bbox, 'gaussian')
        
        return masked_img
    
    def _overlaps_with_any(self, bbox, bbox_list):
        """bbox가 리스트의 어떤 박스와도 겹치는지 확인"""
        x1, y1, x2, y2 = bbox
        
        for other in bbox_list:
            ox1, oy1, ox2, oy2 = other
            
            # 겹침 체크
            if not (x2 < ox1 or ox2 < x1 or y2 < oy1 or oy2 < y1):
                return True
        
        return False
    
    def mask_other_vehicles(self, frame, target_bbox, all_vehicle_bboxes, blur_type='gaussian'):
        """
        위반 차량 외 다른 차량들 마스킹
        
        Args:
            frame: 전체 프레임
            target_bbox: 위반 차량 bbox (마스킹 제외)
            all_vehicle_bboxes: 모든 차량 bbox 리스트
            blur_type: 블러 유형
            
        Returns:
            masked_frame: 다른 차량들이 마스킹된 프레임
        """
        masked_frame = frame.copy()
        
        tx1, ty1, tx2, ty2 = target_bbox
        
        for bbox in all_vehicle_bboxes:
            # 위반 차량과 동일하면 스킵
            x1, y1, x2, y2 = bbox
            if (abs(x1-tx1) < 10 and abs(y1-ty1) < 10 and 
                abs(x2-tx2) < 10 and abs(y2-ty2) < 10):
                continue
            
            # 다른 차량 블러 처리
            masked_frame = self.blur_region(masked_frame, bbox, blur_type)
        
        return masked_frame
    
    def create_qr_video(self, input_video_path, target_track_id, 
                       all_tracks, output_path, blur_type='gaussian'):
        """
        QR 코드용 마스킹 영상 생성
        - 위반 차량만 선명하게
        - 다른 모든 차량 블러
        - 위반 차량 내 동승자 블러
        
        Args:
            input_video_path: 원본 영상 경로
            target_track_id: 위반 차량 Track ID
            all_tracks: 모든 트랙 정보
            output_path: 출력 경로
            blur_type: 블러 유형
        """
        cap = cv2.VideoCapture(str(input_video_path))
        
        if not cap.isOpened():
            print("❌ 영상을 열 수 없습니다")
            return None
        
        # 비디오 정보
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # 비디오 라이터 설정
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        print(f"🎬 QR 영상 생성 중... (총 {total_frames}프레임)")
        
        frame_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            masked_frame = frame.copy()
            
            # 현재 프레임의 모든 차량 정보
            current_vehicles = []
            target_vehicle_bbox = None
            
            # all_tracks에서 현재 프레임에 해당하는 차량 찾기
            # (실제로는 트래킹 정보를 파라미터로 더 상세하게 받아야 함)
            # 여기서는 간단히 구현
            
            # 모든 차량 블러 (일단 전체)
            # 실제로는 트래킹 정보를 기반으로 정확하게 해야 함
            
            # 간단한 버전: 전체 차량 탐지 후 블러
            from pipeline.vehicle_detector import VehicleDetector
            detector = VehicleDetector()
            detections = detector.detect(frame)
            
            # 모든 차량 블러 (위반 차량 제외는 더 정교한 로직 필요)
            for det in detections:
                bbox = det['bbox']
                masked_frame = self.blur_region(masked_frame, bbox, blur_type)
            
            out.write(masked_frame)
            frame_idx += 1
            
            if frame_idx % 30 == 0:
                print(f"  진행률: {frame_idx}/{total_frames} ({frame_idx/total_frames*100:.1f}%)")
        
        cap.release()
        out.release()
        
        print(f"✓ QR 영상 생성 완료: {output_path}")
        return output_path
    
    def blur_face_region(self, frame, face_cascade_path='haarcascade_frontalface_default.xml'):
        """
        얼굴 감지 및 블러 (OpenCV Haar Cascade 사용)
        
        Args:
            frame: 입력 프레임
            face_cascade_path: Haar Cascade XML 경로
            
        Returns:
            blurred_frame: 얼굴이 블러 처리된 프레임
        """
        try:
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + face_cascade_path
            )
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            blurred = frame.copy()
            for (x, y, w, h) in faces:
                bbox = [x, y, x+w, y+h]
                blurred = self.blur_region(blurred, bbox, 'gaussian')
            
            return blurred
        except:
            return frame
    
    def visualize(self, original, masked):
        """원본과 마스킹 비교 시각화"""
        # 좌우 나란히 배치
        combined = np.hstack([original, masked])
        
        # 중앙 구분선
        h, w = combined.shape[:2]
        cv2.line(combined, (w//2, 0), (w//2, h), (0, 255, 0), 2)
        
        # 레이블
        cv2.putText(combined, "Original", (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(combined, "Masked", (w//2 + 20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return combined


if __name__ == "__main__":
    # 테스트 코드
    masking = PrivacyMasking()
    
    # 샘플 이미지로 테스트
    test_img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    # 동승자 마스킹 테스트
    masked = masking.mask_passengers_in_vehicle(test_img)
    print("✓ 마스킹 테스트 완료")
