"""
통합 위반 탐지 파이프라인
- 차량 탐지 + 추적 + 차선 탐지 + 위반 판단 + 번호판 인식 + 영상 저장
"""
from __future__ import annotations
import threading
import queue
import time
import cv2
from pathlib import Path

from emb.src.camera.csi_capture import CsiConfig, CsiCapture
from emb.ai_models.vehicle_detector import VehicleDetector
from emb.ai_models.lane_detector_laneatt import LaneATTDetector
from emb.ai_models.pipeline.vehicle_tracking import VehicleTracker
from emb.ai_models.pipeline.abnormal_driving import ImprovedAbnormalDetector
from emb.ai_models.pipeline.ocr_processor import LicensePlateDetector
from emb.ai_models.pipeline.video_clip_extract import VideoClipExtractor
from emb.mqtt.mqtt_client import MQTTClient
from typing import Optional


class IntegratedPipeline:
    """완전한 위반 탐지 파이프라인"""

    def __init__(
        self,
        cfg: CsiConfig,
        max_queue: int = 5,
        enable_plate_detection: bool = True,
        enable_clip_saving: bool = True,
        enable_display: bool = True,
        output_dir: str = "emb/data/outputs/violations",
        mqtt_client: Optional[MQTTClient] = None,
        site_id: str = "siteA",
        camera_id: str = "cam01"
    ):
        """
        Args:
            cfg: 카메라 설정
            max_queue: 프레임 큐 최대 크기
            enable_plate_detection: 번호판 인식 활성화 여부
            enable_clip_saving: 영상 클립 저장 활성화 여부
            enable_display: 화면 출력 활성화 여부
            output_dir: 출력 디렉토리
            mqtt_client: MQTT 클라이언트 (옵션)
            site_id: 현장 ID
            camera_id: 카메라 ID
        """
        self.cfg = cfg
        self.enable_plate = enable_plate_detection
        self.enable_clip = enable_clip_saving
        self.enable_display = enable_display
        self.mqtt_client = mqtt_client
        self.site_id = site_id
        self.camera_id = camera_id

        # 카메라 및 큐
        self.cap = CsiCapture(cfg)
        self.q: queue.Queue = queue.Queue(maxsize=max_queue)
        self.stop_flag = threading.Event()

        # 출력 디렉토리 생성
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        print("=" * 60)
        print("🚀 통합 위반 탐지 파이프라인 초기화 중...")
        print("=" * 60)

        # 1. 차량 탐지 모델
        print("\n[1/6] VehicleDetector 초기화...")
        self.veh_detector = VehicleDetector("emb/ai_models/weights/yolov8n.pt")

        # 2. 차선 탐지 모델
        print("\n[2/6] LaneDetector 초기화...")
        self.lane_detector = LaneATTDetector("emb/ai_models/weights/laneatt_r34_culane.pt")

        # 3. 차량 추적기
        print("\n[3/6] VehicleTracker 초기화...")
        self.tracker = VehicleTracker(
            track_thresh=0.5,
            match_thresh=0.7,
            max_age=30
        )

        # 4. 위반 탐지기
        print("\n[4/6] AbnormalDetector 초기화...")
        self.abnormal_detector = ImprovedAbnormalDetector(
            frame_width=cfg.width,
            frame_height=cfg.height,
            fps=cfg.fps,
            mqtt_client=self.mqtt_client,
            site_id=self.site_id,
            camera_id=self.camera_id
        )

        # 5. 번호판 인식기 (옵션)
        if self.enable_plate:
            print("\n[5/6] LicensePlateDetector 초기화...")
            try:
                self.plate_detector = LicensePlateDetector()
            except Exception as e:
                print(f"⚠️  번호판 인식기 초기화 실패: {e}")
                print("   번호판 인식 비활성화")
                self.enable_plate = False

        # 6. 영상 클립 추출기 (옵션)
        if self.enable_clip:
            print("\n[6/6] VideoClipExtractor 초기화...")
            self.clip_extractor = VideoClipExtractor(
                buffer_size=45,  # 3초 전후 (15fps 기준)
                output_dir=str(self.output_dir),
                fps=cfg.fps
            )

        print("\n" + "=" * 60)
        print("✅ 모든 모듈 초기화 완료!")
        print("=" * 60)

        # 통계
        self.stats = {
            'total_frames': 0,
            'total_violations': 0,
            'violations_by_type': {}
        }

    def capture_loop(self):
        """프레임 캡처 루프 (Producer)"""
        try:
            print("\n[Capture Thread] 카메라 열기 시도...")
            self.cap.open()
            print("[Capture Thread] ✅ 카메라 열기 성공!")
        except Exception as e:
            print(f"[Capture Thread] ❌ 카메라 열기 실패: {e}")
            import traceback
            traceback.print_exc()
            return

        print("[Capture Thread] 시작됨 - 프레임 읽기 루프 진입")
        frame_count = 0

        while not self.stop_flag.is_set():
            ok, frame = self.cap.read()
            frame_count += 1

            if not ok:
                print(f"[Capture] 프레임 읽기 실패 (시도 {frame_count}회)")
                # 연속 실패 시 재연결 시도
                if frame_count % 30 == 0:
                    print("[Capture] 30회 연속 실패 - 카메라 재연결 시도")
                    try:
                        self.cap.close()
                        self.cap.open()
                        print("[Capture] 재연결 성공")
                    except Exception as e:
                        print(f"[Capture] 재연결 실패: {e}")
                continue

            # 성공 시 카운터 리셋
            if frame_count > 0 and frame_count % 30 == 0:
                print(f"[Capture] ✅ {frame_count}번째 프레임 읽기 성공")
            frame_count = 0  # 성공 카운터 리셋

            try:
                self.q.put(frame, timeout=0.2)
            except queue.Full:
                # 큐가 가득 차면 오래된 프레임 버림
                try:
                    _ = self.q.get_nowait()
                    self.q.put(frame)
                except:
                    pass

        self.cap.close()
        print("[Capture Thread] 종료됨")

    def infer_loop(self):
        """추론 루프 (Consumer)"""
        print("[Inference Thread] 시작됨\n")

        # Display 가능 여부 체크
        display_available = self.enable_display
        if self.enable_display:
            import os
            if not os.environ.get('DISPLAY'):
                print("⚠️  DISPLAY 환경변수가 설정되지 않음 - 화면 출력 비활성화")
                display_available = False

        t0 = time.time()
        frame_count = 0

        while not self.stop_flag.is_set():
            try:
                frame = self.q.get(timeout=0.5)
            except queue.Empty:
                continue

            frame_count += 1
            self.stats['total_frames'] = frame_count

            # 영상 클립 버퍼에 프레임 추가
            if self.enable_clip:
                self.clip_extractor.add_frame(frame, frame_count)

            # === 1. 차량 탐지 ===
            veh_result = self.veh_detector.detect(frame)
            vehicles = veh_result.get('vehicles', [])

            # 디버깅: 차량 탐지 결과 출력
            if frame_count % 30 == 0 and vehicles:
                print(f"\n[DEBUG] 탐지된 차량: {len(vehicles)}개")
                for i, v in enumerate(vehicles[:3]):  # 처음 3개만
                    print(f"  차량 {i+1}: conf={v['conf']:.3f}, bbox={v['bbox']}")

            # === 2. 차량 추적 (ID 부여) ===
            tracks = self.tracker.update(vehicles)

            # 디버깅: 추적 결과 출력
            if frame_count % 30 == 0:
                print(f"[DEBUG] 활성 트랙: {len(tracks)}개")

            # === 3. 차선 탐지 ===
            lane_result = self.lane_detector.detect(frame)

            # === 4. 위반 판단 ===
            violations = self.abnormal_detector.detect(tracks, lane_result, frame)

            # === 5. 위반 발생 시 처리 ===
            if violations:
                self._handle_violations(violations, frame, frame_count)

            # === 6. 화면 출력 (옵션) ===
            if display_available:
                try:
                    vis_frame = self._visualize(frame, tracks, lane_result, violations, frame_count, t0)
                    cv2.imshow('Road-Cop Violation Detection', vis_frame)

                    # 첫 프레임에서 윈도우 생성 확인
                    if frame_count == 1:
                        print("✅ OpenCV 윈도우 생성 성공 - RealVNC에서 확인하세요!")

                    # ESC 키로 종료 (waitKey 시간 증가)
                    key = cv2.waitKey(10) & 0xFF  # 1ms → 10ms로 증가
                    if key == 27:  # ESC
                        print("\n[ESC 키 감지] 종료 중...")
                        self.stop_flag.set()
                        break
                except cv2.error as e:
                    print(f"\n⚠️  Display 에러 발생 - 화면 출력 비활성화: {e}")
                    display_available = False
                except Exception as e:
                    print(f"\n⚠️  예상치 못한 Display 오류: {e}")
                    import traceback
                    traceback.print_exc()
                    display_available = False

            # === 7. 진행 상황 콘솔 출력 ===
            if frame_count % 30 == 0:
                elapsed = time.time() - t0
                fps = frame_count / elapsed
                print(f"\n{'='*60}")
                print(f"[Frame {frame_count:04d}]")
                print(f"  FPS: {fps:.2f}")
                print(f"  차량: {len(vehicles)}개")
                print(f"  추적: {len(tracks)}개")
                print(f"  차선: {len(lane_result.get('lanes', []))}개")
                print(f"  위반: {len(violations)}건")
                print(f"  누적 위반: {self.stats['total_violations']}건")
                print(f"  Queue: {self.q.qsize()}")
                print(f"{'='*60}")

        if display_available:
            cv2.destroyAllWindows()
        print("\n[Inference Thread] 종료됨")

    def _handle_violations(self, violations, frame, frame_count):
        """위반 처리"""
        for v in violations:
            self.stats['total_violations'] += 1

            # 위반 유형별 카운팅
            vtype = v['type'].value
            self.stats['violations_by_type'][vtype] = \
                self.stats['violations_by_type'].get(vtype, 0) + 1

            print(f"\n🚨 위반 탐지!")
            print(f"   유형: {vtype}")
            print(f"   차량 ID: {v['track_id']}")
            print(f"   프레임: {frame_count}")
            print(f"   설명: {v['description']}")

            # 번호판 인식 (옵션)
            if self.enable_plate:
                plate_result = self._detect_plate(frame, v['bbox'])
                if plate_result and plate_result['plate_text']:
                    print(f"   번호판: {plate_result['plate_text']} (신뢰도: {plate_result['ocr_conf']:.2f})")
                    v['plate_info'] = plate_result

            # 영상 클립 저장 (옵션)
            if self.enable_clip:
                try:
                    clip_path, thumb_path, code = self.clip_extractor.extract_clip(v)
                    print(f"   클립 저장: {clip_path}")
                    v['clip_path'] = clip_path
                    v['violation_code'] = code
                except Exception as e:
                    print(f"   ⚠️  클립 저장 실패: {e}")

    def _visualize(self, frame, tracks, lane_result, violations, frame_count, start_time):
        """화면 시각화"""
        vis = frame.copy()

        # 1. 차선 그리기
        vis = self.lane_detector.visualize(vis, lane_result)

        # 2. 추적 차량 그리기
        vis = self.tracker.visualize(vis, tracks)

        # 3. 위반 강조 표시
        if violations:
            vis = self.abnormal_detector.visualize(vis, violations)

        # 4. 상태 정보 오버레이
        elapsed = time.time() - start_time
        fps = frame_count / elapsed if elapsed > 0 else 0

        # 배경 박스
        cv2.rectangle(vis, (10, 10), (400, 150), (0, 0, 0), -1)
        cv2.rectangle(vis, (10, 10), (400, 150), (255, 255, 255), 2)

        # 정보 표시
        y = 35
        cv2.putText(vis, f"FPS: {fps:.1f}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        y += 25
        cv2.putText(vis, f"Vehicles: {len(tracks)}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        y += 25
        cv2.putText(vis, f"Violations: {len(violations)}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        y += 25
        cv2.putText(vis, f"Total: {self.stats['total_violations']}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        y += 25
        cv2.putText(vis, f"Frame: {frame_count}", (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        # ESC 종료 안내
        cv2.putText(vis, "Press ESC to quit", (10, vis.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        return vis

    def _detect_plate(self, frame, bbox):
        """번호판 탐지 및 인식"""
        try:
            # 차량 영역 크롭
            x1, y1, x2, y2 = [int(v) for v in bbox]
            h, w = frame.shape[:2]

            # 경계 체크
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(w, x2)
            y2 = min(h, y2)

            if x2 <= x1 or y2 <= y1:
                return None

            vehicle_crop = frame[y1:y2, x1:x2]

            # 번호판 인식
            result = self.plate_detector.process_vehicle(vehicle_crop)
            return result

        except Exception as e:
            print(f"   ⚠️  번호판 인식 오류: {e}")
            return None

    def run(self):
        """파이프라인 실행"""
        print("\n" + "🚀" * 30)
        print("통합 위반 탐지 파이프라인 시작")
        print("🚀" * 30 + "\n")

        # 스레드 시작
        cap_thread = threading.Thread(target=self.capture_loop, daemon=True)
        inf_thread = threading.Thread(target=self.infer_loop, daemon=True)

        cap_thread.start()
        inf_thread.start()

        try:
            print("실행 중... (Ctrl+C로 종료)\n")
            while True:
                time.sleep(0.2)
        except KeyboardInterrupt:
            print("\n\n" + "🛑" * 30)
            print("종료 중...")
            print("🛑" * 30)

            self.stop_flag.set()
            cap_thread.join(timeout=2)
            inf_thread.join(timeout=2)

            # 최종 통계
            print("\n" + "=" * 60)
            print("📊 최종 통계")
            print("=" * 60)
            print(f"총 프레임 수: {self.stats['total_frames']}")
            print(f"총 위반 건수: {self.stats['total_violations']}")
            print("\n위반 유형별 통계:")
            for vtype, count in self.stats['violations_by_type'].items():
                print(f"  - {vtype}: {count}건")
            print("=" * 60)

            print("\n✅ 모든 스레드 정상 종료")
