"""
위반 탐지 API 스키마 (Pydantic models)
"""
from typing import Optional, Dict, Union, List
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from app.schemas.base_schema import BaseSchema
from sqlalchemy import null


# ==================== Request ====================

class CreateViolationRequest(BaseSchema):
    cctv_id: int = Field(..., description="CCTV ID")
    violation_type_code: str = Field(..., description="위반 유형 코드")
    license_plate: str = Field(..., description="차량 번호")
    detected_at: str = Field(..., description="탐지 시각 (ISO 8601)")
    video_size: int = Field(..., description="영상 파일 크기 (bytes)")
    scene_image_size: int = Field(..., description="위반 장면 이미지 크기 (bytes)")
    plate_image_size: int = Field(..., description="번호판 이미지 크기 (bytes)")
    car_image_size: int = Field(..., description="차량 이미지 크기 (bytes)")
    metadata: Optional[Dict] = Field(None, description="추가 메타데이터")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "cctvId": 1,
                "violationTypeCode": "NO_TURN_SIGNAL",
                "licensePlate": "12가3456",
                "detectedAt": "2025-10-30T10:30:00Z",
                "videoSize": 1048576,
                "sceneImageSize": 102400,
                "plateImageSize": 51200,
                "carImageSize": 204800,
                "metadata": {
                    "weather": "clear",
                    "roadCondition": "dry"
                }
            }
        }
    )

# ==================== Response ====================

class UploadUrlInfo(BaseSchema):
    """개별 파일 업로드 URL 정보"""
    upload_url: str = Field(..., description="Pre-signed S3 업로드 URL")
    s3_key: str = Field(..., description="S3 객체 키")
    file_id: int = Field(..., description="미디어 파일 ID")
    expires_at: int = Field(..., description="URL 만료 시간 (초)")


class UploadUrls(BaseSchema):
    """모든 파일 업로드 URL 모음"""
    video: UploadUrlInfo
    scene_image: UploadUrlInfo
    plate_image: UploadUrlInfo
    car_image: UploadUrlInfo


class ViolationInfo(BaseSchema):
    """위반 정보"""
    type: str = Field(..., description="위반 유형명")
    fine_amount: int = Field(..., description="과태료 금액")


class CreateViolationData(BaseSchema):
    """이벤트 생성 응답 데이터"""
    violation_id: int = Field(..., description="생성된 이벤트 ID")
    status: str = Field(..., description="이벤트 상태")
    expires_at: str = Field(..., description="업로드 만료 시각 (ISO 8601)")
    uploads: UploadUrls = Field(..., description="파일 업로드 URL 정보")
    violation: ViolationInfo = Field(..., description="위반 정보")
    created_at: str = Field(..., description="이벤트 생성 시각 (ISO 8601)")


class CreateViolationResponse(BaseSchema):
    """이벤트 생성 응답"""
    success: bool = Field(..., description="성공 여부")
    data: CreateViolationData = Field(..., description="응답 데이터")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "violationId": 123,
                    "status": "uploading",
                    "expiresAt": "2025-10-31T11:30:00Z",
                    "uploads": {
                        "video": {
                            "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/a...",
                            "filePath": "2025/10/31/violation_123.mp4",
                            "fileId": 456,
                            "expiresAt": 3600
                        },
                        "sceneImage": {
                            "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/b...",
                            "filePath": "2025/10/31/violation_123_scene.jpg",
                            "fileId": 457,
                            "expiresAt": 3600
                        },
                        "plateImage": {
                            "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/c...",
                            "filePath": "2025/10/31/violation_123_plate.jpg",
                            "fileId": 458,
                            "expiresAt": 3600
                        },
                        "carImage": {
                            "uploadUrl": "https://traffic-violation-videos.s3.amazonaws.com/d...",
                            "filePath": "2025/10/31/violation_123_car.jpg",
                            "fileId": 459,
                            "expiresAt": 3600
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
    )

class CompleteUploadData(BaseSchema):
    """업로드 완료 응답 데이터"""
    violation_id: int = Field(..., description="이벤트 ID")
    status: str = Field(..., description="이벤트 상태")


class CompleteUploadResponse(BaseSchema):
    """업로드 완료 응답"""
    success: bool = Field(..., description="성공 여부")
    data: CompleteUploadData = Field(..., description="응답 데이터")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "violationId": 123,
                    "status": "pending"
                }
            }
        }
    )

# ==================== Read Violation ====================
class ReadViolationData(BaseSchema):
    """위반 이벤트 정보"""
    id: int = Field(..., description="위반 이벤트 ID")
    cctv_id: int = Field(..., description="CCTV ID")
    cctv_name: str = Field(..., description="CCTV 이름")
    license_plate: str = Field(..., description="차량 번호판")
    violation_type: str = Field(..., description="위반 유형명")
    detected_at: str = Field(..., description="탐지 시각 (ISO 8601)")
    media_files: Dict[str, str] = Field(..., description="미디어 파일 S3 경로 (key: file_type, value: S3 URL)")


class ReadViolationResponse(BaseSchema):
    """위반 이벤트 조회 응답"""
    success: bool = Field(..., description="성공 여부")
    data: Dict[str, Union[int, List[ReadViolationData]]] = Field(
        ...,
        description="응답 데이터 (total_count와 violations 포함)"
    )

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "total_count": 2,
                    "violations": [
                        {
                            "id": 123,
                            "cctv_id": 1,
                            "cctv_name": "도로 CCTV",
                            "license_plate": "12가3456",
                            "violation_type": "방향지시등 불이행",
                            "detected_at": "2025-10-31T10:30:00Z",
                            "media_files": {
                                "video": "2025/11/04/violation_123_video.mp4",
                                "scene": "2025/11/04/violation_123_scene.jpg",
                                "plate": "2025/11/04/violation_123_plate.jpg",
                                "car": "2025/11/04/violation_123_car.jpg"
                            }
                        }
                    ]
                }
            }
        }
    )

# OPTIONAL: Placeholder request schema if needed for future use
class ReadViolationRequest(BaseSchema):
    """위반 이벤트 조회 요청 (현재 사용되지 않음)"""
    pass  # 추후 필요한 필드가 있다면 여기에 추가

# ==================== Search Violation ====================
class SearchViolationData(BaseSchema):
    """검색된 위반 이벤트 정보"""
    violation_id: int = Field(..., description="위반 이벤트 ID")
    notice_id: int = Field(..., description="고지서 ID")
    notice_number: str = Field(..., description="고지서 번호")
    license_plate: str = Field(..., description="차량 번호판")
    violation_type: str = Field(..., description="위반 유형명")
    fine_amount: int = Field(..., description="과태료 금액")
    detected_at: str = Field(..., description="탐지 시각 (ISO 8601)")
    due_date: str = Field(..., description="납부 기한 (ISO 8601)")
    status: str = Field(..., description="이벤트 상태")
    media_files: Dict[str, str] = Field(..., description="미디어 파일 S3 경로")


class SearchViolationResponse(BaseSchema):
    """위반 이벤트 검색 응답"""
    success: bool = Field(..., description="성공 여부")
    data: SearchViolationData = Field(..., description="응답 데이터")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "violationId": 123,
                    "noticeId": 456,
                    "noticeNumber": "RN-2025-001",
                    "licensePlate": "12가3456",
                    "violationType": "방향지시등 불이행",
                    "fineAmount": 30000,
                    "detectedAt": "2025-11-04T14:30:00+09:00",
                    "dueDate": "2025-11-19T23:59:59+09:00",
                    "status": "pending",
                    "mediaFiles": {
                        "video": "2025/11/04/violation_123_video.mp4",
                        "scene": "2025/11/04/violation_123_scene.jpg",
                        "plate": "2025/11/04/violation_123_plate.jpg",
                        "car": "2025/11/04/violation_123_car.jpg"
                    }
                }
            }
        }
    )

class CCTVEventItem(BaseSchema):
    violation_id: int = Field(..., description="비정상주행 이벤트 ID")
    notice_number: str = Field(..., description="고지서 번호")
    violation_code: str = Field(..., description="비정상주행 이벤트 타입 코드")
    car_number: str = Field(..., description="감지한 차량 번호")
    violation_name: str = Field(..., description="비정상주행 이벤트 타입명")
    detected_at: datetime = Field(..., description="비정상주행 이벤트 감지 시각")

class CCTVEventData(BaseSchema):
    items: List[CCTVEventItem] = Field(..., description="비정상주행 이벤트 정보")
    total: int = Field(..., description="전체 이벤트 수")
    page: int = Field(..., description="현재 페이지 수")
    size: int = Field(..., description="현재 페이지에 나타나는 이벤트 수")
    total_pages: int = Field(..., description="전체 페이지 수")

class CCTVEventResponse(BaseSchema):
    success: bool = True
    data: CCTVEventData

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "items": [
                        {
                            "violationId": 34,
                            "noticeNumber": "NT-2025-000005",
                            "violationCode": "NO_TURN_SIGNAL",
                            "carNumber": "23가3790",
                            "violationName": "방향지시등 불이행",
                            "detectedAt": "2025-11-05T09:20:00"
                        }
                    ],
                    "total": 1,
                    "page": 1,
                    "size": 10,
                    "totalPages": 1
                }
            }
        }
    )

class ViolationDetailData(BaseSchema):
    code: str = Field(..., description="비정상주행 이벤트 타입 코드")
    car_number: str = Field(..., description="감지한 차량번호")
    violation_name: str = Field(..., description="비정상주행 이벤트 타입명")
    detected_at: datetime = Field(..., description="비정상주행 이벤트 감지시각")
    law: Optional[str] = Field(None, description="비정상주행 이벤트 관계법령")
    media_files: Dict[str, str] = Field(..., description="미디어 파일 S3 경로 (key: file_type, value: S3 URL)")

class ViolationDetailResponse(BaseSchema):
    success: bool = True
    data: ViolationDetailData

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "data": {
                    "code": "NO_TURN_SIGNAL",
                    "carNumber": "12가3456",
                    "violationName": "방향지시등 불이행",
                    "detectedAt": "2025-11-02T10:26:58.293157",
                    "law": "도로교통법 제 1조 2항",
                    "mediaFiles": {
                        "video": "2025/11/02/violation_123_video.mp4",
                        "scene": "2025/11/02/violation_123_scene.jpg",
                        "plate": "2025/11/02/violation_123_plate.jpg",
                        "car": "2025/11/02/violation_123_car.jpg"
                    }
                }
            }
        }
    )