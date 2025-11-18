"""
S3 업로드 테스트 스크립트
백엔드 없이 직접 S3 Presigned URL을 생성해서 업로드 테스트
"""

import os
import sys
import boto3
from pathlib import Path
from datetime import datetime
import tempfile
from dotenv import load_dotenv

# 프로젝트 루트 추가
sys.path.append(str(Path(__file__).parent.parent))

# .env 파일 로드 (emb/.env)
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
print(f"📄 .env 파일 로드: {env_path}")

from src.storage.s3_uploader import S3Uploader


def create_presigned_url(s3_client, bucket_name, object_key, expiration=3600):
    """
    S3 Presigned URL 생성

    Args:
        s3_client: boto3 S3 클라이언트
        bucket_name: S3 버킷 이름
        object_key: S3 객체 키 (파일 경로)
        expiration: URL 만료 시간 (초)

    Returns:
        Presigned URL 문자열
    """
    try:
        response = s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': bucket_name,
                'Key': object_key,
                'ContentType': 'image/jpeg' if object_key.endswith('.jpg') else 'video/mp4'
            },
            ExpiresIn=expiration
        )
        return response
    except Exception as e:
        print(f"❌ Presigned URL 생성 실패: {e}")
        return None


def main():
    print("\n" + "="*60)
    print("🧪 S3 업로드 테스트")
    print("="*60)

    # 1. AWS 자격증명 확인
    print("\n[1/5] AWS 자격증명 확인 중...")
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_region = os.getenv('AWS_REGION', 'ap-northeast-2')
    s3_bucket = os.getenv('S3_BUCKET_NAME', 'your-bucket-name')

    if not aws_access_key or not aws_secret_key:
        print("❌ AWS 자격증명이 설정되지 않았습니다!")
        print("\n환경변수 설정 방법:")
        print("  export AWS_ACCESS_KEY_ID=your_access_key")
        print("  export AWS_SECRET_ACCESS_KEY=your_secret_key")
        print("  export AWS_REGION=ap-northeast-2")
        print("  export S3_BUCKET_NAME=your-bucket-name")
        print("\n또는 .env 파일에 추가:")
        print("  AWS_ACCESS_KEY_ID=your_access_key")
        print("  AWS_SECRET_ACCESS_KEY=your_secret_key")
        print("  AWS_REGION=ap-northeast-2")
        print("  S3_BUCKET_NAME=your-bucket-name")
        return

    print(f"✅ AWS 자격증명 확인 완료")
    print(f"   리전: {aws_region}")
    print(f"   버킷: {s3_bucket}")

    # 2. S3 클라이언트 생성
    print("\n[2/5] S3 클라이언트 초기화 중...")
    try:
        s3_client = boto3.client(
            's3',
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name=aws_region
        )
        # 버킷 존재 확인
        s3_client.head_bucket(Bucket=s3_bucket)
        print(f"✅ S3 버킷 '{s3_bucket}' 접근 가능")
    except Exception as e:
        print(f"❌ S3 연결 실패: {e}")
        return

    # 3. 테스트 파일 생성
    print("\n[3/5] 테스트 파일 생성 중...")
    test_files = {}

    # 임시 이미지 파일 (JPEG)
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.jpg', delete=False) as f:
        # 가짜 JPEG 헤더
        f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF')
        f.write(b'\x00' * 1000)  # 1KB
        test_files['scene'] = f.name

    with tempfile.NamedTemporaryFile(mode='wb', suffix='.jpg', delete=False) as f:
        f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF')
        f.write(b'\x00' * 500)
        test_files['plate'] = f.name

    with tempfile.NamedTemporaryFile(mode='wb', suffix='.jpg', delete=False) as f:
        f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF')
        f.write(b'\x00' * 800)
        test_files['car'] = f.name

    # 임시 비디오 파일 (MP4)
    with tempfile.NamedTemporaryFile(mode='wb', suffix='.mp4', delete=False) as f:
        # 가짜 MP4 헤더
        f.write(b'\x00\x00\x00\x20ftypisom')
        f.write(b'\x00' * 5000)  # 5KB
        test_files['video'] = f.name

    print(f"✅ 테스트 파일 4개 생성 완료")
    for file_type, path in test_files.items():
        size = Path(path).stat().st_size
        print(f"   - {file_type}: {size} bytes")

    # 4. Presigned URL 생성
    print("\n[4/5] Presigned URL 생성 중...")
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    violation_id = f"test_{timestamp}"

    presigned_urls = {}
    s3_keys = {}

    for file_type, file_path in test_files.items():
        # S3 키 생성 (폴더 구조)
        if file_type == 'video':
            s3_key = f"violations/videos/{violation_id}.mp4"
        else:
            s3_key = f"violations/images/{violation_id}_{file_type}.jpg"

        s3_keys[file_type] = s3_key

        # Presigned URL 생성
        url = create_presigned_url(s3_client, s3_bucket, s3_key, expiration=3600)
        if url:
            presigned_urls[file_type] = {
                'presigned_url': url,
                's3_key': s3_key,
                'expires_in': 3600
            }
            print(f"✅ {file_type}: {s3_key}")
        else:
            print(f"❌ {file_type}: URL 생성 실패")

    if len(presigned_urls) != len(test_files):
        print("\n⚠️  일부 Presigned URL 생성 실패 - 테스트 중단")
        return

    # 5. S3 업로드 테스트
    print("\n[5/5] S3 업로드 테스트 중...")
    uploader = S3Uploader(max_retries=2, timeout=30)

    file_paths = {k: v for k, v in test_files.items()}

    results = uploader.upload_violation_files(
        file_paths=file_paths,
        presigned_urls=presigned_urls,
        max_workers=4
    )

    # 6. 결과 확인
    print("\n" + "="*60)
    print("📊 테스트 결과")
    print("="*60)

    success_count = sum(1 for r in results.values() if r.get('success'))
    total_count = len(results)

    print(f"\n업로드 성공: {success_count}/{total_count}")

    for file_type, result in results.items():
        if result.get('success'):
            print(f"\n✅ {file_type}")
            print(f"   S3 Key: {result.get('s3_key')}")
            print(f"   Size: {result.get('size')} bytes")
            print(f"   ETag: {result.get('etag')}")
            print(f"   URL: https://{s3_bucket}.s3.{aws_region}.amazonaws.com/{result.get('s3_key')}")
        else:
            print(f"\n❌ {file_type}")
            print(f"   Error: {result.get('error')}")

    # 7. S3에서 파일 확인
    if success_count > 0:
        print("\n" + "="*60)
        print("🔍 S3 버킷에서 업로드된 파일 확인 중...")
        print("="*60)

        for file_type, result in results.items():
            if result.get('success'):
                s3_key = result.get('s3_key')
                try:
                    response = s3_client.head_object(Bucket=s3_bucket, Key=s3_key)
                    print(f"\n✅ {file_type}: S3에서 확인됨")
                    print(f"   크기: {response['ContentLength']} bytes")
                    print(f"   수정 시각: {response['LastModified']}")
                except Exception as e:
                    print(f"\n❌ {file_type}: S3에서 확인 실패 - {e}")

    # 8. 임시 파일 정리
    print("\n" + "="*60)
    print("🧹 임시 파일 정리 중...")
    for file_path in test_files.values():
        try:
            os.unlink(file_path)
        except:
            pass
    print("✅ 정리 완료")

    print("\n" + "="*60)
    if success_count == total_count:
        print("✅ 모든 테스트 통과!")
    else:
        print(f"⚠️  일부 테스트 실패 ({success_count}/{total_count})")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
