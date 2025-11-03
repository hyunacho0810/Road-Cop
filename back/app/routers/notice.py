from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import Notice, VideoQR, MediaFile, ViolationEvent

from pydantic import BaseModel, Field

class QRVerificationResponse(BaseModel):
    video_url: str = Field(..., description="S3 URL of the violation event video")
    expires_at: datetime = Field(..., description="Expiration time of the QR token")

router = APIRouter(
    prefix="/api/v1/notices",
    tags=["notices"]
)

@router.get("/{noticeId}/qr", response_model=QRVerificationResponse)
def verify_notice_qr(
    noticeId: int,
    qr_token: str,
    db: Session = Depends(get_db)
):
    # Find the notice by ID
    notice = db.query(Notice).filter(Notice.id == noticeId).first()
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notice not found"
        )

    # Check if the QR token matches the notice's QR token
    video_qr = db.query(VideoQR).filter(
        VideoQR.qr_token == qr_token,
        VideoQR.qr_token == notice.qr_fk
    ).first()

    if not video_qr:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid QR token"
        )

    # Check if QR token has expired
    if datetime.now() > video_qr.expires_at:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="QR token has expired"
        )

    # Find the video file for this event
    media_file = db.query(MediaFile).join(ViolationEvent).filter(
        ViolationEvent.id == notice.event_fk,
        MediaFile.file_type == "video" # TODO 대문자로 할건지 정해야 함
    ).first()

    if not media_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found for this notice"
        )

    return {
        "video_url": media_file.file_path_s3,
        "expires_at": video_qr.expires_at
    }