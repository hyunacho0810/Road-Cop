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
from app.utils.redis_utils import is_token_blacklisted

from app.utils.redis_utils import blacklist_token

load_dotenv()

# 비밀번호 해싱 설정
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=10,
)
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


def create_refresh_token(data: dict, current_access_token: Optional[str] = None) -> str:
    """JWT 리프레시 토큰 생성"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=REFRESH_TOKEN_EXPIRE_HOURS)
    to_encode.update({
        "exp": expire,
        "type": "refresh",
        # Add the current access token to the refresh token payload
        "old_access_token": current_access_token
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
    """경찰서 JWT 토큰 검증"""
    # Redis 블랙리스트 체크
    if is_token_blacklisted(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그아웃된 토큰입니다."
        )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if not payload.get("station_id"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="station_id가 없습니다."
            )

        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_418_IM_A_TEAPOT,
            detail="토큰이 만료되었습니다."
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="올바르지 않은 토큰입니다."
        )


def verify_refresh_token(token: str) -> Optional[Dict]:
    """
      리프레시 토큰 검증

    Args:
      token: JWT 토큰 문자열

    Returns:
      payload dict 또는 None
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # 리프레시 토큰인지 확인
        if payload.get("type") != "refresh":
          return None

        # Retrieve the old access token from the payload
        old_access_token = payload.get("old_access_token")
        if old_access_token:
            # Blacklist the old access token
            blacklist_token(old_access_token, expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)

        return payload
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_418_IM_A_TEAPOT,
            detail="토큰이 만료되었습니다."
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="올바르지 않은 토큰입니다."
        )


def regenerate_access_token(refresh_token: str) -> Optional[str]:
    """
    리프레시 토큰을 사용하여 새 액세스 토큰 생성

    Args:
        refresh_token: 유효한 리프레시 토큰 문자열

    Returns:
        새로운 액세스 토큰 문자열 또는 None
    """

    refresh_payload = verify_refresh_token(refresh_token)

    if not refresh_payload:
        return None

    # 리프레시 토큰의 페이로드에서 필요한 데이터 추출
    access_token_data = {
        "station_id": refresh_payload.get("station_id"),
        "sub": refresh_payload.get("sub")
    }

    # 새 액세스 토큰 생성 (기본 만료 시간 사용)
    return create_access_token(access_token_data)


def handle_token_refresh(refresh_token: str) -> Optional[str]:
    """
    Attempt to generate a new access token using a valid refresh token

    Args:
      refresh_token: Current refresh token

    Returns:
      New access token or None if refresh is not possible
    """
    # First, verify the refresh token is valid and not expired
    refresh_payload = verify_refresh_token(refresh_token)

    if not refresh_payload:
        # Refresh token is invalid or expired
        return None

    # Generate a new access token
    new_access_token = regenerate_access_token(refresh_token)

    return new_access_token

# ==================== get current station =============

class CurrentStation:
    def __init__(self, id: int, code: str):
        self.id = id
        self.code = code

def get_current_station(
    creds: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> CurrentStation:
    token = creds.credentials

    # 1. Redis 블랙리스트 체크 (로그아웃된 토큰인지)
    if is_token_blacklisted(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="로그아웃된 토큰입니다."
        )

    # 2. 토큰 검증
    payload = verify_station_token(token)
    station_id = payload.get("station_id")

    # 3. DB 검증
    ps = db.get(PoliceStation, station_id)
    if not ps:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 계정입니다."
        )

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
            status_code=status.HTTP_418_IM_A_TEAPOT,
            detail="토큰이 만료되었습니다."
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="올바르지 않은 토큰입니다."
        )
