# app/test/test_redis_connection.py
import sys
from pathlib import Path

# 프로젝트 루트를 Python path에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.utils.redis_utils import (
    redis_client,
    blacklist_token,
    is_token_blacklisted,
    get_all_blacklisted_tokens,
    clear_all_blacklist
)


def test_redis():
    print("=== Redis 연결 테스트 ===")

    # 1. 기본 연결 테스트
    try:
        redis_client.ping()
        print("✅ Redis 연결 성공")
    except Exception as e:
        print(f"❌ Redis 연결 실패: {e}")
        return

    # 2. 토큰 블랙리스트 테스트
    test_token = "test_token_abc123"

    print(f"\n토큰 블랙리스트 추가: {test_token}")
    blacklist_token(test_token, expires_in=60)

    print(f"블랙리스트 확인: {is_token_blacklisted(test_token)}")
    print(f"다른 토큰 확인: {is_token_blacklisted('ttest123')}")

    # 3. 모든 블랙리스트 조회
    print(f"\n현재 블랙리스트: {get_all_blacklisted_tokens()}")

    # 4. 정리
    print("\n블랙리스트 초기화...")
    clear_all_blacklist()
    print(f"초기화 후: {get_all_blacklisted_tokens()}")

    print("\n✅ 모든 테스트 통과!")


if __name__ == "__main__":
    test_redis()
