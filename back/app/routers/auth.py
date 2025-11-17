# app/routers/auth.py
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status, Body
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PoliceStation
from app.schemas.auth import LoginRequest, LoginResponse, LogoutResponse, RefreshTokenResponse
from app.schemas.base_schema import ErrorResponse
from app.utils.ip_utils import get_client_ip, is_ip_in_range
from app.utils.auth_utils import (
    verify_password,
    create_access_token,
    create_refresh_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    is_token_blacklisted,
    verify_refresh_token
)
from app.utils.redis_utils import blacklist_token

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
security = HTTPBearer()


@router.post(
    "/login",
    response_model=LoginResponse,
    responses={
        401: {"model": ErrorResponse, "description": "인증 실패"},
        403: {"model": ErrorResponse, "description": "IP 차단"}
    },
)
async def login(
        request: Request,
        login_data: LoginRequest,
        db: Session = Depends(get_db)
):
    """경찰서 로그인"""
    # 1. 클라이언트 IP 추출
    client_ip = get_client_ip(request)

    # 2. 로그인 정보 검증
    police_station = db.query(PoliceStation).filter(
        PoliceStation.station_code == login_data.station_code
    ).first()

    if not police_station or not verify_password(login_data.password, police_station.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "message": "경찰서 코드 또는 비밀번호가 올바르지 않습니다."
                }
            }
        )

    # 3. IP 범위 검증
    if not is_ip_in_range(client_ip, police_station.allowed_ip_range):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "message": "허용되지 않은 IP 주소에서의 접근입니다."
                }
            }
        )

    # 4. JWT 토큰 생성
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": police_station.station_code,
            "station_id": police_station.id,
            "station_name": police_station.station_name
        },
        expires_delta=access_token_expires
    )

    # Pass the current access token when creating a refresh token
    refresh_token = create_refresh_token(
        data={
            "sub": police_station.station_code
        },
        current_access_token=access_token  # Pass the current access token
    )

    # 5. 응답 생성
    return {
        "success": True,
        "data": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "station": {
                "station_id": police_station.id,
                "station_code": police_station.station_code,
                "station_name": police_station.station_name,
                "address": police_station.address,
            }
        }
    }

@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_access_token(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        db: Session = Depends(get_db)
):
    """액세스 토큰 갱신"""

    refresh_token = credentials.credentials

    # 1. refresh 토큰 블랙리스트 체크
    if is_token_blacklisted(refresh_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그아웃된 토큰입니다."
        )

    # 2. refresh 토큰 검증
    payload = verify_refresh_token(refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 refresh 토큰입니다."
        )

    # 3. 기존 access token 블랙리스트 등록
    blacklist_token(credentials.credentials, expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)

    # 4. 새 access token 발급
    station_code = payload.get("sub")
    station = db.query(PoliceStation).filter(
        PoliceStation.station_code == station_code
    ).first()

    if not station:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 계정입니다."
        )

    new_access_token = create_access_token(
        data={
            "sub": station.station_code,
            "station_id": station.id,
            "station_name": station.station_name
        }
    )

    return {
        "success": True,
        "data": {
            "access_token": new_access_token,
            "token_type": "Bearer",
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        }
    }


@router.post("/logout", response_model=LogoutResponse)
async def logout(
        credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """로그아웃"""
    # Blacklist the current access token
    blacklist_token(credentials.credentials, expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)

    return {
        "success": True,
        "data": {
            "message": "로그아웃되었습니다."
        }
    }