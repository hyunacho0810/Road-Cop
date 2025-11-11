"""
AWS S3 서비스
교통 법규 위반 프로젝트용 S3 유틸리티
Pre-signed URL 생성 및 파일 관리 기능 제공
"""
import os
import boto3
from botocore.exceptions import ClientError
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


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
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=self.aws_access_key_id,
                aws_secret_access_key=self.aws_secret_access_key,
                region_name=self.aws_region
            )

        logger.info(f"S3 Service initialized. Bucket: {self.bucket_name}, Region: {self.aws_region}")

    # ---------------------------
    # 기본 presigned URL 생성기
    # ---------------------------
    def generate_presigned_url(
        self,
        s3_key: str,
        content_type: str,
        file_size: Optional[int] = None,
        expiration: int = 3600
    ) -> Optional[str]:
        """
        파일 업로드용 Pre-signed URL 생성
        
        Args:
            s3_key: S3 키 (예: videos/2024/10/29/event_123.mp4)
            content_type: MIME 타입 (예: video/mp4, image/jpeg)
            file_size: 파일 크기 (bytes, 선택사항)
            expiration: URL 유효 시간 (초, 기본: 3600 = 1시간)
        
        Returns:
            str: Pre-signed upload URL 또는 None
        """
        try:
            params = {
                'Bucket': self.bucket_name,
                'Key': s3_key,
                'ContentType': content_type
            }
            
            if file_size is not None:
                params['ContentLength'] = file_size
            
            url = self.s3_client.generate_presigned_url(
                'put_object',
                Params=params,
                ExpiresIn=expiration
            )
            
            logger.info(f"Generated presigned upload URL: {s3_key}")
            return url
            
        except ClientError as e:
            logger.error(f"Presigned URL generation error: {e}")
            return None
    
    def generate_presigned_download_url(
        self,
        s3_key: str,
        expiration: int = 3600
    ) -> Optional[str]:
        """
        파일 다운로드용 Pre-signed URL 생성
        
        Args:
            s3_key: S3 키
            expiration: URL 유효 시간 (초, 기본: 1시간)
        
        Returns:
            str: Pre-signed download URL 또는 None
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key
                },
                ExpiresIn=expiration
            )
            return url
            
        except ClientError as e:
            logger.error(f"Presigned download URL generation error: {e}")
            return None
    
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
