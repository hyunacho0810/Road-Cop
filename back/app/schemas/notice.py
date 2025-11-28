from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from app.schemas.base_schema import BaseSchema

class QRVerificationData(BaseSchema):
    notice_number: str = Field(..., description="고지서 번호")
    video_url: str = Field(..., description="위반 영상 링크")
    due_date: datetime = Field(..., description="납부 기한")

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