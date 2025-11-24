"""
S3 업로더
Presigned URL을 사용하여 S3에 파일 업로드
"""

import os
import requests
from pathlib import Path
from typing import Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed


class S3Uploader:
    """Presigned URL을 사용한 S3 업로더"""

    def __init__(self, max_retries: int = 3, timeout: int = 30):
        """
        Args:
            max_retries: 최대 재시도 횟수
            timeout: 업로드 타임아웃 (초)
        """
        self.max_retries = max_retries
        self.timeout = timeout

    def upload_file(
        self,
        file_path: str,
        presigned_url: str,
        content_type: Optional[str] = None
    ) -> Dict[str, any]:
        """
        단일 파일을 S3에 업로드

        Args:
            file_path: 업로드할 파일 경로
            presigned_url: S3 Presigned URL
            content_type: Content-Type (자동 추론)

        Returns:
            {
                'success': True/False,
                'etag': 'ETag 값',
                'size': 파일 크기(bytes),
                'error': '오류 메시지' (실패 시)
            }
        """
        file_path = Path(file_path)

        # 파일 존재 확인
        if not file_path.exists():
            return {
                'success': False,
                'error': f'파일이 존재하지 않음: {file_path}'
            }

        # Content-Type 자동 추론
        if not content_type:
            ext = file_path.suffix.lower()
            content_type_map = {
                '.mp4': 'video/mp4',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png'
            }
            content_type = content_type_map.get(ext, 'application/octet-stream')

        # 파일 크기
        file_size = file_path.stat().st_size

        # 재시도 로직
        last_exception = None
        for attempt in range(1, self.max_retries + 1):
            try:
                with open(file_path, 'rb') as f:
                    # Content-Type과 Content-Length 명시
                    headers = {
                        'Content-Type': content_type,
                        'Content-Length': str(file_size)
                    }
                    response = requests.put(
                        presigned_url,
                        data=f,
                        headers=headers,
                        timeout=self.timeout
                    )
                    response.raise_for_status()

                # ETag 추출 (따옴표 제거)
                etag = response.headers.get('ETag', '').strip('"')

                return {
                    'success': True,
                    'etag': etag,
                    'size': file_size
                }

            except requests.exceptions.Timeout:
                last_exception = f"타임아웃 ({self.timeout}초 초과)"
                print(f"  ⚠️  업로드 시도 {attempt}/{self.max_retries}: {last_exception}")

            except requests.exceptions.ConnectionError as e:
                last_exception = f"연결 오류: {e}"
                print(f"  ⚠️  업로드 시도 {attempt}/{self.max_retries}: 연결 실패")

            except requests.exceptions.HTTPError as e:
                last_exception = f"HTTP 오류: {e.response.status_code}"
                print(f"  ⚠️  업로드 시도 {attempt}/{self.max_retries}: {last_exception}")
                # 4xx 오류는 재시도하지 않음
                if 400 <= e.response.status_code < 500:
                    break

            except Exception as e:
                last_exception = f"알 수 없는 오류: {e}"
                print(f"  ⚠️  업로드 시도 {attempt}/{self.max_retries}: {last_exception}")

        # 모든 재시도 실패
        return {
            'success': False,
            'error': f"{file_path.name} 업로드 실패: {last_exception}"
        }

    def upload_violation_files(
        self,
        file_paths: Dict[str, Optional[str]],
        presigned_urls: Dict[str, Dict[str, str]],
        max_workers: int = 4
    ) -> Dict[str, Dict[str, any]]:
        """
        여러 파일을 병렬로 S3에 업로드

        Args:
            file_paths: {파일타입: 파일경로} (None이면 스킵)
                예: {
                    'video': 'path/to/clip.mp4',
                    'thumbnail': 'path/to/thumb.jpg',
                    'plate': None,  # 파일 없음
                    'passenger': 'path/to/passenger.jpg'
                }
            presigned_urls: {파일타입: {presigned_url, s3_key, expires_in}}
            max_workers: 최대 병렬 업로드 수

        Returns:
            {
                파일타입: {
                    'success': True/False,
                    'etag': '...',
                    'size': 1024,
                    's3_key': '...',
                    'error': '...' (실패 시)
                }
            }
        """
        results = {}

        # 업로드할 파일 필터링 (파일이 있는 것만)
        upload_tasks = []
        for file_type, file_path in file_paths.items():
            if file_path and presigned_urls.get(file_type):
                upload_tasks.append((file_type, file_path, presigned_urls[file_type]))
            elif not file_path:
                # 파일이 없는 경우 스킵
                results[file_type] = {
                    'success': False,
                    'error': '파일 경로가 제공되지 않음 (AI 팀이 생성 전)'
                }
                print(f"  ⊘ {file_type}: 파일 없음 (스킵)")

        if not upload_tasks:
            print("⚠️  업로드할 파일이 없습니다")
            return results

        # 병렬 업로드
        print(f"📤 S3 업로드 시작 ({len(upload_tasks)}개 파일)...")
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_type = {
                executor.submit(
                    self.upload_file,
                    file_path,
                    url_info['presigned_url']
                ): (file_type, url_info['s3_key'])
                for file_type, file_path, url_info in upload_tasks
            }

            for future in as_completed(future_to_type):
                file_type, s3_key = future_to_type[future]
                try:
                    result = future.result()
                    result['s3_key'] = s3_key

                    if result['success']:
                        print(f"  ✅ {file_type}: {result['size']} bytes")
                    else:
                        print(f"  ❌ {file_type}: {result.get('error', '알 수 없는 오류')}")

                    results[file_type] = result

                except Exception as e:
                    results[file_type] = {
                        'success': False,
                        'error': f'업로드 중 예외 발생: {e}',
                        's3_key': s3_key
                    }
                    print(f"  ❌ {file_type}: 예외 발생 - {e}")

        # 성공/실패 요약
        success_count = sum(1 for r in results.values() if r.get('success'))
        total_count = len(results)
        print(f"📊 업로드 완료: {success_count}/{total_count} 성공")

        return results


# 테스트 코드
if __name__ == "__main__":
    import tempfile

    # 테스트용 임시 파일 생성
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Test file content")
        test_file = f.name

    # 테스트용 presigned URL (실제로는 백엔드에서 받아옴)
    test_presigned_url = "https://httpbin.org/put"  # 테스트용 엔드포인트

    # 단일 파일 업로드 테스트
    uploader = S3Uploader(max_retries=2, timeout=10)

    print("=== 단일 파일 업로드 테스트 ===")
    result = uploader.upload_file(test_file, test_presigned_url)
    print(f"결과: {result}")

    # 다중 파일 업로드 테스트
    print("\n=== 다중 파일 업로드 테스트 ===")
    file_paths = {
        'video': test_file,
        'thumbnail': test_file,
        'plate': None,  # 파일 없음
        'passenger': test_file
    }

    presigned_urls = {
        'video': {'presigned_url': test_presigned_url, 's3_key': 'test/video.mp4', 'expires_in': 3600},
        'thumbnail': {'presigned_url': test_presigned_url, 's3_key': 'test/thumb.jpg', 'expires_in': 3600},
        'plate': {'presigned_url': test_presigned_url, 's3_key': 'test/plate.jpg', 'expires_in': 3600},
        'passenger': {'presigned_url': test_presigned_url, 's3_key': 'test/passenger.jpg', 'expires_in': 3600}
    }

    results = uploader.upload_violation_files(file_paths, presigned_urls)
    print(f"\n최종 결과:")
    for file_type, result in results.items():
        print(f"  {file_type}: {result}")

    # 임시 파일 정리
    os.unlink(test_file)
