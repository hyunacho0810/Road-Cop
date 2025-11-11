"""
영상 클립 추출 모듈
위반 발생 시점의 영상 클립 저장 및 썸네일 생성
"""
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime
from collections import deque
import json


class VideoClipExtractor:
    """영상 클립 및 썸네일 추출기"""
    
    def __init__(self, 
                 buffer_size=45,        # 3초 전후 (15fps 기준)
                 output_dir='outputs/violations',
                 fps=15):
        """
        Args:
            buffer_size: 버퍼 크기 (프레임 수)
            output_dir: 저장 디렉토리
            fps: 프레임레이트
        """
        print("🎬 영상 클립 추출기 초기화 중...")
        
        self.buffer_size = buffer_size
        self.fps = fps
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 프레임 버퍼 (최근 N 프레임 유지)
        self.frame_buffer = deque(maxlen=buffer_size)
        
        # 메타데이터 저장용
        self.metadata_file = self.output_dir / 'metadata.json'
        self.metadata = self._load_metadata()
        
    def _load_metadata(self):
        """메타데이터 로드"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_metadata(self):
        """메타데이터 저장"""
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, indent=2, ensure_ascii=False, fp=f)
    
    def add_frame(self, frame, frame_number, timestamp=None):
        """
        프레임 버퍼에 추가
        
        Args:
            frame: 프레임 이미지
            frame_number: 프레임 번호
            timestamp: 타임스탬프 (선택)
        """
        self.frame_buffer.append({
            'frame': frame.copy(),
            'frame_number': frame_number,
            'timestamp': timestamp or datetime.now()
        })
    
    def extract_clip(self, violation_info, extra_frames_after=60):
        """
        위반 발생 시점의 클립 추출
        
        Args:
            violation_info: 위반 정보 딕셔너리
            extra_frames_after: 위반 후 추가 프레임 수
            
        Returns:
            clip_path: 저장된 클립 경로
            thumbnail_path: 썸네일 경로
            violation_code: 고유 위반 코드
        """
        violation_frame = violation_info['frame']
        track_id = violation_info['track_id']
        violation_type = violation_info['type'].value
        
        # 고유 위반 코드 생성
        timestamp = datetime.now()
        violation_code = self._generate_violation_code(timestamp, track_id)
        
        # 클립 추출 범위 결정
        clip_frames = list(self.frame_buffer)
        
        # 위반 시점 이후 추가 프레임 수집을 위한 임시 버퍼
        after_buffer = []
        
        # 비디오 파일명
        clip_filename = f"{violation_code}_clip.mp4"
        clip_path = self.output_dir / clip_filename
        
        # 비디오 라이터 설정
        if clip_frames:
            frame_h, frame_w = clip_frames[0]['frame'].shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(clip_path), fourcc, self.fps, (frame_w, frame_h))
            
            # 버퍼의 모든 프레임 쓰기
            for frame_data in clip_frames:
                out.write(frame_data['frame'])
            
            out.release()
            print(f"✓ 클립 저장: {clip_path}")
        else:
            clip_path = None
            print("⚠️  버퍼에 프레임 없음")
        
        # 썸네일 생성 (위반 발생 프레임)
        thumbnail_path = None
        if clip_frames:
            # 마지막 프레임을 썸네일로 사용 (가장 최근 프레임)
            thumbnail_frame = clip_frames[-1]['frame']
            
            # 위반 차량 강조
            thumbnail_frame = self._annotate_thumbnail(
                thumbnail_frame, 
                violation_info
            )
            
            thumbnail_filename = f"{violation_code}_thumbnail.jpg"
            thumbnail_path = self.output_dir / thumbnail_filename
            cv2.imwrite(str(thumbnail_path), thumbnail_frame)
            print(f"✓ 썸네일 저장: {thumbnail_path}")
        
        # 메타데이터 저장
        self.metadata[violation_code] = {
            'violation_code': violation_code,
            'timestamp': timestamp.isoformat(),
            'track_id': track_id,
            'violation_type': violation_type,
            'description': violation_info['description'],
            'frame_number': violation_frame,
            'bbox': violation_info['bbox'],
            'clip_path': str(clip_path) if clip_path else None,
            'thumbnail_path': str(thumbnail_path) if thumbnail_path else None
        }
        self._save_metadata()
        
        return clip_path, thumbnail_path, violation_code
    
    def _generate_violation_code(self, timestamp, track_id):
        """
        고유 위반 코드 생성
        형식: YYYYMMDD_HHMMSS_TRACKID
        """
        time_str = timestamp.strftime("%Y%m%d_%H%M%S")
        return f"{time_str}_{track_id:04d}"
    
    def _annotate_thumbnail(self, frame, violation_info):
        """썸네일에 위반 정보 표시"""
        annotated = frame.copy()
        
        # 위반 차량 박스
        bbox = violation_info['bbox']
        x1, y1, x2, y2 = [int(v) for v in bbox]
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 3)
        
        # 위반 유형 텍스트
        violation_type = violation_info['type'].value
        cv2.putText(annotated, f"VIOLATION: {violation_type}",
                   (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7, (0, 0, 255), 2)
        
        # 타임스탬프
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(annotated, timestamp,
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                   0.8, (255, 255, 255), 2)
        
        # Track ID
        cv2.putText(annotated, f"Track ID: {violation_info['track_id']}",
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX,
                   0.7, (255, 255, 255), 2)
        
        return annotated
    
    def save_vehicle_image(self, frame, bbox, violation_code):
        """
        위반 차량 이미지만 별도 저장 (동승자 제외용)
        
        Args:
            frame: 전체 프레임
            bbox: 차량 바운딩 박스
            violation_code: 위반 코드
            
        Returns:
            vehicle_img_path: 저장된 이미지 경로
        """
        x1, y1, x2, y2 = [int(v) for v in bbox]
        
        # 경계 체크
        h, w = frame.shape[:2]
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)
        
        # 차량 크롭
        vehicle_img = frame[y1:y2, x1:x2]
        
        if vehicle_img.size == 0:
            return None
        
        # 저장
        vehicle_filename = f"{violation_code}_vehicle.jpg"
        vehicle_path = self.output_dir / vehicle_filename
        cv2.imwrite(str(vehicle_path), vehicle_img)
        
        print(f"✓ 차량 이미지 저장: {vehicle_path}")
        return vehicle_path
    
    def get_violation_data(self, violation_code):
        """위반 코드로 데이터 조회"""
        return self.metadata.get(violation_code)
    
    def list_violations(self, date=None, violation_type=None):
        """
        위반 목록 조회
        
        Args:
            date: 날짜 필터 (YYYY-MM-DD)
            violation_type: 위반 유형 필터
            
        Returns:
            list: 필터링된 위반 목록
        """
        violations = []
        
        for code, data in self.metadata.items():
            # 날짜 필터
            if date:
                violation_date = data['timestamp'].split('T')[0]
                if violation_date != date:
                    continue
            
            # 위반 유형 필터
            if violation_type:
                if data['violation_type'] != violation_type:
                    continue
            
            violations.append(data)
        
        return violations
    
    def cleanup_old_data(self, days=60):
        """
        오래된 데이터 삭제 (보관 기간 관리)
        
        Args:
            days: 보관 일수
        """
        current_time = datetime.now()
        codes_to_delete = []
        
        for code, data in self.metadata.items():
            violation_time = datetime.fromisoformat(data['timestamp'])
            age_days = (current_time - violation_time).days
            
            if age_days > days:
                # 파일 삭제
                if data['clip_path']:
                    clip_path = Path(data['clip_path'])
                    if clip_path.exists():
                        clip_path.unlink()
                
                if data['thumbnail_path']:
                    thumb_path = Path(data['thumbnail_path'])
                    if thumb_path.exists():
                        thumb_path.unlink()
                
                codes_to_delete.append(code)
                print(f"✓ 오래된 데이터 삭제: {code} (나이: {age_days}일)")
        
        # 메타데이터에서 제거
        for code in codes_to_delete:
            del self.metadata[code]
        
        if codes_to_delete:
            self._save_metadata()
            print(f"✓ 총 {len(codes_to_delete)}개 데이터 삭제 완료")


if __name__ == "__main__":
    # 테스트 코드
    extractor = VideoClipExtractor()
    
    # 샘플 프레임 추가
    for i in range(100):
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        extractor.add_frame(frame, i)
    
    # 샘플 위반 정보
    from abnormal_driving import ViolationType
    sample_violation = {
        'track_id': 1,
        'type': ViolationType.SOLID_LINE_CHANGE,
        'frame': 50,
        'bbox': [100, 100, 300, 300],
        'description': '테스트 위반'
    }
    
    clip_path, thumb_path, code = extractor.extract_clip(sample_violation)
    print(f"위반 코드: {code}")
