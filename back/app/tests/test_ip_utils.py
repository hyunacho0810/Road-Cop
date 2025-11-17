# app/tests/test_ip_utils.py

from fastapi import Request
from starlette.testclient import TestClient

from app.main import fastapi_app
from app.utils.ip_utils import get_client_ip, is_ip_in_range


# --- 테스트용 엔드포인트 정의 (Request 객체 얻기용) ---

@fastapi_app.get("/test/ip/forwarded")
async def _test_ip_forwarded(request: Request):
    return {"ip": get_client_ip(request)}


@fastapi_app.get("/test/ip/real")
async def _test_ip_real(request: Request):
    return {"ip": get_client_ip(request)}


@fastapi_app.get("/test/ip/direct")
async def _test_ip_direct(request: Request):
    return {"ip": get_client_ip(request)}


# --- is_ip_in_range 테스트들 ---

def test_is_ip_in_range_none_allowed():
    # allowed_range 가 None/빈 문자열이면 모든 IP 허용
    assert is_ip_in_range("192.168.0.10", None) is True
    assert is_ip_in_range("192.168.0.10", "") is True


def test_is_ip_in_range_cidr_true():
    # 192.168.0.0/24 범위 안
    assert is_ip_in_range("192.168.0.10", "192.168.0.0/24") is True


def test_is_ip_in_range_cidr_false():
    # 192.168.0.0/24 범위 밖
    assert is_ip_in_range("192.168.1.10", "192.168.0.0/24") is False


def test_is_ip_in_range_single_ip_true():
    assert is_ip_in_range("10.0.0.1", "10.0.0.1") is True


def test_is_ip_in_range_single_ip_false():
    assert is_ip_in_range("10.0.0.2", "10.0.0.1") is False


def test_is_ip_in_range_invalid_client_ip():
    # 잘못된 client_ip -> ValueError 발생, 함수 내부에서 False 리턴
    assert is_ip_in_range("not-an-ip", "192.168.0.0/24") is False


def test_is_ip_in_range_invalid_range():
    # 잘못된 allowed_range -> ValueError 발생, 함수 내부에서 False 리턴
    assert is_ip_in_range("192.168.0.10", "invalid-range") is False


# --- get_client_ip 테스트들 ---

def test_get_client_ip_from_x_forwarded_for():
    client = TestClient(fastapi_app)

    res = client.get(
        "/test/ip/forwarded",
        headers={"X-Forwarded-For": "203.0.113.10, 1.2.3.4"}
    )
    body = res.json()
    # 첫 번째 IP 가 선택되어야 함
    assert body["ip"] == "203.0.113.10"


def test_get_client_ip_from_x_real_ip():
    client = TestClient(fastapi_app)

    res = client.get(
        "/test/ip/real",
        headers={"X-Real-IP": "198.51.100.7"}
    )
    body = res.json()
    assert body["ip"] == "198.51.100.7"


def test_get_client_ip_from_client_host():
    client = TestClient(fastapi_app)

    res = client.get("/test/ip/direct")
    body = res.json()
    # TestClient 환경에서는 보통 "testclient" 나 "127.0.0.1" 이 들어옴
    assert body["ip"] != "unknown"
    assert isinstance(body["ip"], str)
    assert len(body["ip"]) > 0
