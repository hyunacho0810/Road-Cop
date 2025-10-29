from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# DB 연결 주소 정의
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# SQLAlchemy engine 생성하기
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