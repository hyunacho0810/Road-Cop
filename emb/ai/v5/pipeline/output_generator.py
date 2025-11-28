"""
산출물 생성기

5개 산출물:
1. 위반 순간 이미지
2. 4초 영상 (앞 2초 + 뒤 2초)
3. 차량 확대 + 동승자 마스킹 이미지
4. 번호판 확대 이미지 (YOLO 검출)
5. JSON 메타데이터 (번호판 번호 포함)
"""
import cv2
import numpy as np
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from ultralytics import YOLO
import sys

# detection_ocr.py import를 위한 경로 추가
sys.path.append(str(Path(__file__).parent))
from detection_ocr import LicensePlateDetector


class OutputGenerator:
    """
    위반 산출물 생성
    """

    def __init__(self,
                 output_dir: str = "outputs/violations",
                 fps: float = 15.0,
                 license_plate_model_path: str = None,
                 device: str = 'cuda',
                 plate_conf_threshold: float = 0.1):
        """
        Args:
            output_dir: 출력 디렉토리
            fps: 프레임 레이트
            license_plate_model_path: 번호판 검출 모델 경로
            device: 'cuda' or 'cpu'
            plate_conf_threshold: 번호판 검출 신뢰도 임계값
        """
        self.output_dir = Path(output_dir)
        self.fps = fps

        # 출력 디렉토리 생성
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "videos").mkdir(exist_ok=True)
        (self.output_dir / "crops").mkdir(exist_ok=True)
        (self.output_dir / "crops" / "vehicle").mkdir(exist_ok=True)  # 차량 확대 이미지
        (self.output_dir / "crops" / "plate").mkdir(exist_ok=True)     # 번호판 이미지
        (self.output_dir / "json").mkdir(exist_ok=True)

        # 번호판 검출기 초기화
        self.plate_detector = None
        if license_plate_model_path:
            try:
                self.plate_detector = LicensePlateDetector(
                    model_path=license_plate_model_path,
                    device=device,
                    confidence_threshold=plate_conf_threshold
                )
                print("✓ 번호판 검출기 초기화 완료")
            except Exception as e:
                print(f"⚠️  번호판 검출기 초기화 실패: {e}")
                self.plate_detector = None

        print(f"📁 OutputGenerator 초기화")
        print(f"  - Output dir: {self.output_dir}")
    
    def generate_all_outputs(self,
                            violation_event: Dict,
                            violation_frame: np.ndarray,
                            clip_frames: List[np.ndarray],
                            clip_tracks: List[List] = None,
                            violation_track_id: int = None) -> Dict:
        """
        모든 산출물 생성

        Args:
            violation_event: 위반 이벤트 정보
            violation_frame: 위반 순간 프레임
            clip_frames: 4초 영상 프레임들
            clip_tracks: 각 프레임의 track 정보
            violation_track_id: 위반 차량 track ID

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

        # 2. 4초 영상
        video_path = self._save_video_clip(
            clip_frames, clip_tracks, violation_track_id, prefix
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
        output_paths['plate_number'] = plate_number  # 🔑 OCR 인식 번호판 번호 추가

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
        1. 위반 순간 이미지 저장 (선명한 원본에 빨간 bbox 표시)
        """
        # 원본 프레임 복사
        result = frame.copy()

        # bbox 좌표 정수 변환
        x1, y1, x2, y2 = [int(v) for v in bbox]

        # 경계 체크
        h, w = frame.shape[:2]
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)

        # 위반 차량에 빨간 bbox 그리기
        cv2.rectangle(result, (x1, y1), (x2, y2), (0, 0, 255), 3)

        # 저장
        output_path = self.output_dir / "images" / f"{prefix}_violation.jpg"
        cv2.imwrite(str(output_path), result)

        return output_path
    
    def _save_video_clip(self,
                        frames: List[np.ndarray],
                        tracks_list: List[List],
                        violation_track_id: int,
                        prefix: str) -> Path:
        """
        2. 4초 영상 저장 (앞 2초 + 뒤 2초) - 위반 차량에 빨간 bbox 표시

        Args:
            frames: 프레임 리스트
            tracks_list: 각 프레임의 track 정보
            violation_track_id: 위반 차량 track ID
            prefix: 파일명 prefix
        """
        if len(frames) == 0:
            print("⚠️  영상 프레임이 없습니다")
            return None

        output_path = self.output_dir / "videos" / f"{prefix}_clip.mp4"

        # 비디오 writer
        h, w = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(str(output_path), fourcc, self.fps, (w, h))

        print(f"🎬 영상 생성 중...")

        # tracks_list가 없으면 빈 리스트로 채움
        if tracks_list is None:
            tracks_list = [[] for _ in frames]

        # frames와 tracks_list 길이 맞추기
        while len(tracks_list) < len(frames):
            tracks_list.append([])

        for frame, tracks in zip(frames, tracks_list):
            # 프레임 복사
            output_frame = frame.copy()

            # 위반 차량 찾아서 빨간 bbox 그리기
            for track in tracks:
                # track이 dict인지 객체인지 확인
                if isinstance(track, dict):
                    track_id = track['track_id']
                    bbox = track['bbox']
                else:
                    track_id = track.track_id
                    bbox = track.bbox

                # 위반 차량인 경우만 빨간 bbox 그리기
                if track_id == violation_track_id:
                    x1, y1, x2, y2 = [int(v) for v in bbox]

                    # 경계 체크
                    x1 = max(0, x1)
                    y1 = max(0, y1)
                    x2 = min(w, x2)
                    y2 = min(h, y2)

                    # 빨간색 bbox
                    cv2.rectangle(output_frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                    break

            writer.write(output_frame)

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

        # 🔑 bbox 확장: 더 선명한 차량 이미지를 위해 주변 영역 포함 (50% 패딩)
        h, w = frame.shape[:2]
        bbox_w = x2 - x1
        bbox_h = y2 - y1

        pad_w = int(bbox_w * 0.5)  # 좌우 50% 확장
        pad_h = int(bbox_h * 0.5)  # 상하 50% 확장

        x1_expanded = max(0, x1 - pad_w)
        y1_expanded = max(0, y1 - pad_h)
        x2_expanded = min(w, x2 + pad_w)
        y2_expanded = min(h, y2 + pad_h)

        # 확장된 차량 영역 crop
        vehicle_crop = frame[y1_expanded:y2_expanded, x1_expanded:x2_expanded].copy()

        if vehicle_crop.size == 0:
            print("⚠️  차량 영역이 비어있습니다")
            return None
        
        # 동승자 마스킹: 왼쪽 위 1/4 흰색
        crop_h, crop_w = vehicle_crop.shape[:2]
        mask_h = crop_h // 2
        mask_w = crop_w // 2
        
        vehicle_crop[0:mask_h, 0:mask_w] = 255  # 흰색
        
        # 저장
        output_path = self.output_dir / "crops" / "vehicle" / f"{prefix}_vehicle_masked.jpg"
        cv2.imwrite(str(output_path), vehicle_crop)
        
        return output_path
    
    def _save_plate_crop(self,
                        frame: np.ndarray,
                        bbox: List[float],
                        prefix: str) -> Tuple[Optional[Path], Optional[str]]:
        """
        4. 번호판 확대 + 인식 (YOLO 검출 -> OCR)

        Returns:
            (crop_path, plate_number)
        """
        x1, y1, x2, y2 = [int(v) for v in bbox]

        # 🔑 bbox 확장: 번호판 검출을 위해 차량 주변 영역도 포함 (50% 패딩)
        h, w = frame.shape[:2]
        bbox_w = x2 - x1
        bbox_h = y2 - y1

        pad_w = int(bbox_w * 0.5)  # 좌우 50% 확장
        pad_h = int(bbox_h * 0.5)  # 상하 50% 확장

        x1_expanded = max(0, x1 - pad_w)
        y1_expanded = max(0, y1 - pad_h)
        x2_expanded = min(w, x2 + pad_w)
        y2_expanded = min(h, y2 + pad_h)

        # 확장된 차량 영역 crop (더 선명함)
        vehicle_crop = frame[y1_expanded:y2_expanded, x1_expanded:x2_expanded]

        if vehicle_crop.size == 0:
            print("  ⚠️  차량 영역이 비어있습니다")
            return None, None

        print(f"  📐 차량 crop 크기: {vehicle_crop.shape[1]}x{vehicle_crop.shape[0]} (원본 bbox 대비 확장됨)")

        # 🔍 디버그: 차량 crop 이미지 저장
        debug_vehicle_path = self.output_dir / "crops" / "debug" / f"{prefix}_vehicle_for_plate.jpg"
        debug_vehicle_path.parent.mkdir(exist_ok=True)
        cv2.imwrite(str(debug_vehicle_path), vehicle_crop)
        print(f"  🔍 디버그: 차량 crop 저장됨 -> {debug_vehicle_path}")

        plate_crop = None
        plate_number = None

        # YOLO 번호판 검출 사용
        if self.plate_detector is not None:
            try:
                print(f"  🔍 번호판 검출기 confidence threshold: {self.plate_detector.confidence_threshold}")

                # 확장된 차량 이미지에서 번호판 검출 + OCR
                plates = self.plate_detector.detect(vehicle_crop)

                print(f"  🔍 검출된 번호판 개수: {len(plates)}")

                if plates:
                    # 가장 높은 confidence를 가진 번호판 선택
                    best_plate = max(plates, key=lambda p: p['detection_conf'])

                    # 번호판 영역 crop
                    plate_crop = best_plate['plate_image']
                    plate_number = best_plate['plate_text'] if best_plate['plate_text'] else None

                    print(f"  📋 번호판 검출 성공")
                    print(f"    - 검출 신뢰도: {best_plate['detection_conf']:.2%}")
                    if plate_number:
                        print(f"    - 인식 결과: '{plate_number}'")
                        print(f"    - OCR 신뢰도: {best_plate['ocr_confidence']:.2%}")
                    else:
                        print(f"    - OCR 인식 실패")
                else:
                    print("  ⚠️  번호판 검출 실패 (탐지되지 않음)")

            except Exception as e:
                print(f"  ⚠️  번호판 검출/인식 실패: {e}")
        else:
            print("  ⚠️  번호판 검출기가 초기화되지 않았습니다")

        # 번호판 이미지 저장
        output_path = self.output_dir / "crops" / "plate" / f"{prefix}_plate.jpg"
        if plate_crop is not None:
            cv2.imwrite(str(output_path), plate_crop)
        else:
            # 🔑 검출 실패 시 Fallback: 차량 하단 1/3 영역을 번호판으로 사용
            print("  ⚠️  번호판 검출 실패 -> Fallback: 차량 하단 1/3 영역 사용")
            h = vehicle_crop.shape[0]
            fallback_plate = vehicle_crop[int(h * 0.66):, :]  # 하단 1/3

            if fallback_plate.size > 0:
                cv2.imwrite(str(output_path), fallback_plate)
                print(f"  ✅ Fallback 번호판 이미지 저장: {output_path.name}")
            else:
                print("  ❌ Fallback도 실패 (차량 영역이 너무 작음)")
                return None, None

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
            1: "실선구간 차선변경",
            2: "동시 차로변경",
            3: "차선 물기",
            4: "2개 차로 연속변경",
            5: "중앙선 침범",
            6: "정지선 침범",
            7: "꼬리물기"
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