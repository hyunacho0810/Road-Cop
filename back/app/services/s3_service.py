# app/services/s3_service.py
"""
S3 Utility Service for generating pre-signed URLs
"""
from __future__ import annotations

import os
from typing import Dict, Optional

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()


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
        self.bucket_name = bucket_name or os.getenv("AWS_S3_BUCKET_NAME")
        self.region = region or os.getenv("AWS_REGION", "ap-northeast-2")
        self.s3_client = boto3.client("s3", region_name=self.region)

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
        if content_type:
            params["ContentType"] = content_type

        try:
            return self.s3_client.generate_presigned_url(
                ClientMethod=method,
                Params=params,
                ExpiresIn=expiration,
            )
        except ClientError as e:
            # 실무에서는 logger.warning/exception으로 남기는 게 좋음
            print(f"[S3 presigned URL 생성 실패] key={object_key}, error={e}")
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
