from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import Notice, VideoQR, MediaFile, ViolationEvent
from app.schemas.notice import QRVerificationResponse
from app.schemas.base_schema import ErrorResponse, COMMON_RESPONSES
from app.services.s3_service import S3Service

router = APIRouter(prefix="/api/v1/notices", tags=["notices"])

@router.get("/{noticeId}/qr",
    response_model=QRVerificationResponse,
    responses={
        **COMMON_RESPONSES,
        401: {"model": ErrorResponse, "description": "인증 실패"},
        403: {"model": ErrorResponse, "description": "인증 만료"},
        404: {"model": ErrorResponse, "description": "자료 없음"}
    }
)
def verify_notice_qr(
    noticeId: int,
    qrToken: str = Header(..., alias="X-QR-Token"),
    db: Session = Depends(get_db)
):
    # Find the notice by ID
    notice = db.query(Notice).filter(Notice.id == noticeId).first()
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당하는 고지서가 없습니다."
        )

    # Check if the QR token matches the notice's QR token
    video_qr = db.query(VideoQR).filter(
        VideoQR.qr_token == qrToken,
        VideoQR.notice_fk == notice.id
    ).first()

    if not video_qr:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 인증 토큰입니다."
        )

    # Check if QR token has expired
    if datetime.now() > video_qr.expires_at:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="인증 토큰이 만료됐습니다."
        )

    # Find the video file for this event
    media_file = db.query(MediaFile).join(ViolationEvent).filter(
        ViolationEvent.id == notice.violation_fk,
        MediaFile.file_type == "VIDEO"
    ).first()

    # Generate presigned URLs for media files
    s3_service = S3Service()

    if not media_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="고지서에 해당하는 영상이 없습니다."
        )

    media_path = s3_service.generate_download_url(media_file.file_path_s3)
    return {
        "success": True,
        "data": {
            "notice_number": notice.notice_number,
            "video_url": media_path,
            "due_date": notice.due_date
        }
    }