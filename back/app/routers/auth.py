
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import jwt

from app.database import get_db
from app.models import PoliceStation
from app.schemas.auth import LoginRequest, LoginResponse, LogoutResponse
from app.utils.ip_utils import get_client_ip, is_ip_in_range

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

# 비밀번호 해싱 설정
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT 설정 (환경변수로 관리하는 것을 권장)
SECRET_KEY = "your-secret-key-change-this"  # TODO: 환경변수로 변경
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """비밀번호 검증"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """JWT 액세스 토큰 생성"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


@router.post("/login", response_model=LoginResponse)
async def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    경찰서 로그인
    
    - station_code와 password로 인증
    - IP 범위 검증
    - JWT 토큰 발급
    """
    # 1. 클라이언트 IP 추출
    client_ip = get_client_ip(request)
    
    # 2. 경찰서 조회
    police_station = db.query(PoliceStation).filter(
        PoliceStation.station_code == login_data.stationCode
    ).first()
    
    if not police_station:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "AUTH_FAILED",
                    "message": "경찰서 코드 또는 비밀번호가 올바르지 않습니다."
                },
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
    
    # 3. 비밀번호 검증
    if not verify_password(login_data.password, police_station.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "AUTH_FAILED",
                    "message": "경찰서 코드 또는 비밀번호가 올바르지 않습니다."
                },
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
    
    # 4. IP 범위 검증
    if not is_ip_in_range(client_ip, police_station.allowed_ip_range):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "code": "IP_NOT_ALLOWED",
                    "message": "허용되지 않은 IP 주소에서의 접근입니다.",
                    "details": {
                        "clientIp": client_ip,
                        "allowedIpRange": police_station.allowed_ip_range
                    }
                },
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
    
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
    
    # 6. 응답 생성
    return {
        "success": True,
        "data": {
            "accessToken": access_token,
            "refreshToken": access_token,  # TODO: 실제로는 별도의 refresh token 생성
            "tokenType": "Bearer",
            "expiresIn": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "station": {
                "stationId": police_station.id,
                "stationCode": police_station.station_code,
                "stationName": police_station.station_name,
                "address": police_station.address,
                "boundary": None  # TODO: boundary_polygon을 GeoJSON으로 변환
            }
        },
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    로그아웃
    
    - 토큰 무효화 (실제로는 Redis 등에 블랙리스트 저장 필요)
    """
    # TODO: 토큰을 블랙리스트에 추가하여 무효화
    # 현재는 클라이언트에서 토큰 삭제만으로 처리
    
    return {
        "success": True,
        "data": {
            "message": "로그아웃되었습니다.",
            "loggedOutAt": datetime.utcnow().isoformat() + "Z"
        },
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }