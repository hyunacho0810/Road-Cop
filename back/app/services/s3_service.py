# app/services/s3_service.py
"""
S3 Utility Service for generating pre-signed URLs
"""
from __future__ import annotations

import os
from typing import Dict, Optional
from datetime import date, datetime, timezone, timedelta

import boto3
from botocore.exceptions import ClientError
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("uvicorn.error")


class S3Service:
    """
    S3 presigned URL 관련 기능을 한 곳에 모은 서비스 클래스

    - DB에는 S3 object key만 저장
    - 필요할 때마다 presigned URL 생성
    - (옵션) Redis를 붙여서 캐싱도 가능
    """

    def __init__(
        self,
        bucket_name: Optional[str] = None,
        region: Optional[str] = None,
        use_redis: bool = False,
    ) -> None:
        self.aws_access_key_id = os.getenv('AWS_ACCESS_KEY_ID')
        self.aws_secret_access_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        self.bucket_name = bucket_name or os.getenv("AWS_S3_BUCKET_NAME")
        self.region = region or os.getenv("AWS_REGION", "ap-northeast-2")

        if not all([self.aws_access_key_id, self.aws_secret_access_key, self.bucket_name]):
            logger.warning("AWS 환경변수가 설정되지 않았습니다. .env 파일을 확인하세요.")
            # 환경변수 없으면 기본 자격증명 사용 (EC2 IAM Role 등)
            self.s3_client = boto3.client('s3', region_name=self.region)
        else:
            if os.getenv('ENV') == 'production':
                self.s3_client = boto3.client('s3', region_name=self.region)
            else:
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=self.aws_access_key_id,
                    aws_secret_access_key=self.aws_secret_access_key,
                    region_name=self.region
                )

        logger.info(f"S3 Service initialized. Bucket: {self.bucket_name}, Region: {self.region}")

    # ---------------------------
    # 기본 presigned URL 생성기
    # ---------------------------
    def generate_presigned_url(
            self,
            object_key: str,
            expiration: int = 300,
            method: str = "get_object",
            content_type: Optional[str] = None,
    ) -> Optional[str]:
        """
        presigned URL 생성 (GET/PUT 공용)

        Args:
            object_key: S3 object key (DB에 저장된 값)
            expiration: 유효 시간 (초)
            method: 'get_object' (다운로드) / 'put_object' (업로드)
            content_type: 업로드 시 Content-Type이 필요하면 지정

        Returns:
            str | None: 생성된 URL (실패 시 None)
        """
        params: Dict[str, object] = {
            "Bucket": self.bucket_name,
            "Key": object_key,
        }

        # GET 요청일 때만 Response 파라미터 추가
        if method == "get_object":
            # 파일 확장자 확인
            file_extension = object_key.lower().split('.')[-1]

            # 동영상 파일
            if file_extension == 'mp4':
                params["ResponseContentType"] = "video/mp4"
                params["ResponseContentDisposition"] = "inline"
            # 이미지 파일
            elif file_extension in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
                ext = 'jpeg' if file_extension == 'jpg' else file_extension
                params["ResponseContentType"] = f"image/{ext}"
                params["ResponseContentDisposition"] = "inline"

        # PUT 요청일 때 ContentType 추가
        if method == "put_object" and content_type:
            params["ContentType"] = content_type

        try:
            url = self.s3_client.generate_presigned_url(
                ClientMethod=method,
                Params=params,
                ExpiresIn=expiration,
            )
            logger.info("[S3] Successfully generated URL")
            return url
        except ClientError as e:
            logger.error(f"[S3 presigned URL 생성 실패] key={object_key}, error={e}")
            return None

    # ---------------------------
    # 업로드용 URL (CCTV → S3)
    # ---------------------------
    def generate_upload_url(
        self,
        object_key: str,
        expiration: int = 600,
        content_type: str = "video/mp4",
    ) -> Optional[str]:
        """
        CCTV 디바이스에서 S3로 업로드할 때 사용할 presigned PUT URL
        """
        return self.generate_presigned_url(
            object_key=object_key,
            expiration=expiration,
            method="put_object",
            content_type=content_type,
        )

    # ---------------------------
    # 다운로드용 URL (대시보드 / 플레이어)
    # ---------------------------
    def generate_download_url(
        self,
        object_key: str,
        expiration: int = 300,
    ) -> Optional[str]:
        """
        대시보드/증거영상 조회용 presigned GET URL
        """
        return self.generate_presigned_url(
            object_key=object_key,
            expiration=expiration,
            method="get_object",
        )

    # ---------------------------
    # 하나의 위반 이벤트에 대한 모든 미디어 URL 생성
    # ---------------------------
    def get_presigned_urls_for_violation(
        self,
        file_paths: Dict[str, str],
        expiration: int = 300,
    ) -> Dict[str, str]:
        """
        예: {"VIDEO": "videos/...mp4", "SCENE_IMG": "images/...jpg"} 이런 dict를 받아
            같은 키 구조로 presigned URL dict를 반환
        """
        result: Dict[str, str] = {}
        for file_type, key in file_paths.items():
            url = self.generate_download_url(object_key=key, expiration=expiration)
            if url:
                result[file_type] = url
        return result


    def check_file_exists(self, s3_key: str) -> bool:
        """
        S3 파일 존재 여부 확인

        Args:
            s3_key: S3 키

        Returns:
            bool: 파일 존재 여부
        """
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=s3_key)
            return True
        except ClientError:
            return False

    def delete_file(self, s3_key: str) -> bool:
        """
        S3에서 파일 삭제

        Args:
            s3_key: 삭제할 파일의 S3 키

        Returns:
            bool: 성공 여부
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            logger.info(f"File deleted: {s3_key}")
            return True

        except ClientError as e:
            logger.error(f"S3 delete error: {e}")
            return False


    def parse_s3_path(self, s3_path: str) -> tuple[str, str]:
        """
        S3 경로를 버킷과 키로 분리

        Args:
            s3_path: S3 경로 (예: s3://bucket-name/path/to/file.mp4)

        Returns:
            tuple: (bucket_name, s3_key)
        """
        # s3://bucket-name/path/to/file.mp4 → bucket-name, path/to/file.mp4
        parts = s3_path.replace('s3://', '').split('/', 1)
        bucket = parts[0] if len(parts) > 0 else self.bucket_name
        key = parts[1] if len(parts) > 1 else ''
        return bucket, key

    def delete_files_in_date_folder(
            self,
    ) -> int:
        """
        S3 버킷에서 특정 날짜(기본: 오늘, KST 기준)의 폴더(YYYY/MM/DD/) 아래 모든 파일 삭제

        Args:
            target_date: 삭제할 날짜 (미지정 시 한국 시간 기준 오늘)

        Returns:
            int: 실제로 삭제된 파일(오브젝트) 개수
        """
        # 한국 시간대 (KST, UTC+9)
        kst = timezone(timedelta(hours=9))
        today = datetime.now(kst).date()

        # 폴더 prefix: "YYYY/MM/DD/"
        prefix = today.strftime("%Y/%m/%d/")

        logger.info(f"Deleting S3 objects under prefix: {prefix} in bucket: {self.bucket_name}")

        deleted_count = 0
        continuation_token = None

        try:
            while True:
                list_kwargs = {
                    "Bucket": self.bucket_name,
                    "Prefix": prefix,
                    "MaxKeys": 1000,  # 한 번에 최대 1000개
                }
                if continuation_token:
                    list_kwargs["ContinuationToken"] = continuation_token

                resp = self.s3_client.list_objects_v2(**list_kwargs)

                objects = resp.get("Contents", [])
                if not objects:
                    # 더 이상 삭제할 객체가 없으면 종료
                    break

                # delete_objects는 한 번에 여러 개 삭제 가능
                delete_params = {
                    "Bucket": self.bucket_name,
                    "Delete": {
                        "Objects": [{"Key": obj["Key"]} for obj in objects],
                        "Quiet": True,
                    },
                }
                del_resp = self.s3_client.delete_objects(**delete_params)

                deleted = del_resp.get("Deleted", [])
                deleted_count += len(deleted)

                logger.info(f"Deleted {len(deleted)} objects under prefix {prefix}")

                # 페이지네이션 처리
                if resp.get("IsTruncated"):
                    continuation_token = resp.get("NextContinuationToken")
                else:
                    break

            logger.info(f"Total deleted objects for {today.isoformat()} = {deleted_count}")

        except ClientError as e:
            logger.error(f"S3 delete_files_in_date_folder error: {e}")

        finally:
            return deleted_count
