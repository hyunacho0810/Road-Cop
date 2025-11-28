# test_redis.py
import redis
import json
import os
from dotenv import load_dotenv

load_dotenv()

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    password=os.getenv("REDIS_PASSWORD"),
    db=int(os.getenv("REDIS_DB", 0)),
    decode_responses=True
)


def test_redis():
    print("1. PING 테스트")
    print(redis_client.ping())

    print("\n2. 쓰기 테스트")
    key = "dashboard:snapshot:999"
    data = {"test": "data", "number": 123}
    json_data = json.dumps(data)

    result = redis_client.setex(key, 60, json_data)
    print(f"setex 결과: {result}")

    print("\n3. 읽기 테스트")
    read = redis_client.get(key)
    print(f"읽은 데이터: {read}")
    print(f"파싱 결과: {json.loads(read) if read else None}")

    print("\n4. TTL 확인")
    print(f"TTL: {redis_client.ttl(key)}초")

    print("\n5. 모든 키 조회")
    keys = redis_client.keys("dashboard:*")
    print(f"dashboard 관련 키들: {keys}")

    print("\n6. 삭제")
    redis_client.delete(key)
    print("삭제 완료")


if __name__ == "__main__":
    test_redis()