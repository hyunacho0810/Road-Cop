from typing import Optional

import redis
import redis.asyncio as aioredis
from fastapi import HTTPException, status
from datetime import datetime, timezone, timedelta
import os
from dotenv import load_dotenv
import json

load_dotenv()
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
REDIS_DB = os.getenv("REDIS_DB")
TOKEN_BLACKLIST_PREFIX = os.getenv("TOKEN_BLACKLIST_PREFIX")
DASHBOARD_SNAPSHOT_PREFIX = os.getenv("DASHBOARD_SNAPSHOT_PREFIX")
DASHBOARD_SNAPSHOT_TTL = os.getenv("DASHBOARD_SNAPSHOT_TTL")

# 🔥 디버깅: 환경변수 출력
print("🔍 Redis 환경변수 확인:")
print(f"  REDIS_HOST: {REDIS_HOST}")
print(f"  REDIS_PORT: {REDIS_PORT} (type: {type(REDIS_PORT)})")
print(f"  REDIS_PASSWORD: {'***' if REDIS_PASSWORD else 'None'} (length: {len(REDIS_PASSWORD) if REDIS_PASSWORD else 0})")
print(f"  REDIS_DB: {REDIS_DB} (type: {type(REDIS_DB)})")

# Redis 클라이언트 생성
try:
    redis_client = redis.Redis(
        host=REDIS_HOST,
        port=int(REDIS_PORT),
        password=REDIS_PASSWORD if REDIS_PASSWORD else None,
        db=int(REDIS_DB),
        decode_responses=True,  # 중요! 이거 있어야 str로 반환
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True
    )
    # 연결 테스트
    redis_client.ping()
    print(f"✅ Redis 연결 성공(동기): {REDIS_HOST}:{REDIS_PORT}")
except redis.ConnectionError as e:
    print(f"❌ Redis 연결 실패: {e}")
    raise

# ========== 🔥 Socket.IO용 비동기 Redis URL 생성 ==========
def get_redis_url() -> str:
    """Socket.IO AsyncRedisManager용 URL 반환"""

    # 환경변수 검증
    if not REDIS_HOST or not REDIS_PORT or not REDIS_DB:
        raise ValueError("Redis 환경변수가 설정되지 않았습니다")

    # 🔥 중요: URL 인코딩이 필요한 특수문자 처리
    from urllib.parse import quote_plus

    host = REDIS_HOST
    port = REDIS_PORT  # 문자열 그대로 사용 (URL에서는 문자열)
    db = REDIS_DB

    # 비밀번호가 있으면 URL 인코딩 (특수문자 대응)
    if REDIS_PASSWORD:
        # 🔥 비밀번호 URL 인코딩
        encoded_password = quote_plus(REDIS_PASSWORD)
        url = f"redis://:{encoded_password}@{host}:{port}/{db}"
    else:
        url = f"redis://{host}:{port}/{db}"

    # 디버깅용 출력 (비밀번호 마스킹)
    safe_url = url.replace(encoded_password if REDIS_PASSWORD else "", "***")
    print(f"🔗 생성된 Redis URL: {safe_url}")

    return url

# ========== 비동기 Redis 연결 테스트 함수 ==========
async def test_async_redis_connection():
    """비동기 Redis 연결 테스트"""
    try:
        redis_url = get_redis_url()
        async_redis_client = await aioredis.from_url(
            redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        await async_redis_client.ping()
        print(f"✅ Redis 연결 성공 (비동기): {REDIS_HOST}:{REDIS_PORT}")
        await async_redis_client.close()
        return True
    except Exception as e:
        print(f"❌ Redis 비동기 연결 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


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

def cache_station_snapshot(station_id: int, snapshot_data: dict, ttl: int = DASHBOARD_SNAPSHOT_TTL):
    """경찰서별 대시보드 스냅샷 캐싱"""
    try:
        key = f"{DASHBOARD_SNAPSHOT_PREFIX}{station_id}"
        redis_client.setex(
            key,
            ttl,
            json.dumps(snapshot_data, default=str)  # datetime 직렬화 대응
        )
        print(f"✅ 대시보드 캐시 저장: station_{station_id}")
    except redis.RedisError as e:
        print(f"❌ 캐시 저장 실패: {e}")

def get_cached_station_snapshot(station_id: int) -> Optional[dict]:
    """캐시된 스냅샷 조회"""
    try:
        key = f"{DASHBOARD_SNAPSHOT_PREFIX}{station_id}"
        cached = redis_client.get(key)
        if cached:
            print(f"🎯 캐시 히트: station_{station_id}")
            return json.loads(cached)
        print(f"💨 캐시 미스: station_{station_id}")
        return None
    except redis.RedisError as e:
        print(f"❌ 캐시 조회 실패: {e}")
        return None

def invalidate_station_snapshot(station_id: int):
    """새 이벤트 발생 시 캐시 무효화"""
    try:
        key = f"{DASHBOARD_SNAPSHOT_PREFIX}{station_id}"
        deleted = redis_client.delete(key)
        if deleted:
            print(f"🗑️ 캐시 무효화: station_{station_id}")
    except redis.RedisError as e:
        print(f"❌ 캐시 무효화 실패: {e}")

def get_cache_ttl(station_id: int) -> int:
    """캐시 남은 시간 확인 (디버깅용)"""
    try:
        key = f"{DASHBOARD_SNAPSHOT_PREFIX}{station_id}"
        return redis_client.ttl(key)
    except redis.RedisError:
        return -1


CACHE_STATS_KEY = "cache:stats:dashboard"


def record_cache_hit():
    """캐시 히트 기록"""
    try:
        redis_client.hincrby(CACHE_STATS_KEY, "hits", 1)
    except redis.RedisError:
        pass


def record_cache_miss():
    """캐시 미스 기록"""
    try:
        redis_client.hincrby(CACHE_STATS_KEY, "misses", 1)
    except redis.RedisError:
        pass


def get_cache_stats() -> dict:
    """캐시 통계 조회"""
    try:
        stats = redis_client.hgetall(CACHE_STATS_KEY)
        hits = int(stats.get("hits", 0))
        misses = int(stats.get("misses", 0))
        total = hits + misses
        hit_rate = (hits / total * 100) if total > 0 else 0

        return {
            "hits": hits,
            "misses": misses,
            "total_requests": total,
            "hit_rate_percent": round(hit_rate, 2)
        }
    except redis.RedisError:
        return {"error": "Redis connection failed"}


def reset_cache_stats():
    """통계 초기화"""
    try:
        redis_client.delete(CACHE_STATS_KEY)
    except redis.RedisError:
        pass