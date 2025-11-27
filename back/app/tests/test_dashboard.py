# app/tests/test_dashboard.py

from datetime import datetime, timedelta, timezone

import pytest

from app.main import fastapi_app
from app.routers import dashboards as dashboards_router
from app.utils.auth_utils import CurrentStation, get_current_station
from app.models import PoliceStation, CCTV, ViolationType, ViolationEvent


# =====================================================
# 0. 순수 함수 station_snapshot 유닛 테스트
# =====================================================

def test_station_snapshot_no_cctv(db):
    """
    cctv_ids가 비어 있으면 0/빈 값들로 나오는지 확인
    """
    snapshot = dashboards_router.station_snapshot(db=db, cctv_ids=[])

    assert snapshot["status"]["today_total"] == 0
    assert snapshot["status"]["today_by_type"] == []
    assert snapshot["per_cctv_map"] == {}


# =====================================================
# 공통 시드: 경찰서 + CCTV + 위반 타입 + 오늘 이벤트 2건
# =====================================================

@pytest.fixture
def station_with_data(db):
    # 1) 경찰서
    station = PoliceStation(
        station_code="TEST-STATION-001",
        station_name="Test Police Station",
        password="dummy_password",
    )
    station.address = "서울 어딘가"
    db.add(station)
    db.flush()  # station.id 생성

    # 2) CCTV
    cctv = CCTV(
        station_fk=station.id,
        cctv_name="Test CCTV",
        x_coord=127.0,
        y_coord=37.0,
        external_url="http://example.com",
        is_active=True,
    )
    db.add(cctv)
    db.flush()

    # 3) 위반 타입
    vt = ViolationType(
        code="LC",
        violation_name="실선구간 차선변경",
        description="테스트 위반 유형",
        law="도로교통법 제11조",
        fine_amount=30000,
    )
    db.add(vt)
    db.flush()

    # 4) 오늘 기준 위반 이벤트 2건
    now = datetime.now(timezone.utc)
    ve1 = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=vt.id,
        license_plate="12가3456",
        detected_at=now,
        status="PENDING",
        expiration_date=now.date() + timedelta(days=30),
    )
    ve2 = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=vt.id,
        license_plate="34나7890",
        detected_at=now,
        status="PENDING",
        expiration_date=now.date() + timedelta(days=30),
    )

    db.add_all([ve1, ve2])
    db.commit()

    return station, cctv, vt


# =====================================================
# 1. /api/v1/dashboard 캐시 미스 → DB 조회 + 캐시 저장
#    이후 캐시 히트 분기까지 한 번에 검증
# =====================================================

def test_get_dashboard_cache_miss_then_hit(
    db, client, monkeypatch, station_with_data
):
    station, cctv, vt = station_with_data

    # ---- (1) get_current_station 의존성 override ----
    def override_get_current_station():
        return CurrentStation(id=station.id, code=station.station_code)

    fastapi_app.dependency_overrides[get_current_station] = override_get_current_station

    # ---- (2) Redis 캐시 관련 함수들을 in-memory mock으로 교체 ----
    cache_store = {}
    hits = {"count": 0}
    misses = {"count": 0}

    def fake_get_cached_station_snapshot(station_id: int):
        return cache_store.get(station_id)

    def fake_cache_station_snapshot(station_id: int, data):
        cache_store[station_id] = data

    def fake_record_cache_hit():
        hits["count"] += 1

    def fake_record_cache_miss():
        misses["count"] += 1

    monkeypatch.setattr(
        dashboards_router, "get_cached_station_snapshot", fake_get_cached_station_snapshot
    )
    monkeypatch.setattr(
        dashboards_router, "cache_station_snapshot", fake_cache_station_snapshot
    )
    monkeypatch.setattr(
        dashboards_router, "record_cache_hit", fake_record_cache_hit
    )
    monkeypatch.setattr(
        dashboards_router, "record_cache_miss", fake_record_cache_miss
    )

    try:
        # ---------- 첫 번째 호출: 캐시 미스 → DB 조회 + 캐시 저장 ----------
        res1 = client.get("/api/v1/dashboard")
        assert res1.status_code == 200

        body1 = res1.json()
        assert body1["success"] is True
        data1 = body1["data"]

        # camelCase 필드들 확인
        # status
        status = data1["status"]
        assert status["todayTotal"] == 2
        assert len(status["todayByType"]) == 1
        assert status["todayByType"][0]["typeCode"] == vt.code
        assert status["todayByType"][0]["count"] == 2

        # cctvList
        cctvs = data1["cctvList"]
        assert len(cctvs) == 1
        c0 = cctvs[0]
        assert c0["id"] == cctv.id
        assert c0["total"] == 2
        assert len(c0["byType"]) == 1
        assert c0["byType"][0]["typeCode"] == vt.code
        assert c0["byType"][0]["count"] == 2

        # typeList
        types = data1["typeList"]
        assert len(types) == 1
        t0 = types[0]
        assert t0["code"] == vt.code
        assert t0["name"] == vt.violation_name
        assert t0["fineAmount"] == vt.fine_amount

        # 캐시에 저장되었는지 확인
        assert station.id in cache_store
        assert cache_store[station.id]["status"]["today_total"] == 2

        # 캐시 통계
        assert misses["count"] == 1
        assert hits["count"] == 0

        # ---------- 두 번째 호출: 캐시 히트 branch ----------
        res2 = client.get("/api/v1/dashboard")
        assert res2.status_code == 200
        body2 = res2.json()
        assert body2["success"] is True

        # 두 번째 호출에서는 hit 카운트 증가, miss는 그대로
        assert misses["count"] == 1
        assert hits["count"] == 1

    finally:
        # 다른 테스트에 영향 주지 않도록 의존성 override 제거
        fastapi_app.dependency_overrides.pop(get_current_station, None)


# =====================================================
# 2. /api/v1/dashboard 경찰서 없음 → 404 브랜치
# =====================================================

def test_get_dashboard_station_not_found(db, client, monkeypatch):
    """
    get_current_station은 유효한 station_id를 돌려주지만,
    DB에 해당 경찰서가 없을 때 404 + 커스텀 에러가 나는지 확인
    """

    # 의도적으로 DB에 PoliceStation을 하나도 안 넣음

    # 캐시는 항상 miss 나도록
    monkeypatch.setattr(
        dashboards_router, "get_cached_station_snapshot", lambda station_id: None
    )

    def override_get_current_station():
        return CurrentStation(id=9999, code="NOT-EXIST")

    fastapi_app.dependency_overrides[get_current_station] = override_get_current_station

    try:
        res = client.get("/api/v1/dashboard")
        assert res.status_code == 404

        body = res.json()
        # 전역 예외 핸들러가 BaseSchema로 감싼다고 가정
        assert body["success"] is False
        assert "error" in body
        assert body["error"]["message"] == "요청한 경찰서 코드 데이터를 찾을 수 없습니다."
    finally:
        fastapi_app.dependency_overrides.pop(get_current_station, None)
