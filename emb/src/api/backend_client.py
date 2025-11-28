"""
백엔드 REST API 클라이언트
위반 이벤트 생성 및 Presigned URL 요청
"""

import os
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# 🔑 emb/.env 파일 명시적으로 로드
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class BackendClient:
    """백엔드 API와 통신하는 클라이언트"""

    def __init__(
        self,
        api_url: Optional[str] = None,
        device_token: Optional[str] = None,
        device_id: Optional[str] = None,
        timeout: int = 10,
        max_retries: int = 3
    ):
        """
        Args:
            api_url: 백엔드 API URL (기본값: 환경변수 BACKEND_API_URL)
            device_token: 디바이스 인증 토큰 (기본값: 환경변수 EDGE_DEVICE_TOKEN)
            device_id: 디바이스 ID (기본값: 환경변수 DEVICE_ID)
            timeout: 요청 타임아웃 (초)
            max_retries: 최대 재시도 횟수
        """
        # 🔑 API URL 처리
        self.api_url = api_url or os.getenv("BACKEND_API_URL", "http://localhost:8000")

        self.device_token = device_token or os.getenv("EDGE_DEVICE_TOKEN")
        self.device_id = device_id or os.getenv("CCTV_ID") or os.getenv("DEVICE_ID", "device_001")
        self.timeout = timeout
        self.max_retries = max_retries

        # 토큰 체크 - 없으면 경고
        if not self.device_token:
            print("⚠️ WARNING: EDGE_DEVICE_TOKEN이 설정되지 않았습니다!")
            print("   환경변수나 파라미터로 토큰을 제공하세요.")
            # raise ValueError("EDGE_DEVICE_TOKEN is required")  # 또는 에러 발생

        # 세션 생성 (연결 재사용)
        self.session = requests.Session()
        if self.device_token:
            self.session.headers.update({"X-Device-Token": self.device_token})
        self.session.headers.update({"Content-Type": "application/json"})

        print(f"🌐 BackendClient 초기화:")
        print(f"  - API URL: {self.api_url}")
        print(f"  - Device Token: {'✅ 설정됨' if self.device_token else '❌ 없음'}")
        print(f"  - Device ID: {self.device_id}")

        # 🔍 세션 헤더 출력
        print(f"\n🔍 [DEBUG] 세션 기본 헤더:")
        import json
        print(json.dumps(dict(self.session.headers), indent=2, ensure_ascii=False))

    def create_violation(
        self,
        cctv_id: int,
        violation_type_code: str,
        license_plate: Optional[str],
        detected_at: str,
        file_paths: Dict[str, Optional[str]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        위반 이벤트 생성 및 Presigned URL 요청 (API 명세서 기준)

        Args:
            cctv_id: CCTV ID
            violation_type_code: 위반 유형 코드 (예: "NO_TURN_SIGNAL")
            license_plate: 번호판 (인식 실패 시 None 가능)
            detected_at: 탐지 시각 (ISO 8601 형식)
            file_paths: 파일 경로
                {
                    'video': 'path/to/video.mp4',
                    'sceneImage': 'path/to/scene.jpg',
                    'licensePlateImage': 'path/to/plate.jpg',
                    'carImage': 'path/to/car.jpg'
                }
            metadata: 추가 메타데이터 (선택)

        Returns:
            {
                "eventId": 8,
                "status": "uploading",
                "expiresAt": "2025-11-01T03:32:52.364219+00:00Z",
                "uploads": {
                    "video": {"uploadUrl": "...", "s3Key": "...", "fileId": 11, "expiresIn": 3600},
                    "sceneImage": {...},
                    "licensePlateImage": {...},
                    "carImage": {...}
                },
                "violation": {
                    "type": "방향지시등 불이행",
                    "fineAmount": 30000
                },
                "createdAt": "2025-11-01T11:32:52.120676Z"
            }

        Raises:
            requests.RequestException: API 요청 실패 시
        """
        endpoint = f"{self.api_url}/violations"

        # 파일 크기 계산
        def get_file_size(path: Optional[str]) -> Optional[int]:
            if path and Path(path).exists():
                return Path(path).stat().st_size
            return None

        # 요청 페이로드 구성 (API 명세서 기준)
        payload = {
            "cctvId": cctv_id,
            "violationTypeCode": violation_type_code,
            "detectedAt": detected_at
        }

        # 🔑 번호판 번호 추가 (OCR 성공 시만)
        if license_plate:
            payload["licensePlate"] = license_plate

        # 🔑 파일 크기 추가 (백엔드 필수 필드)
        video_size = get_file_size(file_paths.get('video'))
        payload["videoSize"] = video_size if video_size else 0  # 필수

        scene_size = get_file_size(file_paths.get('sceneImage'))
        if scene_size:
            payload["sceneImageSize"] = scene_size

        plate_size = get_file_size(file_paths.get('licensePlateImage'))
        payload["plateImageSize"] = plate_size if plate_size else 0  # 🔑 필수, 키 이름 수정

        car_size = get_file_size(file_paths.get('carImage'))
        if car_size:
            payload["carImageSize"] = car_size

        # 메타데이터 (선택적)
        if metadata:
            payload["metadata"] = metadata

        # 🔍 디버그: 요청 본문 출력
        # print(f"\n🔍 [DEBUG] 백엔드 API 요청 본문:")
        # import json
        # print(json.dumps(payload, indent=2, ensure_ascii=False))

        # 재시도 로직
        last_exception = None
        for attempt in range(1, self.max_retries + 1):
            try:
                # 🔍 실제 요청 헤더 출력 (첫 번째 시도에만)
                if attempt == 1:
                    print(f"\n🔍 [DEBUG] POST 요청 헤더:")
                    import json
                    # requests.PreparedRequest를 만들어서 실제 헤더 확인
                    req = self.session.prepare_request(
                        requests.Request('POST', endpoint, json=payload)
                    )
                    print(json.dumps(dict(req.headers), indent=2, ensure_ascii=False))
                    print(f"🔍 [DEBUG] 요청 URL: {endpoint}")
                    print(f"🔍 [DEBUG] 요청 메서드: POST")

                response = self.session.post(
                    endpoint,
                    json=payload,
                    timeout=self.timeout
                )
                response.raise_for_status()

                # 응답 파싱
                data = response.json()

                # 🔍 디버그: 전체 응답 출력
                print(f"\n🔍 [DEBUG] 백엔드 API 응답:")
                import json
                print(json.dumps(data, indent=2, ensure_ascii=False))

                # 응답 구조 확인
                if not data.get("success"):
                    raise requests.RequestException(f"API 응답 실패: {data}")

                # data 필드가 있으면 그걸 반환, 없으면 전체를 반환
                result_data = data.get('data', data)

                # 🔑 violationId를 eventId로 매핑 (백엔드는 violationId를 사용)
                violation_id = result_data.get('violationId') or data.get('violationId')
                if violation_id:
                    result_data['eventId'] = violation_id  # integrated_service는 eventId를 기대
                    event_id = violation_id
                else:
                    event_id = result_data.get('eventId') or data.get('eventId') or 'Unknown'

                print(f"✅ 위반 이벤트 생성 성공 (이벤트 ID: {event_id})")
                print(f"🔍 [DEBUG] result_data keys: {list(result_data.keys())}")
                return result_data

            except requests.exceptions.Timeout:
                last_exception = f"타임아웃 ({self.timeout}초 초과)"
                print(f"⚠️  시도 {attempt}/{self.max_retries}: {last_exception}")

            except requests.exceptions.ConnectionError as e:
                last_exception = f"연결 오류: {e}"
                print(f"⚠️  시도 {attempt}/{self.max_retries}: 백엔드 연결 실패")

            except requests.exceptions.HTTPError as e:
                last_exception = f"HTTP 오류: {e.response.status_code}"
                print(f"⚠️  시도 {attempt}/{self.max_retries}: {last_exception}")

                # 🔍 4xx 에러 상세 출력
                if 400 <= e.response.status_code < 500:
                    try:
                        error_detail = e.response.json()
                        print(f"   상세: {error_detail}")

                        # 409 Conflict는 이미 이벤트가 생성된 경우
                        # success=false이지만 data에 이벤트 정보가 있을 수 있음
                        if e.response.status_code == 409 and error_detail.get('data'):
                            print(f"⚠️  409 Conflict이지만 data가 있음, 반환 시도")
                            return error_detail.get('data')
                    except:
                        print(f"   응답: {e.response.text}")
                    raise  # 4xx 오류는 재시도하지 않음

            except Exception as e:
                last_exception = f"알 수 없는 오류: {e}"
                print(f"⚠️  시도 {attempt}/{self.max_retries}: {last_exception}")

        # 모든 재시도 실패
        raise requests.RequestException(
            f"위반 이벤트 생성 실패 ({self.max_retries}회 재시도): {last_exception}"
        )

    def complete_violation_upload(self, violation_id: int) -> bool:
        """
        위반 이벤트 업로드 완료 상태 변경 (MQTT complete topic 대체)

        Args:
            violation_id: 위반 이벤트 ID

        Returns:
            bool: 성공 여부

        Raises:
            requests.RequestException: API 요청 실패 시
        """
        endpoint = f"{self.api_url}/violations/{violation_id}"

        try:
            response = self.session.put(
                endpoint,
                timeout=self.timeout
            )

            # 204 No Content는 성공
            if response.status_code == 204:
                print(f"✅ 위반 이벤트 업로드 완료 처리 성공 (ID: {violation_id})")
                return True

            # 400 Bad Request 등 에러 처리
            response.raise_for_status()
            return True

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 400:
                try:
                    error_detail = e.response.json()
                    error_msg = error_detail.get('error', {}).get('message', 'Unknown error')
                    print(f"⚠️  업로드 완료 처리 실패 (ID: {violation_id}): {error_msg}")
                except:
                    print(f"⚠️  업로드 완료 처리 실패 (ID: {violation_id}): {e.response.text}")
            else:
                print(f"⚠️  업로드 완료 처리 HTTP 오류 (ID: {violation_id}): {e.response.status_code}")
            raise

        except requests.exceptions.Timeout:
            print(f"⚠️  업로드 완료 처리 타임아웃 (ID: {violation_id})")
            raise

        except requests.exceptions.ConnectionError as e:
            print(f"⚠️  업로드 완료 처리 연결 실패 (ID: {violation_id})")
            raise

        except Exception as e:
            print(f"⚠️  업로드 완료 처리 알 수 없는 오류 (ID: {violation_id}): {e}")
            raise

    def close(self):
        """세션 종료"""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# 테스트 코드
if __name__ == "__main__":
    from datetime import datetime, timezone
    import tempfile

    # 테스트용 임시 파일 생성
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.mp4', delete=False) as f:
        f.write(b"fake video data")
        video_path = f.name

    with tempfile.NamedTemporaryFile(mode='wb', suffix='.jpg', delete=False) as f:
        f.write(b"fake image data")
        image_path = f.name

    # 테스트용 클라이언트 생성
    client = BackendClient(
        api_url=f"{BACKEND_API_URL}/api/v1",  # 테스트 서버
        timeout=5
    )

    try:
        # 위반 이벤트 생성 요청
        result = client.create_violation(
            cctv_id=1,
            violation_type_code="NO_TURN_SIGNAL",
            license_plate="12가3456",
            detected_at=datetime.now(timezone.utc).isoformat(),
            file_paths={
                'video': video_path,
                'sceneImage': image_path,
                'licensePlateImage': image_path,
                'carImage': image_path
            },
            metadata={"test": True}
        )

        print("\n=== 위반 이벤트 생성 결과 ===")
        print(f"이벤트 ID: {result['eventId']}")
        print(f"상태: {result['status']}")
        print(f"만료: {result['expiresAt']}")
        print(f"위반 유형: {result['violation']['type']}")
        print(f"과태료: {result['violation']['fineAmount']}원")
        print("\n업로드 URL:")
        for file_type, upload_info in result['uploads'].items():
            print(f"  {file_type}:")
            print(f"    URL: {upload_info['uploadUrl'][:50]}...")
            print(f"    S3 Key: {upload_info['s3Key']}")

    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()

    finally:
        client.close()
        # 임시 파일 정리
        import os
        os.unlink(video_path)
        os.unlink(image_path)
