# app/utils/auth_utils.py
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

import jwt
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError, ExpiredSignatureError
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from dotenv import load_dotenv

from sqlalchemy.orm import Session
from app.database import get_db
from app.models import PoliceStation, VideoQR

load_dotenv()

# 비밀번호 해싱 설정
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_HOURS = 8
CCTV_TOKEN_EXPIRE_DAYS = 30
security = HTTPBearer(auto_error=True)

if not SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY environment variable is not set")


# ==================== 비밀번호 관련 ====================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """비밀번호 검증"""
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    """비밀번호 해싱"""
    return pwd_context.hash(password)


# ==================== 경찰서(관리자) 토큰 ====================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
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


def create_refresh_token(data: dict) -> str:
    """JWT 리프레시 토큰 생성"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=REFRESH_TOKEN_EXPIRE_HOURS)
    to_encode.update({
        "exp": expire,
        "type": "refresh"
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> Optional[Dict]:
    """토큰 검증 (기본)"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except InvalidTokenError:
        return None


def verify_station_token(token: str) -> Dict:
    """
    경찰서 JWT 토큰 검증 (HTTPException 발생)

    Args:
        token: JWT 토큰 문자열

    Returns:
        payload dict

    Raises:
        HTTPException: 토큰이 유효하지 않거나 만료된 경우
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if not payload.get("station_id"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: station_id missing"
            )

        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="토큰이 만료되었습니다."
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="올바르지 않은 토큰입니다."
        )

class CurrentStation:
    def __init__(self, id: int, code: str):
        self.id = id
        self.code = code

def get_current_station(
    creds: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> CurrentStation:
    payload = verify_station_token(creds.credentials)
    station_id = payload.get("station_id")
    station_code = payload.get("sub")

    if not station_id or not station_code:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Malformed token payload")

    ps = db.get(PoliceStation, station_id)
    if not ps or ps.station_code != station_code:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account not found or mismatched")

    return CurrentStation(id=ps.id, code=ps.station_code)


# ==================== QR 토큰 ====================

def generate_qr_token(expires_days: int = 60) -> Dict[str, Any]:
    """
    비정상주행 영상 QR 토큰 생성
    - 32자 16진수 랜덤 토큰
    - VideoQR 테이블에 저장하여 1회성 검증
    """
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=expires_days)

    token = secrets.token_hex(3)  # abcd12

    return {
        "qr_token": token,
        "expires_at": expires_at,
        "created_at": now
    }


def verify_qr_token(token: str, db: Session) -> Optional[VideoQR]:
    """토큰이 DB에 있고 만료 안됐는지만 확인"""
    video_qr = db.query(VideoQR).filter(
        VideoQR.qr_token == token,
        VideoQR.expires_at > datetime.now(timezone.utc)
    ).first()

    return video_qr

# ==================== CCTV(엣지 디바이스) 토큰 ====================

def create_cctv_token(cctv_id: int, station_fk: int) -> Dict[str, any]:
    """
    CCTV용 JWT 토큰 생성

    Args:
        cctv_id: CCTV ID
        station_fk: 관할 경찰서 FK

    Returns:
        {
            "token": "eyJhbGc...",
            "expires_at": datetime,
            "issued_at": datetime
        }
    """
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=CCTV_TOKEN_EXPIRE_DAYS)

    payload = {
        "cctv_id": cctv_id,
        "station_fk": station_fk,
        "iat": now,
        "exp": expires_at,
        "type": "cctv"
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "token": token,
        "expires_at": expires_at,
        "issued_at": now
    }


def verify_cctv_token(token: str) -> Dict:
    """
    CCTV JWT 토큰 검증

    Args:
        token: JWT 토큰 문자열

    Returns:
        payload dict

    Raises:
        HTTPException: 토큰이 유효하지 않거나 만료된 경우
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if not payload.get("cctv_id"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: cctv_id missing"
            )

        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="토큰이 만료되었습니다."
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="올바르지 않은 토큰입니다."
        )