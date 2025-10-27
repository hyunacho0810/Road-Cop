"""
인증 API 스키마 (Pydantic models)
"""
from typing import Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """로그인 요청 스키마"""
    stationCode: str = Field(..., description="경찰서 코드")
    password: str = Field(..., description="비밀번호")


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
    timestamp: str


class LogoutData(BaseModel):
    """로그아웃 응답 데이터"""
    message: str
    loggedOutAt: str


class LogoutResponse(BaseModel):
    """로그아웃 응답"""
    success: bool = True
    data: LogoutData
    timestamp: str


class ErrorDetail(BaseModel):
    """에러 상세"""
    code: str
    message: str
    details: Optional[dict] = None


class ErrorResponse(BaseModel):
    """에러 응답"""
    success: bool = False
    error: ErrorDetail
    timestamp: str