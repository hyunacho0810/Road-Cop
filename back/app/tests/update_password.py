# update_password.py
import os
from sqlalchemy import create_engine, text
from passlib.context import CryptContext
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("POSTGRESQL_DATABASE_URL")
engine = create_engine(DATABASE_URL)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 설정할 비밀번호
station_code = input("station code: ")
new_password = input("password: ")

# 해시 생성
hashed_password = pwd_context.hash(new_password)
print(f"새 비밀번호: {new_password}")
print(f"생성된 해시: {hashed_password}")

# DB 업데이트
with engine.begin() as conn:  # begin()을 사용하면 자동 커밋
    conn.execute(text("""
        UPDATE police_station 
        SET password = :password,
            updated_at = CURRENT_TIMESTAMP
        WHERE station_code = :station_code
    """), {"password": hashed_password})
    print("✅ 비밀번호가 업데이트되었습니다.")

# 검증
with engine.connect() as conn:
    result = conn.execute(text("""
        SELECT station_code, password FROM police_station
        WHERE station_code = :station_code
    """))
    row = result.fetchone()

    print("=== 업데이트 후 검증 ===")
    print(f"경찰서 코드: {row[0]}")
    print(f"저장된 해시: {row[1]}")

    if pwd_context.verify(new_password, row[1]):
        print("✅ 검증 성공! 이제 로그인 가능합니다.")
    else:
        print("❌ 검증 실패")