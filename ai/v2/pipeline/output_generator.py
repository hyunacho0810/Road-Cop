"""
산출물 생성기

4개 산출물:
1. 위반 순간 이미지
2. 10초 영상 (앞 5초 + 뒤 5초)
3. 차량 확대 + 동승자 마스킹 이미지
4. 번호판 확대 이미지
5. JSON 메타데이터
"""
import cv2
import numpy as np
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import easyocr


class OutputGenerator:
    """
    위반 산출물 생성
    """
    
    def __init__(self,
                 output_dir: str = "outputs/violations",
                 fps: float = 15.0):
        """
        Args:
            output_dir: 출력 디렉토리
            fps: 프레임 레이트
        """
        self.output_dir = Path(output_dir)
        self.fps = fps
        
        # 출력 디렉토리 생성
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "videos").mkdir(exist_ok=True)
        (self.output_dir / "crops").mkdir(exist_ok=True)
        (self.output_dir / "json").mkdir(exist_ok=True)
        
        # OCR 초기화 (번호판 인식용)
        try:
            self.ocr_reader = easyocr.Reader(['ko', 'en'], gpu=True)
            print("✓ EasyOCR 초기화 완료")
        except:
            self.ocr_reader = None
            print("⚠️  EasyOCR 초기화 실패 (번호판 인식 비활성화)")
        
        print(f"📁 OutputGenerator 초기화")
        print(f"  - Output dir: {self.output_dir}")
    
    def generate_all_outputs(self,
                            violation_event: Dict,
                            violation_frame: np.ndarray,
                            clip_frames: List[np.ndarray],
                            violation_track_id: int = None) -> Dict:
        """
        모든 산출물 생성

        Args:
            violation_event: 위반 이벤트 정보
            violation_frame: 위반 순간 프레임
            clip_frames: 10초 영상 프레임들
            violation_track_id: 위반 차량 track ID (블러 처리에 사용)

        Returns:
            output_paths: 생성된 파일 경로들
        """
        track_id = violation_event['track_id']
        violation_type = violation_event['violation_type']
        frame_idx = violation_event['frame_idx']
        bbox = violation_event['bbox']

        if violation_track_id is None:
            violation_track_id = track_id
        
        # 파일명 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = f"violation_{track_id}_{violation_type}_{timestamp}"
        
        output_paths = {}
        
        # 1. 위반 순간 이미지
        violation_image_path = self._save_violation_image(
            violation_frame, bbox, prefix
        )
        output_paths['violation_image'] = str(violation_image_path)
        
        # 2. 10초 영상 (다른 차량 블러 처리)
        video_path = self._save_video_clip(
            clip_frames, prefix, violation_bbox=bbox
        )
        output_paths['video_clip'] = str(video_path)
        
        # 3. 차량 확대 + 동승자 마스킹
        vehicle_crop_path = self._save_vehicle_crop_with_mask(
            violation_frame, bbox, prefix
        )
        output_paths['vehicle_crop'] = str(vehicle_crop_path)
        
        # 4. 번호판 확대 + 인식
        plate_crop_path, plate_number = self._save_plate_crop(
            violation_frame, bbox, prefix
        )
        output_paths['plate_crop'] = str(plate_crop_path)
        
        # 5. JSON 메타데이터
        json_path = self._save_json_metadata(
            violation_event, plate_number, output_paths, prefix
        )
        output_paths['json'] = str(json_path)
        
        return output_paths
    
    def _save_violation_image(self,
                             frame: np.ndarray,
                             bbox: List[float],
                             prefix: str) -> Path:
        """
        1. 위반 순간 이미지 저장
        """
        # bbox 그리기
        img = frame.copy()
        x1, y1, x2, y2 = [int(v) for v in bbox]
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 3)
        
        # 저장
        output_path = self.output_dir / "images" / f"{prefix}_violation.jpg"
        cv2.imwrite(str(output_path), img)
        
        return output_path
    
    def _save_video_clip(self,
                        frames: List[np.ndarray],
                        prefix: str,
                        violation_bbox: List[float] = None) -> Path:
        """
        2. 10초 영상 저장 (앞 5초 + 뒤 5초)
        위반 차량 외 다른 차량들은 블러 처리

        Args:
            frames: 프레임 리스트
            prefix: 파일명 prefix
            violation_bbox: 위반 차량 bbox [x1, y1, x2, y2]
        """
        if len(frames) == 0:
            print("⚠️  영상 프레임이 없습니다")
            return None

        output_path = self.output_dir / "videos" / f"{prefix}_clip.mp4"

        # 비디오 writer
        h, w = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(str(output_path), fourcc, self.fps, (w, h))

        print(f"🎬 영상 생성 중 (블러 처리 적용)...")

        for frame in frames:
            # 블러 처리된 프레임 생성
            processed_frame = self._apply_privacy_blur(frame, violation_bbox)
            writer.write(processed_frame)

        writer.release()

        return output_path

    def _apply_privacy_blur(self, frame: np.ndarray, violation_bbox: List[float]) -> np.ndarray:
        """
        프라이버시 보호: 위반 차량 외 모든 영역 블러 처리

        Args:
            frame: 원본 프레임
            violation_bbox: 위반 차량 bbox [x1, y1, x2, y2] (블러 안함)

        Returns:
            blurred_frame: 블러 처리된 프레임
        """
        if violation_bbox is None:
            return frame

        # 전체 프레임 블러 처리
        blurred = cv2.GaussianBlur(frame, (51, 51), 0)

        # 위반 차량 영역만 원본 복원
        x1, y1, x2, y2 = [int(v) for v in violation_bbox]

        # 경계 체크
        h, w = frame.shape[:2]
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)

        # 위반 차량 영역만 원본으로 복사
        blurred[y1:y2, x1:x2] = frame[y1:y2, x1:x2]

        return blurred
    
    def _save_vehicle_crop_with_mask(self,
                                    frame: np.ndarray,
                                    bbox: List[float],
                                    prefix: str) -> Path:
        """
        3. 차량 확대 + 동승자 마스킹 (왼쪽 위 1/4 흰색)
        """
        x1, y1, x2, y2 = [int(v) for v in bbox]
        
        # 경계 체크
        h, w = frame.shape[:2]
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)
        
        # 차량 영역 crop
        vehicle_crop = frame[y1:y2, x1:x2].copy()
        
        if vehicle_crop.size == 0:
            print("⚠️  차량 영역이 비어있습니다")
            return None
        
        # 동승자 마스킹: 왼쪽 위 1/4 흰색
        crop_h, crop_w = vehicle_crop.shape[:2]
        mask_h = crop_h // 2
        mask_w = crop_w // 2
        
        vehicle_crop[0:mask_h, 0:mask_w] = 255  # 흰색
        
        # 저장
        output_path = self.output_dir / "crops" / f"{prefix}_vehicle_masked.jpg"
        cv2.imwrite(str(output_path), vehicle_crop)
        
        return output_path
    
    def _save_plate_crop(self,
                        frame: np.ndarray,
                        bbox: List[float],
                        prefix: str) -> Tuple[Optional[Path], Optional[str]]:
        """
        4. 번호판 확대 + 인식
        
        Returns:
            (crop_path, plate_number)
        """
        x1, y1, x2, y2 = [int(v) for v in bbox]
        
        # 경계 체크
        h, w = frame.shape[:2]
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)
        
        # 차량 영역
        vehicle_crop = frame[y1:y2, x1:x2]
        
        if vehicle_crop.size == 0:
            return None, None
        
        # 번호판 위치 추정: 차량 하단 1/4 영역
        crop_h = vehicle_crop.shape[0]
        plate_region = vehicle_crop[int(crop_h * 0.75):crop_h, :]
        
        # 번호판 인식
        plate_number = None
        if self.ocr_reader is not None:
            try:
                results = self.ocr_reader.readtext(plate_region, detail=0)
                if results:
                    plate_number = ' '.join(results)
                    print(f"  📋 번호판 인식: {plate_number}")
            except Exception as e:
                print(f"  ⚠️  번호판 인식 실패: {e}")
        
        # 번호판 영역 저장
        output_path = self.output_dir / "crops" / f"{prefix}_plate.jpg"
        cv2.imwrite(str(output_path), plate_region)
        
        return output_path, plate_number
    
    def _save_json_metadata(self,
                           violation_event: Dict,
                           plate_number: Optional[str],
                           output_paths: Dict,
                           prefix: str) -> Path:
        """
        5. JSON 메타데이터 저장
        """
        metadata = {
            'violation_info': {
                'track_id': violation_event['track_id'],
                'violation_type': int(violation_event['violation_type']),
                'violation_name': self._get_violation_name(violation_event['violation_type']),
                'frame_idx': violation_event['frame_idx'],
                'timestamp': violation_event.get('timestamp', 0),
                'bbox': violation_event['bbox'],
                'confidence': violation_event['confidence']
            },
            'vehicle_info': {
                'plate_number': plate_number,
                'vehicle_class': violation_event.get('vehicle_class', 'unknown')
            },
            'metadata': violation_event.get('metadata', {}),
            'outputs': output_paths,
            'created_at': datetime.now().isoformat()
        }
        
        # 저장
        output_path = self.output_dir / "json" / f"{prefix}_metadata.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        return output_path
    
    def _get_violation_name(self, violation_type: int) -> str:
        """위반 타입 이름"""
        names = {
            0: "정상",
            1: "방향지시등 불이행",
            2: "실선구간 차선변경",
            3: "동시 차로변경",
            4: "차선 물기",
            5: "2개 차로 연속변경",
            6: "정체구간 차선변경",
            7: "안전거리 미확보 차선변경",
            8: "꼬리물기"
        }
        return names.get(violation_type, "알 수 없음")


if __name__ == "__main__":
    # 테스트
    generator = OutputGenerator(output_dir="test_outputs")
    
    # 더미 데이터
    violation_event = {
        'track_id': 1,
        'violation_type': 8,
        'frame_idx': 120,
        'timestamp': 8.0,
        'bbox': [100, 200, 300, 400],
        'confidence': 0.95,
        'metadata': {'dwell_time': 8.5}
    }
    
    # 더미 프레임
    violation_frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)
    clip_frames = [np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8) for _ in range(150)]
    
    # 산출물 생성
    output_paths = generator.generate_all_outputs(
        violation_event,
        violation_frame,
        clip_frames
    )
    
    print("\n생성된 파일:")
    for key, path in output_paths.items():
        print(f"  {key}: {path}")