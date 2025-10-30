
import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from jwt.exceptions import InvalidTokenError
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from sqlalchemy.orm import Session

load_dotenv()

from app.database import get_db
from app.models import PoliceStation
from app.schemas.auth import LoginRequest, LoginResponse, LogoutResponse
from app.utils.ip_utils import get_client_ip, is_ip_in_range

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

# 비밀번호 해싱 설정
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_HOURS = 8

security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """비밀번호 검증"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """JWT 액세스 토큰 생성"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "type": "access"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict):
    """JWT 리프레시 토큰 생성"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=REFRESH_TOKEN_EXPIRE_HOURS)
    to_encode.update({
        **data,
        "exp": expire,
        "type": "access"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except InvalidTokenError:
        return None

@router.post("/login", response_model=LoginResponse)
async def login(
        request: Request,
        login_data: LoginRequest,
        db: Session = Depends(get_db)
):
    """경찰서 로그인"""
    # 디버깅 로그 추가
    print("=== 로그인 시도 ===")
    print(f"받은 stationCode: {login_data.stationCode}")
    print(f"받은 password: {login_data.password}")

    # 1. 클라이언트 IP 추출
    client_ip = get_client_ip(request)
    print(f"클라이언트 IP: {client_ip}")

    # 2. 경찰서 조회
    police_station = db.query(PoliceStation).filter(
        PoliceStation.station_code == login_data.stationCode
    ).first()

    if not police_station:
        print(f"❌ 경찰서를 찾을 수 없음: {login_data.stationCode}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "data": {
                    "code": "AUTH_FAILED",
                    "message": "경찰서 코드 또는 비밀번호가 올바르지 않습니다."
                }
            }
        )

    print(f"✅ 경찰서 찾음: {police_station.station_name}")
    # print(f"DB 해시: {police_station.password}")

    # 3. 비밀번호 검증
    is_valid = verify_password(login_data.password, police_station.password)
    print(f"비밀번호 검증 결과: {is_valid}")

    if not is_valid:
        print("❌ 비밀번호 불일치")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "data": {
                    "code": "AUTH_FAILED",
                    "message": "경찰서 코드 또는 비밀번호가 올바르지 않습니다."
                }
            }
        )

    print("✅ 비밀번호 일치")

    # 4. IP 범위 검증
    if not is_ip_in_range(client_ip, police_station.allowed_ip_range):
        print("❌ IP 범위 불일치")
        print(f"허용된 IP 범위: {police_station.allowed_ip_range}")
        print(f"클라이언트 ip : {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "data": {
                    "code": "IP_NOT_ALLOWED",
                    "message": "허용되지 않은 IP 주소에서의 접근입니다."
                }
            }
        )

    print("✅ IP 검증 통과")
    
    # 5. JWT 토큰 생성
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": police_station.station_code,
            "station_id": police_station.id,
            "station_name": police_station.station_name
        },
        expires_delta=access_token_expires
    )

    refresh_token = create_refresh_token(
        data={
            "sub": police_station.station_code
        }
    )

    # 6. 응답 생성
    return {
        "success": True,
        "data": {
            "accessToken": access_token,
            "refreshToken": refresh_token,
            "tokenType": "Bearer",
            "expiresIn": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "station": {
                "stationId": police_station.id,
                "stationCode": police_station.station_code,
                "stationName": police_station.station_name,
                "address": police_station.address,
                "boundary": None  # boundary_polygon을 GeoJSON으로 변환합시다
            }
        }
    }


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    로그아웃
    
    - 토큰 무효화 (실제로는 Redis 등에 블랙리스트 저장 필요)
    """
    # 토큰을 블랙리스트에 추가하여 무효화해야됨
    # 현재는 클라이언트에서 토큰 삭제만으로 처리
    
    return {
        "success": True,
        "data": {
            "message": "로그아웃되었습니다."
        }
    }