from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from app.schemas.base_schema import BaseSchema

class QRVerificationData(BaseSchema):
    notice_number: str = Field(..., description="Notice number")
    video_url: str = Field(..., description="S3 URL of the violation event video")
    expires_at: datetime = Field(..., description="Expiration time of the QR token")

class QRVerificationResponse(BaseSchema):
    success: bool = True
    data: QRVerificationData

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "notice_number": "NT-2025-000001",
                    "video_url": "2025/11/04/violation_123_video.mp4",
                    "expires_at": "2025-12-04"
                }
            }
        }
    )