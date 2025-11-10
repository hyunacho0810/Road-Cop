import redis
from fastapi import HTTPException, status
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
REDIS_DB = os.getenv("REDIS_DB")
TOKEN_BLACKLIST_PREFIX = os.getenv("TOKEN_BLACKLIST_PREFIX")

# Redis 클라이언트 생성
try:
    redis_client = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        password=REDIS_PASSWORD,
        db=REDIS_DB,
        decode_responses=True,  # 중요! 이거 있어야 str로 반환
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True
    )
    # 연결 테스트
    redis_client.ping()
    print(f"✅ Redis 연결 성공: {REDIS_HOST}:{REDIS_PORT}")
except redis.ConnectionError as e:
    print(f"❌ Redis 연결 실패: {e}")
    raise


def blacklist_token(token: str, expires_in: int = 3600):
    """토큰을 블랙리스트에 추가"""
    try:
        redis_client.setex(
            f"{TOKEN_BLACKLIST_PREFIX}{token}",
            expires_in,
            "blacklisted"
        )
        print(f"🚫 토큰 블랙리스트 추가: {token[:10]}...")
    except redis.RedisError as e:
        print(f"❌ Redis 에러: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "error": {"message": "Token blacklisting failed"}}
        )

def is_token_blacklisted(token: str) -> bool:
    """토큰이 블랙리스트에 있는지 확인"""
    try:
        result = redis_client.exists(f"{TOKEN_BLACKLIST_PREFIX}{token}") == 1
        if result:
            print(f"⚠️ 블랙리스트 토큰 감지: {token[:10]}...")
        return result
    except redis.RedisError as e:
        print(f"❌ Redis 에러: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"success": False, "error": {"message": "Token validation failed"}}
        )

# 디버깅용 함수 (개발 중에만 사용)
def get_all_blacklisted_tokens():
    """모든 블랙리스트 토큰 조회 (개발용)"""
    try:
        keys = redis_client.keys(f"{TOKEN_BLACKLIST_PREFIX}*")
        return [key.replace(TOKEN_BLACKLIST_PREFIX, "") for key in keys]
    except redis.RedisError as e:
        return []

def clear_all_blacklist():
    """모든 블랙리스트 초기화 (개발용)"""
    try:
        keys = redis_client.keys(f"{TOKEN_BLACKLIST_PREFIX}*")
        if keys:
            redis_client.delete(*keys)
        print(f"🗑️ {len(keys)}개 블랙리스트 토큰 삭제됨")
    except redis.RedisError as e:
        print(f"❌ Redis 에러: {e}")