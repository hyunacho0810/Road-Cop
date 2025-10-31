"""
위반 탐지 API 스키마 (Pydantic models)
"""
from typing import Optional, Dict
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== Request ====================

class CreateViolationRequest(BaseModel):
    cctvId: int = Field(..., description="CCTV ID")
    violationTypeCode: str = Field(..., description="위반 유형 코드")
    licensePlate: str = Field(..., description="차량 번호판")
    detectedAt: str = Field(..., description="탐지 시각 (ISO 8601)")
    videoSize: int = Field(..., description="영상 파일 크기 (bytes)")
    sceneImageSize: int = Field(..., description="위반 장면 이미지 크기 (bytes)")
    licensePlateImageSize: int = Field(..., description="번호판 이미지 크기 (bytes)")
    carImageSize: int = Field(..., description="차량 이미지 크기 (bytes)")
    metadata: Optional[Dict] = Field(None, description="추가 메타데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "cctvId": 1,
                "violationTypeCode": "NO_TURN_SIGNAL",
                "licensePlate": "12가3456",
                "detectedAt": "2025-10-30T10:30:00Z",
                "videoSize": 1048576,
                "sceneImageSize": 102400,
                "licensePlateImageSize": 51200,
                "carImageSize": 204800,
                "metadata": {
                    "weather": "clear",
                    "roadCondition": "dry"
                }
            }
        }


# ==================== Response ====================

class UploadUrlInfo(BaseModel):
    """개별 파일 업로드 URL 정보"""
    uploadUrl: str = Field(..., description="Pre-signed S3 업로드 URL")
    s3Key: str = Field(..., description="S3 객체 키")
    fileId: int = Field(..., description="미디어 파일 ID")
    expiresIn: int = Field(..., description="URL 만료 시간 (초)")


class UploadUrls(BaseModel):
    """모든 파일 업로드 URL 모음"""
    video: UploadUrlInfo
    sceneImage: UploadUrlInfo
    licensePlateImage: UploadUrlInfo
    carImage: UploadUrlInfo


class ViolationInfo(BaseModel):
    """위반 정보"""
    type: str = Field(..., description="위반 유형명")
    fineAmount: int = Field(..., description="과태료 금액")


class CreateViolationData(BaseModel):
    """이벤트 생성 응답 데이터"""
    eventId: int = Field(..., description="생성된 이벤트 ID")
    status: str = Field(..., description="이벤트 상태")
    expiresAt: str = Field(..., description="업로드 만료 시각 (ISO 8601)")
    uploads: UploadUrls = Field(..., description="파일 업로드 URL 정보")
    violation: ViolationInfo = Field(..., description="위반 정보")
    createdAt: str = Field(..., description="이벤트 생성 시각 (ISO 8601)")


class CreateViolationResponse(BaseModel):
    """이벤트 생성 응답"""
    success: bool = Field(..., description="성공 여부")
    data: CreateViolationData = Field(..., description="응답 데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "eventId": 123,
                    "status": "uploading",
                    "expiresAt": "2025-10-31T11:30:00Z",
                    "uploads": {
                        "video": {
                            "uploadUrl": "https://s3.amazonaws.com/a...",
                            "s3Key": "videos/2025/10/31/event_123.mp4",
                            "fileId": 456,
                            "expiresIn": 3600
                        },
                        "sceneImage": {
                            "uploadUrl": "https://s3.amazonaws.com/b...",
                            "s3Key": "images/2025/10/31/event_123_scene.jpg",
                            "fileId": 457,
                            "expiresIn": 3600
                        },
                        "licensePlateImage": {
                            "uploadUrl": "https://s3.amazonaws.com/c...",
                            "s3Key": "images/2025/10/31/event_123_plate.jpg",
                            "fileId": 458,
                            "expiresIn": 3600
                        },
                        "carImage": {
                            "uploadUrl": "https://s3.amazonaws.com/d...",
                            "s3Key": "images/2025/10/31/event_123_car.jpg",
                            "fileId": 459,
                            "expiresIn": 3600
                        }
                    },
                    "violation": {
                        "type": "방향지시등 불이행",
                        "fineAmount": 30000
                    },
                    "createdAt": "2025-10-31T10:30:00Z"
                }
            }
        }


class CompleteUploadData(BaseModel):
    """업로드 완료 응답 데이터"""
    eventId: int = Field(..., description="이벤트 ID")
    status: str = Field(..., description="이벤트 상태")


class CompleteUploadResponse(BaseModel):
    """업로드 완료 응답"""
    success: bool = Field(..., description="성공 여부")
    data: CompleteUploadData = Field(..., description="응답 데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "eventId": 123,
                    "status": "pending"
                }
            }
        }