from pydantic import BaseModel, Field
from datetime import datetime
from app.schemas.base_schema import BaseSchema

class QRVerificationData(BaseSchema):
    notice_number: str = Field(..., description="Notice number")
    video_url: str = Field(..., description="S3 URL of the violation event video")
    expires_at: datetime = Field(..., description="Expiration time of the QR token")

class QRVerificationResponse(BaseSchema):
    success: bool = True
    data: QRVerificationData