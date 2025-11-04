from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# 환경변수에서 DB URL 가져오기
# 개발: SQLite, 프로덕션: PostgreSQL
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./roadcop.db"  # 기본값 (환경변수 없을 때)
)

# SQLAlchemy engine 생성하기
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    # SQLite 전용 설정
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
else:
    # PostgreSQL 설정
    engine = create_engine(SQLALCHEMY_DATABASE_URL)

# DB 세션 생성하기
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class 생성하기
Base = declarative_base()

# DB 세션 의존성 함수 추가
def get_db():
    """
    FastAPI 의존성으로 사용되는 DB 세션 생성 함수
    요청마다 새로운 세션을 생성하고, 요청 완료 후 자동으로 닫음
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()