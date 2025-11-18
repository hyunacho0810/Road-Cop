# app/tests/conftest.py

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import fastapi_app
from app.database import Base, get_db

# =========================
# 전역 테스트 DB 설정 (하나만 사용)
# =========================

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# FastAPI 의존성 override는 세션 전체에서 한 번만 걸어두면 됨
fastapi_app.dependency_overrides[get_db] = override_get_db


# =========================
# 공통 fixture들
# =========================

@pytest.fixture(scope="function")
def db():
    """
    각 테스트 함수마다 깨끗한 스키마를 만들고 끝나면 드랍.
    """
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """
    DB 스키마가 준비된 상태에서 TestClient 제공.
    db fixture를 의존하게 해서,
    client를 쓰는 테스트는 항상 fresh DB를 보장받음.
    """
    return TestClient(fastapi_app)
