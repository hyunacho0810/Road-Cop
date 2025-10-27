from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# DB 연결 주소 정의: 개발 환경에서는 가벼운 sqlite 사용, 실제 배포 환경에서는 PostgreSQL 연결
SQLALCHEMY_DATABASE_URL = "sqlite:///roadcop.db"
# SQLALCHEMY_DATABASE_URL = "postgresql://user:password@postgresserver/db"

# SQLAlchemy engine 생성하기
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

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