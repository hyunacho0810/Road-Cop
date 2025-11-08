from pydantic import BaseModel, Field
from datetime import datetime
from app.schemas.base_schema import BaseSchema

class QRVerificationData(BaseSchema):
    notice_number: str = Field(..., description="고지서 번호")
    video_url: str = Field(..., description="위반 영상 링크")
    due_date: datetime = Field(..., description="납부 기한")

class QRVerificationResponse(BaseSchema):
    success: bool = True
    data: QRVerificationData