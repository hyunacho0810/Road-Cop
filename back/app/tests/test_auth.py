# app/tests/test_auth.py

from datetime import datetime, timedelta, timezone

import pytest

from app.main import fastapi_app
from app.models import PoliceStation
from app.routers import auth as auth_router
from app.utils import auth_utils


# =========================================
# 공통 fixture: 경찰서 더미 데이터
# =========================================

@pytest.fixture
def station_seed(db):
    """
    /auth 관련 테스트에 사용할 기본 경찰서 더미 데이터
    """
    hashed_pw = auth_utils.hash_password("test_password")

    station = PoliceStation(
        station_code="TEST-STATION-001",
        station_name="Test Police Station",
        password=hashed_pw,
    )
    # 모델에 컬럼이 있다고 가정 가능 (코드에서 사용 중)
    station.address = "서울시 어딘가"
    station.allowed_ip_range = "0.0.0.0/0"

    db.add(station)
    db.commit()
    db.refresh(station)
    return station


# =========================================
# 공통: IP / 블랙리스트 / logout용 Redis mock
# =========================================

@pytest.fixture(autouse=True)
def mock_ip_and_blacklist(monkeypatch):
    """
    - get_client_ip: 항상 1.2.3.4 반환
    - is_ip_in_range: 기본은 True (허용)
    - blacklist_token: Redis 대신 no-op
    - is_token_blacklisted: 기본은 False
    """

    # IP 유틸
    def fake_get_client_ip(request):
        return "1.2.3.4"

    def always_true_ip(ip: str, cidr: str) -> bool:
        return True

    monkeypatch.setattr(auth_router, "get_client_ip", fake_get_client_ip)
    monkeypatch.setattr(auth_router, "is_ip_in_range", always_true_ip)

    # 토큰 블랙리스트 (refresh, logout에서 사용)
    def always_false_blacklisted(token: str) -> bool:
        return False

    monkeypatch.setattr(auth_router, "is_token_blacklisted", always_false_blacklisted)

    # logout에서 사용하는 blacklist_token을 no-op으로
    def fake_blacklist_token(token: str, expires_in: int):
        return None

    monkeypatch.setattr(auth_router, "blacklist_token", fake_blacklist_token)

    yield


# =========================================
# 1. /login 테스트들
# =========================================

def test_login_success(db, client, station_seed):
    """
    정상 로그인
    """
    payload = {
        "stationCode": "TEST-STATION-001",
        "password": "test_password",
    }

    res = client.post("/api/v1/auth/login", json=payload)
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    assert "data" in body

    data = body["data"]

    # BaseSchema 기준 camelCase 키 검사
    assert "accessToken" in data
    assert "refreshToken" in data
    assert data["tokenType"] == "Bearer"
    assert "expiresIn" in data

    station = data["station"]
    assert station["stationId"] == station_seed.id
    assert station["stationCode"] == station_seed.station_code
    assert station["stationName"] == station_seed.station_name
    assert station["address"] == station_seed.address


def test_login_invalid_credentials(db, client, station_seed):
    payload = {
        "stationCode": "TEST-STATION-001",
        "password": "wrong_password",
    }

    res = client.post("/api/v1/auth/login", json=payload)
    assert res.status_code == 401

    body = res.json()
    # FastAPI 기본 구조: {"detail": {...}}

    assert body["success"] is False
    assert "error" in body
    assert body["error"]["message"] == "경찰서 코드 또는 비밀번호가 올바르지 않습니다."


def test_login_ip_blocked(db, client, station_seed, monkeypatch):
    def always_false_ip(ip: str, cidr: str) -> bool:
        return False

    monkeypatch.setattr(auth_router, "is_ip_in_range", always_false_ip)

    payload = {
        "stationCode": "TEST-STATION-001",
        "password": "test_password",
    }

    res = client.post("/api/v1/auth/login", json=payload)
    assert res.status_code == 403

    body = res.json()

    assert body["success"] is False
    assert "error" in body
    assert body["error"]["message"] == "허용되지 않은 IP 주소에서의 접근입니다."


# =========================================
# 2. /refresh 테스트들
# =========================================

def test_refresh_access_token_success(db, client, station_seed):
    """
    유효한 refresh 토큰으로 새 access 토큰 발급
    """
    # 실제 create_refresh_token 사용 (auth_utils)
    refresh_token = auth_utils.create_refresh_token(
        data={"sub": station_seed.station_code}
    )

    headers = {"Authorization": f"Bearer {refresh_token}"}
    res = client.post("/api/v1/auth/refresh", headers=headers)
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    data = body["data"]

    assert "accessToken" in data
    assert data["tokenType"] == "Bearer"
    # expiresAt는 ISO 문자열 (camelCase)
    assert "expiresAt" in data


def test_refresh_blacklisted_token(db, client, station_seed, monkeypatch):
    """
    블랙리스트된 refresh 토큰 → 401
    """
    def always_true_blacklisted(token: str) -> bool:
        return True

    monkeypatch.setattr(auth_router, "is_token_blacklisted", always_true_blacklisted)

    headers = {"Authorization": "Bearer some-blacklisted-token"}
    res = client.post("/api/v1/auth/refresh", headers=headers)

    assert res.status_code == 401
    body = res.json()
    assert body["success"] is False
    assert body["error"]["message"] == "로그아웃된 토큰입니다."


def test_refresh_invalid_token(db, client, station_seed, monkeypatch):
    """
    형식은 JWT지만 refresh 타입이 아닌 토큰 → 401
    (verify_refresh_token이 None 반환하는 경우)
    """
    # type을 'access'로 만들어버려서 verify_refresh_token이 None 반환
    fake_refresh = auth_utils.create_access_token(
        data={"sub": station_seed.station_code}
    )

    headers = {"Authorization": f"Bearer {fake_refresh}"}
    res = client.post("/api/v1/auth/refresh", headers=headers)

    assert res.status_code == 401
    body = res.json()
    assert body["success"] is False
    assert body["error"]["message"] == "유효하지 않은 refresh 토큰입니다."


# =========================================
# 3. /logout 테스트
# =========================================

def test_logout_success(client):
    """
    단순 로그아웃: blacklist_token 호출 + 성공 응답
    (실제 Redis는 mock되어 no-op 상태)
    """
    headers = {"Authorization": "Bearer dummy-access-token"}

    res = client.post("/api/v1/auth/logout", headers=headers)
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    assert body["data"]["message"] == "로그아웃되었습니다."
