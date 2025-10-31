"""
이벤트 저장 API 스키마 (Pydantic models)
"""
from typing import Optional
from pydantic import BaseModel, Field

# Request 모델
class CreateViolationRequest(BaseModel):
    cctvId: int
    violationTypeCode: str
    licensePlate: str
    detectedAt: str
    latitude: float
    longitude: float
    confidence: Optional[float] = None
    videoSize: int
    violationImageSize: int
    licensePlateImageSize: int
    thumbnailImageSize: int
    metadata: Optional[dict] = None