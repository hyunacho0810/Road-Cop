"""
Road-Cop v2 통합 서비스
- 여러 영상 소스 (CSI 카메라, 여러 HLS 스트림) 동시 처리
- AI v2 파이프라인으로 위반 감지
- 산출물 생성 (영상, 이미지, 번호판, 동승자, JSON)
- S3 업로드 + MQTT 알림

참고:
  이 파일은 라이브러리 모듈로, 직접 실행하지 않습니다.
  실행하려면 프로젝트 루트에서: python -m emb.ai.v2.run_integrated_service
"""
from __future__ import annotations
import threading
import queue
import time
import cv2
from typing import Optional, Dict, List
from dataclasses import dataclass

from emb.src.camera.base_capture import BaseCapture
from emb.src.camera.hls_capture import HlsCapture

# CSI 카메라: GStreamer Python 바인딩 사용 (OpenCV GStreamer 지원 없음)
try:
    from emb.src.camera.csi_capture_gst import CsiConfig, CsiCaptureGst as CsiCapture
    CSI_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  CSI 카메라 지원 불가: {e}")
    CsiConfig = None
    CsiCapture = None
    CSI_AVAILABLE = False
from emb.mqtt.mqtt_client import MQTTClient
from emb.src.api.backend_client import BackendClient
from emb.src.storage.s3_uploader import S3Uploader

# v2 파이프라인
from pipeline.main_pipeline import RoadCopPipeline


@dataclass
class CameraConfig:
    """카메라 설정"""
    camera_id: str
    camera_type: str  # 'csi' or 'hls'
    source: str  # CSI의 경우 sensor_id (예: "0"), HLS의 경우 URL
    site_id: str
    enabled: bool = True


class CameraProcessor:
    """
    개별 카메라 처리 스레드
    - 프레임 캡처
    - v2 파이프라인 처리
    - 산출물 생성 및 업로드
    """

    def __init__(
        self,
        config: CameraConfig,
        pipeline: RoadCopPipeline,
        mqtt_client: Optional[MQTTClient] = None,
        backend_client: Optional[BackendClient] = None,
        s3_uploader: Optional[S3Uploader] = None,
        enable_s3_upload: bool = True,
        max_queue_size: int = 20,  # 버스트 흡수를 위해 증가
        frame_skip_n: int = 4,  # n개 건너뛰고 1장 처리 (30fps -> 6fps)
        target_enqueue_fps: Optional[float] = None,  # 큐 입력 FPS 제한 (선택)
        target_width: int = 960,  # 리사이즈 목표 너비
        target_height: int = 540  # 리사이즈 목표 높이
    ):
        self.config = config
        self.pipeline = pipeline
        self.mqtt_client = mqtt_client
        self.backend_client = backend_client
        self.s3_uploader = s3_uploader
        self.enable_s3_upload = enable_s3_upload

        # 프레임 처리 파라미터
        self.frame_skip_n = frame_skip_n
        self.target_enqueue_fps = target_enqueue_fps
        self.target_width = target_width
        self.target_height = target_height
        self._frame_idx = 0
        self._last_enqueue_ts = 0.0

        # 멀티스레드
        self.frame_queue = queue.Queue(maxsize=max_queue_size)
        self.stop_flag = threading.Event()

        # 캡처 객체
        self.capture: Optional[BaseCapture] = None

        # 통계 (분리된 지표)
        self.stats = {
            'total_frames': 0,
            'processed_frames': 0,
            'violations': 0,
            'dropped_decimation': 0,  # 의도적 스킵 (데시메이션)
            'dropped_queue_overflow': 0,  # 큐 오버플로우로 버린 수
            'dropped_fps_limit': 0,  # FPS 제한으로 버린 수
            'uploads_success': 0,
            'uploads_failed': 0,
            'start_time': None,
            'inference_time_ms': [],  # 추론 시간 기록
            'max_inference_ms': 0.0,
            'avg_inference_ms': 0.0
        }

    def initialize(self):
        """카메라 초기화"""
        print(f"\n[{self.config.camera_id}] 카메라 초기화 중...")

        if self.config.camera_type == 'csi':
            # CSI 카메라 체크
            if not CSI_AVAILABLE:
                raise RuntimeError("CSI 카메라가 지원되지 않습니다. GStreamer Python 바인딩이 필요합니다.")

            # CSI 카메라 (최적화된 설정)
            sensor_id = int(self.config.source)
            csi_config = CsiConfig(
                sensor_id=sensor_id,
                width=1280,  # GStreamer가 지원하는 해상도
                height=720,
                fps=30,
                flip_method=0
            )
            self.capture = CsiCapture(csi_config)

        elif self.config.camera_type == 'hls':
            # HLS 스트림 (저지연 모드)
            self.capture = HlsCapture(
                url=self.config.source,
                buffer_size=1,
                reconnect_attempts=3,
                low_latency=True  # 저지연 옵션 활성화
            )
        else:
            raise ValueError(f"지원하지 않는 카메라 타입: {self.config.camera_type}")

        # 캡처 열기
        try:
            self.capture.open()
            print(f"[{self.config.camera_id}] ✓ 연결 성공")
        except Exception as e:
            print(f"[{self.config.camera_id}] ❌ 연결 실패: {e}")
            raise

    def capture_loop(self):
        """프레임 캡처 루프"""
        print(f"[{self.config.camera_id}] Capture 스레드 시작")

        while not self.stop_flag.is_set():
            try:
                ok, frame = self.capture.read()
                if not ok:
                    print(f"[{self.config.camera_id}] WARN: 프레임 읽기 실패")
                    time.sleep(0.02)
                    continue

                self.stats['total_frames'] += 1
                self._frame_idx += 1

                # # 1) 프레임 스킵 (데시메이션)
                # if self.frame_skip_n and (self._frame_idx % (self.frame_skip_n + 1) != 0):
                #     self.stats['dropped_decimation'] += 1
                #     continue

                # 2) 목표 Enqueue FPS 제한 (선택)
                if self.target_enqueue_fps:
                    now = time.time()
                    min_interval = 1.0 / self.target_enqueue_fps
                    if now - self._last_enqueue_ts < min_interval:
                        self.stats['dropped_fps_limit'] += 1
                        continue
                    self._last_enqueue_ts = now

                # 3) 캡처 직후 리사이즈 (메모리/처리 부하 감소)
                if frame.shape[1] != self.target_width or frame.shape[0] != self.target_height:
                    frame = cv2.resize(
                        frame,
                        (self.target_width, self.target_height),
                        interpolation=cv2.INTER_AREA
                    )

                # 4) 큐에 최신만 유지 (지연 최소화)
                try:
                    self.frame_queue.put(frame, block=False)
                except queue.Full:
                    # 큐를 비우고 최신 프레임만 남김
                    try:
                        while True:
                            _ = self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass
                    finally:
                        try:
                            self.frame_queue.put_nowait(frame)
                        except queue.Full:
                            pass
                        self.stats['dropped_queue_overflow'] += 1

            except Exception as e:
                print(f"[{self.config.camera_id}] ERROR in capture: {e}")
                time.sleep(0.1)

        print(f"[{self.config.camera_id}] Capture 스레드 종료")

    def inference_loop(self):
        """추론 및 처리 루프"""
        print(f"[{self.config.camera_id}] Inference 스레드 시작")

        while not self.stop_flag.is_set():
            try:
                # 프레임 가져오기
                try:
                    frame = self.frame_queue.get(timeout=0.5)
                except queue.Empty:
                    continue

                # v2 파이프라인 처리 (추론 시간 측정)
                t0 = time.time()
                result = self.pipeline.process_frame(frame)
                proc_ms = (time.time() - t0) * 1000

                self.stats['processed_frames'] += 1

                # 추론 시간 통계 업데이트
                self.stats['inference_time_ms'].append(proc_ms)
                if len(self.stats['inference_time_ms']) > 100:
                    self.stats['inference_time_ms'].pop(0)  # 최근 100개만 유지

                self.stats['max_inference_ms'] = max(self.stats['max_inference_ms'], proc_ms)
                self.stats['avg_inference_ms'] = sum(self.stats['inference_time_ms']) / len(self.stats['inference_time_ms'])

                # 위반 감지 확인
                if result and result.get('new_violations'):
                    for violation in result['new_violations']:
                        self.stats['violations'] += 1
                        print(f"\n[{self.config.camera_id}] 🚨 위반 감지 #{self.stats['violations']}")
                        print(f"  - 유형: {violation.violation_type}")
                        print(f"  - Track ID: {violation.track_id}")
                        print(f"  - 신뢰도: {violation.confidence:.2f}")

                        # 위반 처리
                        self._handle_violation(violation, frame)

            except Exception as e:
                print(f"[{self.config.camera_id}] ERROR in inference: {e}")
                import traceback
                traceback.print_exc()
                time.sleep(1.0)

        print(f"[{self.config.camera_id}] Inference 스레드 종료")

    def _handle_violation(self, violation, current_frame):
        """
        위반 처리: 산출물 생성 및 업로드
        """
        try:
            # MQTT 알림 (감지)
            if self.mqtt_client:
                self.mqtt_client.publish_violation_detected(
                    site_id=self.config.site_id,
                    camera_id=self.config.camera_id,
                    violation_type=str(violation.violation_type),
                    track_id=violation.track_id,
                    confidence=violation.confidence
                )

            # 산출물은 OutputGenerator가 이미 생성함
            # v2 파이프라인의 pending_outputs에 들어있음
            # 여기서는 S3 업로드만 처리

            if self.enable_s3_upload and self.backend_client and self.s3_uploader:
                self._upload_to_s3(violation)

        except Exception as e:
            print(f"[{self.config.camera_id}] ERROR handling violation: {e}")
            import traceback
            traceback.print_exc()

    def _upload_to_s3(self, violation):
        """S3 업로드 처리"""
        try:
            # 1. 백엔드 API 호출: Presigned URL 획득
            response = self.backend_client.create_violation(
                cctv_id=self.config.camera_id,
                violation_type_code=str(violation.violation_type),
                detected_at=violation.first_frame_idx,  # timestamp로 변환 필요
                license_plate=getattr(violation, 'license_plate', None)
            )

            if not response or 'uploads' not in response:
                print(f"[{self.config.camera_id}] WARN: Presigned URL 획득 실패")
                self.stats['uploads_failed'] += 1
                return

            # 2. S3 업로드
            uploads = response['uploads']
            upload_results = {}

            # 산출물 파일 경로 (v2 파이프라인이 생성한 파일들)
            # TODO: pipeline에서 파일 경로 가져오기
            # 임시로 outputs 디렉토리 구조 가정
            base_output_dir = Path("outputs/violations")

            for file_type, presigned_info in uploads.items():
                presigned_url = presigned_info['url']

                # 파일 타입별 경로 매핑
                file_path = self._get_output_file_path(
                    base_output_dir,
                    violation,
                    file_type
                )

                if file_path and file_path.exists():
                    success = self.s3_uploader.upload_file(
                        file_path=str(file_path),
                        presigned_url=presigned_url,
                        file_type=file_type
                    )
                    upload_results[file_type] = success

                    if success:
                        self.stats['uploads_success'] += 1
                    else:
                        self.stats['uploads_failed'] += 1

            # 3. MQTT 알림 (업로드 완료)
            if self.mqtt_client:
                self.mqtt_client.publish_violation_uploaded(
                    site_id=self.config.site_id,
                    camera_id=self.config.camera_id,
                    event_id=response.get('eventId'),
                    upload_results=upload_results
                )

            print(f"[{self.config.camera_id}] ✓ S3 업로드 완료")

        except Exception as e:
            print(f"[{self.config.camera_id}] ERROR uploading to S3: {e}")
            self.stats['uploads_failed'] += 1
            import traceback
            traceback.print_exc()

    def _get_output_file_path(self, base_dir: Path, violation, file_type: str) -> Optional[Path]:
        """
        산출물 파일 경로 반환
        file_type: 'video', 'sceneImage', 'licensePlateImage', 'carImage'
        """
        # v2 OutputGenerator의 출력 구조에 맞게 경로 생성
        # 실제 파일명은 pipeline에서 생성한 것을 사용해야 함
        # 여기서는 예시

        violation_id = f"{violation.track_id}_{violation.first_frame_idx}"

        if file_type == 'video':
            return base_dir / "videos" / f"{violation_id}.mp4"
        elif file_type == 'sceneImage':
            return base_dir / "images" / f"{violation_id}_scene.jpg"
        elif file_type == 'licensePlateImage':
            return base_dir / "crops" / f"{violation_id}_plate.jpg"
        elif file_type == 'carImage':
            return base_dir / "crops" / f"{violation_id}_car.jpg"

        return None

    def run(self):
        """카메라 프로세서 실행"""
        self.stats['start_time'] = time.time()

        # 스레드 시작
        capture_thread = threading.Thread(
            target=self.capture_loop,
            daemon=True,
            name=f"Capture-{self.config.camera_id}"
        )
        inference_thread = threading.Thread(
            target=self.inference_loop,
            daemon=True,
            name=f"Inference-{self.config.camera_id}"
        )

        capture_thread.start()
        inference_thread.start()

        return capture_thread, inference_thread

    def stop(self):
        """카메라 프로세서 중지"""
        self.stop_flag.set()
        if self.capture:
            try:
                self.capture.close()
            except:
                pass


class RoadCopIntegratedService:
    """
    Road-Cop v2 통합 서비스
    여러 카메라 (CSI + 여러 HLS)를 동시에 처리
    """

    def __init__(
        self,
        camera_configs: List[CameraConfig],
        config_path: str = "config/model_config.yaml",
        enable_mqtt: bool = True,
        enable_s3_upload: bool = True,
        mqtt_config: Optional[Dict] = None
    ):
        self.camera_configs = camera_configs
        self.config_path = config_path
        self.enable_mqtt = enable_mqtt
        self.enable_s3_upload = enable_s3_upload

        # 공유 리소스
        self.mqtt_client: Optional[MQTTClient] = None
        self.backend_client: Optional[BackendClient] = None
        self.s3_uploader: Optional[S3Uploader] = None

        # 카메라별 파이프라인 및 프로세서
        self.pipelines: Dict[str, RoadCopPipeline] = {}
        self.processors: Dict[str, CameraProcessor] = {}
        self.threads: List[threading.Thread] = []

        self.stop_flag = threading.Event()

    def initialize(self):
        """서비스 초기화"""
        print("=" * 70)
        print("🚗 Road-Cop v2 통합 서비스 초기화")
        print("=" * 70)
        print(f"카메라 수: {len(self.camera_configs)}")
        print("=" * 70)

        # 1. MQTT 클라이언트 초기화
        if self.enable_mqtt:
            print("\n[공통] MQTT 클라이언트 초기화 중...")
            try:
                self.mqtt_client = MQTTClient()
                self.mqtt_client.connect()
                print("✓ MQTT 연결 성공")
            except Exception as e:
                print(f"⚠️  MQTT 연결 실패: {e}")
                self.mqtt_client = None

        # 2. 백엔드 클라이언트 및 S3 업로더 초기화
        if self.enable_s3_upload:
            print("\n[공통] S3 업로드 초기화 중...")
            try:
                self.backend_client = BackendClient()
                self.s3_uploader = S3Uploader()
                print("✓ S3 업로드 준비 완료")
            except Exception as e:
                print(f"⚠️  S3 초기화 실패: {e}")
                self.enable_s3_upload = False

        # 3. 각 카메라별 파이프라인 및 프로세서 초기화
        for cam_config in self.camera_configs:
            if not cam_config.enabled:
                print(f"\n[{cam_config.camera_id}] 비활성화됨, 건너뜀")
                continue

            print(f"\n{'=' * 70}")
            print(f"[{cam_config.camera_id}] 초기화 중...")
            print(f"  - 타입: {cam_config.camera_type}")
            print(f"  - 소스: {cam_config.source}")
            print(f"  - 사이트: {cam_config.site_id}")
            print(f"{'=' * 70}")

            try:
                # v2 파이프라인 생성 (카메라별 독립적인 인스턴스)
                pipeline = RoadCopPipeline(config_path=self.config_path)
                self.pipelines[cam_config.camera_id] = pipeline

                # 카메라 프로세서 생성
                # CPU 모드에서는 더 공격적인 프레임 스킵 필요
                processor = CameraProcessor(
                    config=cam_config,
                    pipeline=pipeline,
                    mqtt_client=self.mqtt_client,
                    backend_client=self.backend_client,
                    s3_uploader=self.s3_uploader,
                    enable_s3_upload=self.enable_s3_upload,
                    frame_skip_n=14,  # CPU 모드: 15개 중 1개만 처리 (30fps -> 2fps)
                    max_queue_size=5,  # CPU가 느려서 큐 크기 줄임
                    target_width=640,  # 더 작은 해상도
                    target_height=360
                )

                # 카메라 초기화
                processor.initialize()

                self.processors[cam_config.camera_id] = processor

                print(f"[{cam_config.camera_id}] ✓ 초기화 완료")

            except Exception as e:
                print(f"[{cam_config.camera_id}] ❌ 초기화 실패: {e}")
                print(f"[{cam_config.camera_id}] ℹ️  이 카메라는 건너뛰고 계속 진행합니다.")
                import traceback
                traceback.print_exc()
                continue

        print("\n" + "=" * 70)
        if not self.processors:
            print("⚠️  초기화된 카메라가 없습니다!")
            print("=" * 70)
            print("\n가능한 원인:")
            print("  1. CSI 카메라: nvargus-daemon 실행 상태 확인")
            print("     $ systemctl status nvargus-daemon")
            print("  2. HLS 스트림: URL이 유효한지 확인")
            print("  3. 권한: 카메라 접근 권한 확인")
            print("\n해결 방법:")
            print("  - run_integrated_service.py의 camera_configs 설정 확인")
            print("  - scripts/test_csi.py 또는 scripts/test_hls.py로 개별 테스트")
            print("=" * 70)
            raise RuntimeError("초기화된 카메라가 없습니다!")

        print(f"✅ 총 {len(self.processors)}개 카메라 초기화 완료!")
        print("=" * 70)

    def run(self):
        """서비스 실행"""
        print("\n▶️  서비스 시작 (Ctrl+C로 종료)\n")

        # 모든 카메라 프로세서 시작
        for camera_id, processor in self.processors.items():
            threads = processor.run()
            self.threads.extend(threads)
            print(f"[{camera_id}] 스레드 시작됨")

        # 통계 출력 스레드
        stats_thread = threading.Thread(
            target=self._stats_loop,
            daemon=True,
            name="Stats"
        )
        stats_thread.start()
        self.threads.append(stats_thread)

        try:
            # 메인 스레드 대기
            while not self.stop_flag.is_set():
                time.sleep(1.0)
        except KeyboardInterrupt:
            print("\n\n⚠️  종료 신호 수신 (Ctrl+C)")
        finally:
            self.shutdown()

    def _stats_loop(self):
        """통계 출력 루프 (30초마다)"""
        while not self.stop_flag.is_set():
            time.sleep(30.0)

            if self.stop_flag.is_set():
                break

            print("\n" + "=" * 70)
            print("📊 실시간 통계")
            print("=" * 70)

            for camera_id, processor in self.processors.items():
                stats = processor.stats
                if stats['start_time']:
                    elapsed = time.time() - stats['start_time']
                    fps = stats['processed_frames'] / elapsed if elapsed > 0 else 0

                    # 총 드롭 프레임 계산
                    total_dropped = (stats['dropped_decimation'] +
                                   stats['dropped_queue_overflow'] +
                                   stats['dropped_fps_limit'])

                    # 유효 FPS 계산 (데시메이션 후)
                    effective_input = stats['total_frames'] - stats['dropped_decimation']
                    effective_fps = effective_input / elapsed if elapsed > 0 else 0

                    print(f"\n[{camera_id}]")
                    print(f"  총 프레임: {stats['total_frames']}")
                    print(f"  처리 프레임: {stats['processed_frames']}")
                    print(f"  처리 FPS: {fps:.2f}")
                    print(f"  유효 입력 FPS: {effective_fps:.2f} (데시메이션 후)")
                    print(f"\n  드롭 분석:")
                    print(f"    - 데시메이션: {stats['dropped_decimation']} (의도적 스킵)")
                    print(f"    - 큐 오버플로우: {stats['dropped_queue_overflow']}")
                    print(f"    - FPS 제한: {stats['dropped_fps_limit']}")
                    print(f"    - 총 드롭: {total_dropped}")

                    if stats['inference_time_ms']:
                        print(f"\n  추론 성능:")
                        print(f"    - 평균: {stats['avg_inference_ms']:.1f}ms")
                        print(f"    - 최대: {stats['max_inference_ms']:.1f}ms")
                        max_possible_fps = 1000.0 / stats['avg_inference_ms'] if stats['avg_inference_ms'] > 0 else 0
                        print(f"    - 최대 가능 FPS: {max_possible_fps:.1f}")

                    print(f"\n  위반 감지: {stats['violations']}건")
                    print(f"  업로드 성공: {stats['uploads_success']}")
                    print(f"  업로드 실패: {stats['uploads_failed']}")

            print("=" * 70)

    def shutdown(self):
        """서비스 종료"""
        print("\n🛑 서비스 종료 중...")

        self.stop_flag.set()

        # 모든 프로세서 중지
        for camera_id, processor in self.processors.items():
            print(f"[{camera_id}] 중지 중...")
            processor.stop()

        # 스레드 종료 대기 (최대 5초)
        time.sleep(2)

        # MQTT 연결 종료
        if self.mqtt_client:
            try:
                self.mqtt_client.disconnect()
            except:
                pass

        # 최종 통계
        self._print_final_stats()

        print("✅ 서비스 종료 완료")

    def _print_final_stats(self):
        """최종 통계 출력"""
        print("\n" + "=" * 70)
        print("📊 최종 통계")
        print("=" * 70)

        for camera_id, processor in self.processors.items():
            stats = processor.stats
            if stats['start_time']:
                elapsed = time.time() - stats['start_time']
                fps = stats['processed_frames'] / elapsed if elapsed > 0 else 0

                # 총 드롭 프레임 계산
                total_dropped = (stats['dropped_decimation'] +
                               stats['dropped_queue_overflow'] +
                               stats['dropped_fps_limit'])

                # 유효 FPS 계산 (데시메이션 후)
                effective_input = stats['total_frames'] - stats['dropped_decimation']
                effective_fps = effective_input / elapsed if elapsed > 0 else 0

                # 드롭률 계산
                drop_rate = (total_dropped / stats['total_frames'] * 100) if stats['total_frames'] > 0 else 0
                queue_overflow_rate = (stats['dropped_queue_overflow'] / stats['total_frames'] * 100) if stats['total_frames'] > 0 else 0

                print(f"\n[{camera_id}]")
                print(f"  실행 시간: {elapsed:.1f}초")
                print(f"\n  프레임 처리:")
                print(f"    - 총 프레임: {stats['total_frames']}")
                print(f"    - 처리 프레임: {stats['processed_frames']}")
                print(f"    - 평균 처리 FPS: {fps:.2f}")
                print(f"    - 유효 입력 FPS: {effective_fps:.2f} (데시메이션 후)")

                print(f"\n  드롭 분석:")
                print(f"    - 데시메이션: {stats['dropped_decimation']} ({stats['dropped_decimation']/stats['total_frames']*100:.1f}% - 의도적)")
                print(f"    - 큐 오버플로우: {stats['dropped_queue_overflow']} ({queue_overflow_rate:.1f}% - 문제!)")
                print(f"    - FPS 제한: {stats['dropped_fps_limit']}")
                print(f"    - 총 드롭: {total_dropped} ({drop_rate:.1f}%)")

                if stats['inference_time_ms']:
                    print(f"\n  추론 성능:")
                    print(f"    - 평균 추론 시간: {stats['avg_inference_ms']:.1f}ms")
                    print(f"    - 최대 추론 시간: {stats['max_inference_ms']:.1f}ms")
                    max_possible_fps = 1000.0 / stats['avg_inference_ms'] if stats['avg_inference_ms'] > 0 else 0
                    print(f"    - 이론적 최대 FPS: {max_possible_fps:.1f}")

                print(f"\n  위반 감지:")
                print(f"    - 총 위반: {stats['violations']}건")
                print(f"    - 업로드 성공: {stats['uploads_success']}")
                print(f"    - 업로드 실패: {stats['uploads_failed']}")

                # 권장사항
                if queue_overflow_rate > 5.0:
                    print(f"\n  ⚠️  권장사항:")
                    print(f"    큐 오버플로우가 {queue_overflow_rate:.1f}%로 높습니다!")
                    if stats['avg_inference_ms'] > 0:
                        recommended_fps = max_possible_fps * 0.8  # 80% 여유
                        print(f"    frame_skip_n 증가 또는 target_enqueue_fps={recommended_fps:.1f} 설정 권장")

        print("=" * 70)


if __name__ == "__main__":
    print("=" * 70)
    print("⚠️  이 파일은 직접 실행하지 마세요!")
    print("=" * 70)
    print("\n실행 방법:")
    print("  프로젝트 루트에서: python -m emb.ai.v2.run_integrated_service")
    print("  또는 ai/v2에서: python run_integrated_service.py")
    print("=" * 70)
