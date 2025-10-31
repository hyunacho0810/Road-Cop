"""
인증 API 스키마 (Pydantic models)
"""
from typing import Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """로그인 요청 스키마"""
    stationCode: str = Field(..., description="경찰서 코드")
    password: str = Field(..., description="비밀번호")

    class Config:
        json_schema_extra = {
            "example": {
                "stationCode": "RC-1810357-12345",
                "password": "gangnam"
            }
        }


class StationInfo(BaseModel):
    """경찰서 정보"""
    stationId: int
    stationCode: str
    stationName: str
    address: str
    boundary: Optional[dict] = None


class LoginData(BaseModel):
    """로그인 응답 데이터"""
    accessToken: str
    refreshToken: str
    tokenType: str = "Bearer"
    expiresIn: int
    station: StationInfo


class LoginResponse(BaseModel):
    """로그인 응답"""
    success: bool = True
    data: LoginData

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "accessToken": "eyJhbGciOiJIU...",
                    "refreshToken": "eyJhbGciOiJI...",
                    "tokenType": "Bearer",
                    "expiresIn": 3600,
                    "station": {
                        "stationId": 1,
                        "stationCode": "RC-1810357-12345",
                        "stationName": "강남경찰서",
                        "address": "서울특별시 강남구 테헤란로 114",
                        "boundary": {
                            "type": "Polygon",
                            "coordinates": [
                                [
                                    [127.0276, 37.4979],
                                    [127.0276, 37.4979],
                                    [127.0276, 37.4979],
                                    [127.0276, 37.4979],
                                    [127.0276, 37.4979]
                                ]
                            ]
                        }
                    }
                }
            }
        }

class LogoutData(BaseModel):
    """로그아웃 응답 데이터"""
    message: str


class LogoutResponse(BaseModel):
    """로그아웃 응답"""
    success: bool = True
    data: LogoutData

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "message": "로그아웃되었습니다."
                }
            }
        }

class ErrorDetail(BaseModel):
    """에러 상세"""
    code: str
    message: str
    details: Optional[dict] = None


class ErrorResponse(BaseModel):
    """에러 응답"""
    success: bool = False
    error: ErrorDetail

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": {
                    "code": "AUTH_FAILED",
                    "message": "경찰서 코드 또는 비밀번호가 올바르지 않습니다.",
                    "details": None
                }
            }
        }