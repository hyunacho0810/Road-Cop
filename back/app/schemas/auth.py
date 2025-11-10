"""
인증 API 스키마 (Pydantic models)
"""
from typing import Optional
from pydantic import Field, ConfigDict
from app.schemas.base_schema import BaseSchema, ErrorDetail, ErrorResponse

class LoginRequest(BaseSchema):
    """로그인 요청 스키마"""
    station_code: str = Field(..., description="경찰서 코드")
    password: str = Field(..., description="비밀번호")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "stationCode": "RC-1810357-12345",
                "password": "gangnam"
            }
        }
    )

class StationInfo(BaseSchema):
    """경찰서 정보"""
    station_id: int
    station_code: str
    station_name: str
    address: str
    boundary: Optional[dict] = None


class LoginData(BaseSchema):
    """로그인 응답 데이터"""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int
    station: StationInfo


class LoginResponse(BaseSchema):
    """로그인 응답"""
    success: bool = True
    data: LoginData

    model_config = ConfigDict(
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
    )

class LogoutData(BaseSchema):
    """로그아웃 응답 데이터"""
    message: str


class LogoutResponse(BaseSchema):
    """로그아웃 응답"""
    success: bool = True
    data: LogoutData

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "message": "로그아웃되었습니다."
                }
            }
        }
    )

class RefreshTokenData(BaseSchema):
    access_token: str
    token_type: str
    expires_at: str = Field(..., description="업로드 만료 시각 (ISO 8601)")

class RefreshTokenResponse(BaseSchema):
    """리프레시 토큰 응답"""
    success: bool = True
    data:RefreshTokenData

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "accessToken": "eyJhbGciOiJIU...",
                    "tokenType": "Bearer",
                    "expiresAt": "2025-10-31T11:30:00Z",
                }
            }
        }
    )

