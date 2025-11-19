# app/services/video_transcoder.py
from __future__ import annotations

import logging
import subprocess
import tempfile
from pathlib import Path

from botocore.exceptions import ClientError

from app.services.s3_service import S3Service

logger = logging.getLogger("uvicorn.error")


class VideoTranscoder:
    """
    S3에 저장된 위반 영상(mp4v 등)을 H.264 MP4로 변환하는 서비스

    - S3에서 원본 다운로드
    - ffmpeg로 H.264(libx264)로 재인코딩
    - S3에 동일 key로 덮어쓰기 (ContentType=video/mp4)
    """

    def __init__(self, s3_service: S3Service) -> None:
        self.s3 = s3_service

    def transcode_to_h264(self, video_key: str) -> bool:
        """
        주어진 S3 object key의 영상을 H.264 MP4로 재인코딩하여 덮어쓴다.

        Args:
            video_key: S3 object key (예: '2025/12/18/violation_195_video.mp4')

        Returns:
            bool: 성공 여부
        """
        bucket = self.s3.bucket_name
        logger.info(f"[Transcode] Start H.264 transcode for s3://{bucket}/{video_key}")

        # S3에 실제로 파일이 있는지 먼저 확인
        if not self.s3.check_file_exists(video_key):
            logger.error(f"[Transcode] S3 object not found: s3://{bucket}/{video_key}")
            return False

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir_path = Path(tmpdir)
                input_path = tmpdir_path / "input.mp4"
                output_path = tmpdir_path / "output_h264.mp4"

                # 1) S3 → 로컬 다운로드
                logger.info(f"[Transcode] Downloading original video to {input_path}")
                self.s3.s3_client.download_file(
                    bucket,
                    video_key,
                    str(input_path)
                )

                # 2) ffmpeg로 H.264 재인코딩
                #    - libx264 사용 (소프트웨어 인코더)
                #    - -movflags +faststart : moov atom을 앞쪽으로 옮겨 웹 스트리밍 친화적으로
                cmd = [
                    "ffmpeg",
                    "-y",                      # 덮어쓰기
                    "-i", str(input_path),
                    "-c:v", "libx264",
                    "-preset", "veryfast",
                    "-crf", "23",
                    "-movflags", "+faststart",
                    "-an",                     # 오디오 없앰 (필요하면 빼도 됨)
                    str(output_path),
                ]

                logger.info(f"[Transcode] Running ffmpeg: {' '.join(cmd)}")
                result = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )

                if result.returncode != 0:
                    logger.error(
                        "[Transcode] ffmpeg failed (code=%s): %s",
                        result.returncode,
                        result.stderr.decode("utf-8", errors="ignore"),
                    )
                    return False

                if not output_path.exists() or output_path.stat().st_size == 0:
                    logger.error("[Transcode] Output file missing or empty: %s", output_path)
                    return False

                # 3) 변환된 파일을 S3에 동일 key로 업로드 (덮어쓰기)
                logger.info(
                    f"[Transcode] Uploading H.264 video back to s3://{bucket}/{video_key}"
                )
                with open(output_path, "rb") as f:
                    self.s3.s3_client.upload_fileobj(
                        f,
                        bucket,
                        video_key,
                        ExtraArgs={
                            "ContentType": "video/mp4",
                            "ContentDisposition": "inline",
                        }
                    )

        except ClientError as e:
            logger.error(f"[Transcode] S3 error while transcoding {video_key}: {e}")
            return False
        except FileNotFoundError as e:
            logger.error(f"[Transcode] Local file error: {e}")
            return False
        except Exception as e:
            logger.error(f"[Transcode] Unexpected error: {e}")
            return False

        logger.info(f"[Transcode] Successfully transcoded video to H.264: {video_key}")
        return True
