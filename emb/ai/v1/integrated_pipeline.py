"""
통합 위반 탐지 파이프라인
- 차량 탐지 + 추적 + 차선 탐지 + 위반 판단 + 번호판 인식 + 영상 저장 + S3 업로드
"""
from __future__ import annotations
import threading
import queue
import time
import cv2
import uuid
from pathlib import Path

from emb.src.camera.base_capture import BaseCapture
from emb.src.camera.csi_capture import CsiConfig, CsiCapture
from emb.ai_models.vehicle_detector import VehicleDetector
from emb.ai_models.lane_detector_laneatt import LaneATTDetector
from emb.ai_models.pipeline.vehicle_tracking import VehicleTracker
from emb.ai_models.pipeline.abnormal_driving import ImprovedAbnormalDetector
from emb.ai_models.pipeline.ocr_processor import LicensePlateDetector
from emb.ai_models.pipeline.video_clip_extract import VideoClipExtractor
from emb.mqtt.mqtt_client import MQTTClient
from emb.src.api.backend_client import BackendClient
from emb.src.storage.s3_uploader import S3Uploader
from typing import Optional


class IntegratedPipeline:
    """완전한 위반 탐지 파이프라인"""

    def __init__(
        self,
        capture: BaseCapture,
        frame_width: int,
        frame_height: int,
        fps: int = 15,
        max_queue: int = 5,
        enable_plate_detection: bool = True,
        enable_clip_saving: bool = True,
        enable_display: bool = True,
        output_dir: str = "emb/data/outputs/violations",
        mqtt_client: Optional[MQTTClient] = None,
        site_id: str = "siteA",
        camera_id: str = "cam01",
        enable_s3_upload: bool = True
    ):
        """
        Args:
            capture: 비디오 캡처 객체 (CsiCapture, HlsCapture 등)
            frame_width: 프레임 너비
            frame_height: 프레임 높이
            fps: 프레임레이트
            max_queue: 프레임 큐 최대 크기
            enable_plate_detection: 번호판 인식 활성화 여부
            enable_clip_saving: 영상 클립 저장 활성화 여부
            enable_display: 화면 출력 활성화 여부
            output_dir: 출력 디렉토리
            mqtt_client: MQTT 클라이언트 (옵션)
            site_id: 현장 ID
            camera_id: 카메라 ID
            enable_s3_upload: S3 업로드 활성화 여부
        """
        self.cap = capture
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.fps = fps
        self.enable_plate = enable_plate_detection
        self.enable_clip = enable_clip_saving
        self.enable_display = enable_display
        self.enable_s3_upload = enable_s3_upload
        self.mqtt_client = mqtt_client
        self.site_id = site_id
        self.camera_id = camera_id

        # 큐
        self.cap = capture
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
            frame_width=frame_width,
            frame_height=frame_height,
            fps=fps,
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
                fps=fps
            )

        # 7. S3 업로드 클라이언트 (옵션)
        if self.enable_s3_upload:
            print("\n[7/7] S3 Uploader 및 Backend Client 초기화...")
            try:
                self.backend_client = BackendClient()
                self.s3_uploader = S3Uploader()
                print("   ✅ S3 업로드 준비 완료")
            except Exception as e:
                print(f"   ⚠️  S3 업로드 초기화 실패: {e}")
                print("   S3 업로드 비활성화")
                self.enable_s3_upload = False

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
        """위반 처리 (로컬 저장 + S3 업로드 + MQTT 발행)"""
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
            violation_code = None
            clip_path = None
            thumb_path = None

            if self.enable_clip:
                try:
                    clip_path, thumb_path, violation_code = self.clip_extractor.extract_clip(v)
                    print(f"   클립 저장: {clip_path}")
                    v['clip_path'] = clip_path
                    v['thumbnail_path'] = thumb_path
                    v['violation_code'] = violation_code
                except Exception as e:
                    print(f"   ⚠️  클립 저장 실패: {e}")

            # S3 업로드 및 MQTT 발행 (옵션)
            if self.enable_s3_upload and violation_code:
                try:
                    self._upload_to_s3_and_publish(v, violation_code)
                except Exception as e:
                    print(f"   ⚠️  S3 업로드 실패: {e}")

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

    def _upload_to_s3_and_publish(self, violation_dict, violation_code):
        """백엔드 API를 통한 위반 이벤트 생성 및 S3 업로드, MQTT 발행"""
        try:
            from datetime import datetime, timezone

            # 1. 파일 경로 수집 (API 명세서 기준: video, sceneImage, licensePlateImage, carImage)
            file_paths = {
                'video': violation_dict.get('clip_path'),
                'sceneImage': violation_dict.get('thumbnail_path'),  # 위반 장면 이미지
                'licensePlateImage': self.output_dir / f"{violation_code}_plate.jpg" if (self.output_dir / f"{violation_code}_plate.jpg").exists() else None,
                'carImage': self.output_dir / f"{violation_code}_passenger.jpg" if (self.output_dir / f"{violation_code}_passenger.jpg").exists() else None
            }

            # 파일 경로를 문자열로 변환
            file_paths = {k: str(v) if v else None for k, v in file_paths.items()}

            print(f"\n📤 위반 이벤트 생성 준비:")
            for file_type, path in file_paths.items():
                status = "✓" if path else "✗"
                print(f"   {status} {file_type}: {path if path else '파일 없음'}")

            # 2. 번호판 정보 추출
            license_plate = None
            plate_info = violation_dict.get('plate_info')
            if plate_info and plate_info.get('plate_text'):
                license_plate = plate_info['plate_text']
                print(f"   ✓ 번호판: {license_plate}")

            # 3. 위반 유형 코드 매핑 (실제 백엔드 코드에 맞춰야 함)
            violation_type_map = {
                'NO_TURN_SIGNAL': 'NO_TURN_SIGNAL',
                'LANE_CHANGE_VIOLATION': 'ILLEGAL_LANE_CHANGE',
                'SUDDEN_STOP': 'SUDDEN_STOP'
            }
            violation_type_code = violation_type_map.get(violation_code, violation_code)

            # 4. 백엔드 API 호출: 이벤트 생성 및 Presigned URL 받기
            print(f"\n🔗 백엔드 API 호출 중 (위반 유형: {violation_type_code})...")
            result = self.backend_client.create_violation(
                cctv_id=int(self.camera_id.replace('cam', '')) if self.camera_id.startswith('cam') else 1,
                violation_type_code=violation_type_code,
                license_plate=license_plate,
                detected_at=datetime.now(timezone.utc).isoformat(),
                file_paths=file_paths,
                metadata={
                    'site_id': self.site_id,
                    'camera_id': self.camera_id,
                    'track_id': violation_dict.get('track_id')
                }
            )

            event_id = result['eventId']
            uploads = result['uploads']

            print(f"✅ 이벤트 생성 완료 (ID: {event_id})")
            print(f"   상태: {result['status']}")
            print(f"   위반: {result['violation']['type']} ({result['violation']['fineAmount']}원)")

            # 5. S3에 파일 업로드
            print(f"\n📤 S3 업로드 시작...")
            upload_results = {}

            for file_type, file_path in file_paths.items():
                if not file_path or file_type not in uploads:
                    continue

                upload_info = uploads[file_type]
                upload_url = upload_info['uploadUrl']
                s3_key = upload_info['s3Key']

                print(f"  업로드 중: {file_type}...")
                upload_result = self.s3_uploader.upload_file(
                    file_path=file_path,
                    presigned_url=upload_url
                )

                if upload_result['success']:
                    upload_results[file_type] = {
                        'success': True,
                        's3_key': s3_key,
                        'file_id': upload_info['fileId'],
                        'etag': upload_result['etag'],
                        'size': upload_result['size']
                    }
                    print(f"  ✅ {file_type}: {upload_result['size']} bytes")
                else:
                    print(f"  ❌ {file_type}: {upload_result.get('error')}")

            # 6. MQTT violation/uploaded 발행
            successful_uploads = {k: v for k, v in upload_results.items() if v.get('success')}

            if successful_uploads and self.mqtt_client and self.mqtt_client.is_connected:
                metadata = {
                    'event_id': event_id,
                    'violation_type': result['violation']['type'],
                    'fine_amount': result['violation']['fineAmount'],
                    'status': result['status'],
                    'created_at': result['createdAt']
                }

                # 각 파일의 정보 추가
                for file_type, upload_info in successful_uploads.items():
                    metadata[f'{file_type}_s3_key'] = upload_info['s3_key']
                    metadata[f'{file_type}_file_id'] = upload_info['file_id']
                    metadata[f'{file_type}_etag'] = upload_info['etag']
                    metadata[f'{file_type}_size'] = upload_info['size']

                self.mqtt_client.publish_uploaded(metadata)
                print(f"\n✅ MQTT violation/uploaded 발행 완료")
                print(f"   업로드 성공: {len(successful_uploads)}/{len(file_paths)} 파일")
            elif not successful_uploads:
                print("\n⚠️  업로드 성공한 파일이 없음 - MQTT 발행 생략")
            else:
                print("\n⚠️  MQTT 연결 안 됨 - 발행 생략")

        except Exception as e:
            print(f"\n❌ 위반 이벤트 생성/업로드 중 오류: {e}")
            import traceback
            traceback.print_exc()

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
