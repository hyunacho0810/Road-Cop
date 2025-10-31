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
    videoSize: int
    sceneImageSize: int
    licensePlateImageSize: int
    carImageSize: int
    metadata: Optional[dict] = None