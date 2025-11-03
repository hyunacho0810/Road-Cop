"""
Road-Cop 메인 실행 파일
전체 파이프라인 통합 및 실행
"""
import cv2
import numpy as np
from pathlib import Path
import argparse
import time
from datetime import datetime

# 파이프라인 모듈 임포트
from pipeline.vehicle_detector import VehicleDetector
from pipeline.lane_detector_laneatt import LaneATTDetector
from pipeline.vehicle_tracking import VehicleTracker
from pipeline.abnormal_driving_improved import ImprovedAbnormalDetector
from pipeline.ocr_processor import LicensePlateDetector
from pipeline.video_clip_extract import VideoClipExtractor
from pipeline.masking import PrivacyMasking


class RoadCopPipeline:
    """Road-Cop 전체 파이프라인"""
    
    def __init__(self, 
                 vehicle_model_path='models/yolov8n.pt',
                 output_dir='outputs',
                 enable_ocr=True,
                 enable_masking=True,
                 fps=15):  # CCTV는 15fps로 입력됨
        """
        Args:
            vehicle_model_path: 차량 탐지 모델 경로
            output_dir: 출력 디렉토리
            enable_ocr: 번호판 인식 활성화 여부
            enable_masking: 마스킹 처리 활성화 여부
            fps: 프레임레이트
        """
        print("=" * 60)
        print("🚓 Road-Cop AI 교통 위반 탐지 시스템")
        print("=" * 60)
        
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 각 모듈 초기화
        print("\n[1/7] 차량 탐지기 초기화...")
        self.vehicle_detector = VehicleDetector(vehicle_model_path)
        
        print("\n[2/7] 차선 탐지기 초기화...")
        self.lane_detector = LaneATTDetector()
        
        print("\n[3/7] 차량 추적기 초기화...")
        self.tracker = VehicleTracker()
        
        print("\n[4/7] 비정상 주행 탐지기 초기화...")
        self.abnormal_detector = ImprovedAbnormalDetector()
        
        print("\n[5/7] 영상 클립 추출기 초기화...")
        self.clip_extractor = VideoClipExtractor(fps=fps)
        
        # 선택적 모듈
        self.enable_ocr = enable_ocr
        self.ocr_processor = None
        if enable_ocr:
            print("\n[6/7] 번호판 인식기 초기화...")
            try:
                self.ocr_processor = LicensePlateDetector()
            except Exception as e:
                print(f"⚠️  번호판 인식기 초기화 실패: {e}")
                self.enable_ocr = False
        
        self.enable_masking = enable_masking
        self.masking = None
        if enable_masking:
            print("\n[7/7] 프라이버시 마스킹 초기화...")
            try:
                self.masking = PrivacyMasking()
            except Exception as e:
                print(f"⚠️  마스킹 초기화 실패: {e}")
                self.enable_masking = False
        
        print("\n" + "=" * 60)
        print("✅ 모든 모듈 초기화 완료!")
        print("=" * 60 + "\n")
        
        # 통계
        self.total_violations = 0
        self.violation_by_type = {}
        
    def process_frame(self, frame, frame_number):
        """
        프레임 단위 처리
        
        Returns:
            dict: 처리 결과
        """
        results = {
            'frame_number': frame_number,
            'detections': [],
            'tracks': [],
            'lane_info': None,
            'violations': [],
            'processed_frame': frame.copy()
        }
        
        # 1. 차량 탐지
        detections = self.vehicle_detector.detect(frame)
        results['detections'] = detections
        
        # 2. 차량 추적
        active_tracks = self.tracker.update(detections)
        results['tracks'] = active_tracks
        
        # 3. 차선 탐지
        lane_result = self.lane_detector.detect(frame)
        results['lane_info'] = lane_result

        # 4. 비정상 주행 탐지
        violations = self.abnormal_detector.detect(
            active_tracks,
            lane_result,
            frame_image=frame
        )
        results['violations'] = violations
        
        # 6. 위반 발생 시 처리
        for violation in violations:
            self.process_violation(frame, violation, frame_number)
        
        # 7. 프레임 버퍼에 추가 (클립 추출용)
        self.clip_extractor.add_frame(frame, frame_number)
        
        return results
    
    def process_violation(self, frame, violation, frame_number):
        """위반 발생 시 처리"""
        self.total_violations += 1
        
        violation_type = violation['type'].value
        if violation_type not in self.violation_by_type:
            self.violation_by_type[violation_type] = 0
        self.violation_by_type[violation_type] += 1
        
        print(f"\n🚨 위반 감지! (프레임 {frame_number})")
        print(f"   유형: {violation_type}")
        print(f"   차량 ID: {violation['track_id']}")
        print(f"   설명: {violation['description']}")
        
        # 1. 영상 클립 추출
        clip_path, thumbnail_path, violation_code = self.clip_extractor.extract_clip(violation)
        print(f"   위반 코드: {violation_code}")
        
        # 2. 차량 이미지 저장
        vehicle_img_path = self.clip_extractor.save_vehicle_image(
            frame, 
            violation['bbox'], 
            violation_code
        )
        
        # 3. 번호판 인식 (선택)
        if self.enable_ocr and vehicle_img_path:
            try:
                x1, y1, x2, y2 = [int(v) for v in violation['bbox']]
                vehicle_img = frame[y1:y2, x1:x2]
                
                plate_result = self.ocr_processor.process_vehicle(vehicle_img)
                if plate_result['plate_text']:
                    print(f"   번호판: {plate_result['plate_text']} "
                          f"(신뢰도: {plate_result['ocr_conf']:.2f})")
                    
                    # 메타데이터에 번호판 정보 추가
                    violation_data = self.clip_extractor.get_violation_data(violation_code)
                    if violation_data:
                        violation_data['plate_number'] = plate_result['plate_text']
                        violation_data['plate_confidence'] = plate_result['ocr_conf']
            except Exception as e:
                print(f"   ⚠️  번호판 인식 오류: {e}")
        
        # 4. 동승자 마스킹 (선택)
        if self.enable_masking and vehicle_img_path:
            try:
                x1, y1, x2, y2 = [int(v) for v in violation['bbox']]
                vehicle_img = frame[y1:y2, x1:x2]
                
                masked_vehicle = self.masking.mask_passengers_in_vehicle(vehicle_img)
                
                masked_path = self.output_dir / 'violations' / f"{violation_code}_masked.jpg"
                cv2.imwrite(str(masked_path), masked_vehicle)
                print(f"   ✓ 마스킹 이미지 저장: {masked_path}")
            except Exception as e:
                print(f"   ⚠️  마스킹 처리 오류: {e}")
    
    def process_video(self, video_path, output_video=None, show_preview=False):
        """
        영상 파일 처리
        
        Args:
            video_path: 입력 영상 경로
            output_video: 출력 영상 경로 (None이면 저장 안함)
            show_preview: 실시간 프리뷰 표시 여부
        """
        video_path = Path(video_path)
        if not video_path.exists():
            print(f"❌ 영상 파일을 찾을 수 없습니다: {video_path}")
            return
        
        print(f"\n📹 영상 처리 시작: {video_path}")
        
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            print("❌ 영상을 열 수 없습니다")
            return
        
        # 영상 정보
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"   해상도: {width}x{height}")
        print(f"   FPS: {fps}")
        print(f"   총 프레임: {total_frames}")
        
        # 출력 비디오 설정
        out = None
        if output_video:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))
        
        frame_count = 0
        start_time = time.time()
        
        print("\n🎬 프레임 처리 중...")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # 프레임 처리
                results = self.process_frame(frame, frame_count)
                
                # 시각화
                vis_frame = self.visualize_results(frame, results)
                
                # 출력 비디오에 쓰기
                if out:
                    out.write(vis_frame)
                
                # 프리뷰 표시
                if show_preview:
                    cv2.imshow('Road-Cop Detection', vis_frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        print("\n⏹️  사용자에 의해 중단됨")
                        break
                
                # 진행률 표시
                if frame_count % 30 == 0:
                    elapsed = time.time() - start_time
                    fps_current = frame_count / elapsed
                    progress = (frame_count / total_frames) * 100
                    print(f"   프레임 {frame_count}/{total_frames} "
                          f"({progress:.1f}%) | "
                          f"처리 속도: {fps_current:.1f} FPS | "
                          f"위반: {self.total_violations}건")
        
        finally:
            cap.release()
            if out:
                out.release()
            if show_preview:
                cv2.destroyAllWindows()
        
        # 최종 통계
        elapsed = time.time() - start_time
        print("\n" + "=" * 60)
        print("✅ 영상 처리 완료!")
        print("=" * 60)
        print(f"처리 시간: {elapsed:.2f}초")
        print(f"평균 FPS: {frame_count/elapsed:.2f}")
        print(f"총 위반 건수: {self.total_violations}건")
        print("\n위반 유형별 통계:")
        for vtype, count in self.violation_by_type.items():
            print(f"  - {vtype}: {count}건")
        print("=" * 60 + "\n")
    
    def process_realtime(self, camera_id=0):
        """
        실시간 카메라 처리
        
        Args:
            camera_id: 카메라 ID (0: 기본 웹캠)
        """
        print(f"\n📹 실시간 처리 시작 (카메라 {camera_id})")
        print("   종료하려면 'q'를 누르세요")
        
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print("❌ 카메라를 열 수 없습니다")
            return
        
        frame_count = 0
        start_time = time.time()
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ 프레임을 읽을 수 없습니다")
                    break
                
                frame_count += 1
                
                # 프레임 처리
                results = self.process_frame(frame, frame_count)
                
                # 시각화
                vis_frame = self.visualize_results(frame, results)
                
                # FPS 표시
                elapsed = time.time() - start_time
                fps_current = frame_count / elapsed if elapsed > 0 else 0
                cv2.putText(vis_frame, f"FPS: {fps_current:.1f}", (10, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # 화면 표시
                cv2.imshow('Road-Cop Real-time', vis_frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n⏹️  종료")
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
        
        print(f"\n총 처리 프레임: {frame_count}")
        print(f"총 위반 건수: {self.total_violations}건")
    
    def visualize_results(self, frame, results):
        """결과 시각화"""
        vis_frame = frame.copy()
        
        # 1. 차선 표시
        if results['lane_info']:
            vis_frame = self.lane_detector.visualize(vis_frame, results['lane_info'])
        
        # 2. 차량 추적 표시
        vis_frame = self.tracker.visualize(vis_frame, results['tracks'])
        
        # 3. 위반 표시
        if results['violations']:
            vis_frame = self.abnormal_detector.visualize(vis_frame, results['violations'])
        
        # 4. 정보 패널
        info_y = 30
        cv2.putText(vis_frame, f"Frame: {results['frame_number']}", (10, info_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        info_y += 30
        cv2.putText(vis_frame, f"Vehicles: {len(results['tracks'])}", (10, info_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        info_y += 30
        cv2.putText(vis_frame, f"Total Violations: {self.total_violations}", (10, info_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        return vis_frame


def main():
    parser = argparse.ArgumentParser(description='Road-Cop AI 교통 위반 탐지 시스템')
    
    parser.add_argument('--input', type=str, required=True,
                       help='입력 영상 파일 경로 또는 카메라 ID')
    parser.add_argument('--output', type=str, default=None,
                       help='출력 영상 파일 경로')
    parser.add_argument('--model', type=str, default='models/yolov8n.pt',
                       help='차량 탐지 모델 경로')
    parser.add_argument('--no-ocr', action='store_true',
                       help='번호판 인식 비활성화')
    parser.add_argument('--no-masking', action='store_true',
                       help='마스킹 처리 비활성화')
    parser.add_argument('--preview', action='store_true',
                       help='실시간 프리뷰 표시')
    parser.add_argument('--realtime', action='store_true',
                       help='실시간 카메라 모드')
    
    args = parser.parse_args()
    
    # 파이프라인 초기화
    pipeline = RoadCopPipeline(
        vehicle_model_path=args.model,
        enable_ocr=not args.no_ocr,
        enable_masking=not args.no_masking
    )
    
    # 실행
    if args.realtime:
        # 실시간 카메라
        camera_id = int(args.input) if args.input.isdigit() else 0
        pipeline.process_realtime(camera_id)
    else:
        # 영상 파일
        pipeline.process_video(
            args.input,
            output_video=args.output,
            show_preview=args.preview
        )


if __name__ == "__main__":
    # 명령줄 인자가 없으면 테스트 모드
    import sys
    if len(sys.argv) == 1:
        print("=" * 60)
        print("Road-Cop 테스트 모드")
        print("=" * 60)
        print("\n사용법:")
        print("  python main.py --input VIDEO_PATH [옵션]")
        print("\n옵션:")
        print("  --output PATH      출력 영상 저장 경로")
        print("  --model PATH       YOLO 모델 경로 (기본: models/yolov8n.pt)")
        print("  --no-ocr          번호판 인식 비활성화")
        print("  --no-masking      마스킹 처리 비활성화")
        print("  --preview         실시간 프리뷰 표시")
        print("  --realtime        실시간 카메라 모드")
        print("\n예시:")
        print("  python main.py --input sample.mp4 --output result.mp4 --preview")
        print("  python main.py --input 0 --realtime  # 웹캠 사용")
        print("=" * 60)
    else:
        main()
