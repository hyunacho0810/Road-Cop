# app/tests/test_violations.py

from datetime import datetime, timedelta, timezone

import pytest

from app.main import fastapi_app
from app.models import (
    PoliceStation,
    CCTV,
    ViolationType,
    ViolationEvent,
    Notice,
    MediaFile,
    CarInfo,
)
from app.routers import violations as violations_router
from app.utils.violation_utils import verify_device_token
from app.utils.auth_utils import get_current_station, CurrentStation


# ============================================================
# 공통: get_current_station, 외부 의존성(mock)
# ============================================================

@pytest.fixture(autouse=True)
def override_current_station(db):
    """
    이 모듈(test_violations.py)의 모든 테스트에서
    get_current_station을 테스트용으로 오버라이드.

    - 실제 DB에서 가장 최근 PoliceStation 하나를 찾아서
      CurrentStation(id=station.id, code=station.station_code)를 리턴하게 만든다.
    - base_seed가 매 테스트마다 station을 심어주기 때문에
      호출 시점에는 항상 station이 존재하게 됨.
    """

    def _override():
        # 가장 최근(또는 첫 번째) 경찰서 하나 가져오기
        station = db.query(PoliceStation).order_by(PoliceStation.id.desc()).first()

        # 혹시라도 station이 없다면(이 모듈 안의 어떤 테스트가 base_seed를 안 쓴 경우)
        # 기본 테스트용 station을 하나 만들어준다.
        if not station:
            station = PoliceStation(
                station_code="TEST-STATION-OVERRIDE",
                station_name="Override Police Station",
                password="test_password",
            )
            db.add(station)
            db.commit()
            db.refresh(station)

        return CurrentStation(id=station.id, code=station.station_code)

    # 🔁 의존성 오버라이드 등록
    fastapi_app.dependency_overrides[get_current_station] = _override

    try:
        yield
    finally:
        # ✅ 테스트 끝나면 원상복구해서 다른 테스트 파일에 영향 안 주도록
        fastapi_app.dependency_overrides.pop(get_current_station, None)

@pytest.fixture(autouse=True)
def mock_external_dependencies(monkeypatch):
    """
    S3 presigned URL, WebSocket, Redis 캐시 무효화를 mock 처리.
    """
    # 1) 업로드 presigned URL
    def fake_generate_upload_url(object_key: str, expiration: int, content_type: str):
        return f"https://example.com/{object_key}"

    monkeypatch.setattr(
        violations_router.s3_service,
        "generate_upload_url",
        fake_generate_upload_url,
    )

    # 2) 상세조회용 presigned URL
    def fake_get_presigned_urls_for_violation(media_paths: dict):
        return {k: f"https://example.com/{v}" for k, v in media_paths.items()}

    monkeypatch.setattr(
        violations_router.s3_service,
        "get_presigned_urls_for_violation",
        fake_get_presigned_urls_for_violation,
    )

    # 3) WebSocket 브로드캐스트
    async def fake_broadcast_event(*args, **kwargs):
        return None

    monkeypatch.setattr(
        violations_router.ws_manager,
        "broadcast_event",
        fake_broadcast_event,
    )

    # 4) Redis 캐시 무효화
    def fake_invalidate_station_snapshot(station_id: int):
        return None

    monkeypatch.setattr(
        violations_router,
        "invalidate_station_snapshot",
        fake_invalidate_station_snapshot,
    )

    yield


# ============================================================
# 공통 seed: 기본 경찰서/위반유형/CCTV
# ============================================================

@pytest.fixture
def base_seed(db):
    """
    대부분 테스트가 공통으로 필요로 하는 기본 엔티티 세팅:
    - 경찰서 1개
    - CCTV 1개 (station_fk=1, is_active=True)
    - ViolationType 1개 (code='LC')
    """
    station = PoliceStation(
        station_code="TEST-STATION-001",
        station_name="Test Police Station",
        password="test_password",
    )
    db.add(station)
    db.flush()  # station.id 확보 (보통 1)

    cctv = CCTV(
        station_fk=station.id,
        cctv_name="Test CCTV",
        external_url="http://test-cctv",
        x_coord=127.0,
        y_coord=37.0,
        is_active=True,
    )
    db.add(cctv)
    db.flush()

    violation_type = ViolationType(
        code="LC",
        violation_name="실선구간 차선변경",
        description="테스트용 위반 유형",
        law="도로교통법 제11조",
        fine_amount=30000,
    )
    db.add(violation_type)
    db.flush()

    db.commit()

    return {
        "station": station,
        "cctv": cctv,
        "violation_type": violation_type,
    }


# ============================================================
# 1. create_violation_event
# ============================================================

@pytest.fixture
def device_token_ok():
    """
    verify_device_token 의존성을 override 해서 항상 cctv_id=1 반환.
    """
    fastapi_app.dependency_overrides[verify_device_token] = lambda: {"cctv_id": 1}
    yield
    # 필요하면 여기서 cleanup 가능 (지금은 생략)


def test_create_violation_success(db, client, base_seed, device_token_ok):
    """
    정상적인 이상 주행 이벤트 생성 + presigned URL 반환
    """
    cctv = base_seed["cctv"]
    vtype = base_seed["violation_type"]

    detected_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    # 요청 바디는 camelCase (BaseSchema alias 사용)
    payload = {
        "cctvId": cctv.id,
        "violationTypeCode": vtype.code,
        "licensePlate": "12가3456",
        "detectedAt": detected_at,
        "videoSize": 10 * 1024 * 1024,
        "sceneImageSize": 100 * 1024,
        "plateImageSize": 100 * 1024,
        "carImageSize": 100 * 1024,
    }

    res = client.post("/api/v1/violations", json=payload)
    assert res.status_code == 201

    body = res.json()
    assert body["success"] is True
    data = body["data"]

    assert "violationId" in data
    assert data["violationId"] > 0

    uploads = data["uploads"]
    # BaseSchema camelCase: video / sceneImage / plateImage / carImage
    assert "video" in uploads
    assert uploads["video"]["uploadUrl"].startswith("https://example.com/")


def test_create_violation_duplicate(db, client, base_seed, device_token_ok):
    """
    2분 이내 동일 차량/유형/CCTV로 이벤트가 존재하면 409
    """
    cctv = base_seed["cctv"]
    vtype = base_seed["violation_type"]

    now = datetime.now(timezone.utc)

    # 먼저 DB에 기존 위반 이벤트 하나 삽입 (2분 이내)
    dup_event = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=vtype.id,
        license_plate="12가3456",
        detected_at=now - timedelta(minutes=1),  # 2분 이내
        status="PENDING",
        expiration_date=(now + timedelta(days=30)).date(),
        created_at=now,
    )
    db.add(dup_event)
    db.commit()

    detected_at = now.isoformat().replace("+00:00", "Z")

    payload = {
        "cctvId": cctv.id,
        "violationTypeCode": vtype.code,
        "licensePlate": "12가3456",
        "detectedAt": detected_at,
        "videoSize": 10 * 1024 * 1024,
        "sceneImageSize": 100 * 1024,
        "plateImageSize": 100 * 1024,
        "carImageSize": 100 * 1024,
    }

    res = client.post("/api/v1/violations", json=payload)
    assert res.status_code == 409

    # BaseSchema 형식의 에러 응답이라면 이렇게도 체크 가능
    body = res.json()
    assert body["success"] is False
    assert body["error"]["message"] == "중복된 이벤트입니다."


# ============================================================
# 2. get_cctv_violations
# ============================================================

def test_get_cctv_violations_success(db, client, base_seed):
    """
    오늘 발생한 특정 CCTV의 위반 이벤트 목록 조회
    """
    station = base_seed["station"]
    cctv = base_seed["cctv"]
    vtype = base_seed["violation_type"]

    now = datetime.now(timezone.utc)

    # ViolationEvent + Notice 하나 삽입
    ve = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=vtype.id,
        license_plate="34다7890",
        detected_at=now,
        status="PENDING",
        expiration_date=(now + timedelta(days=30)).date(),
        created_at=now,
    )
    db.add(ve)
    db.flush()

    notice = Notice(
        violation_fk=ve.id,
        station_fk=station.id,
        car_fk="34다7890",
        notice_number="RN-20251117-1-000001",
        due_date=now + timedelta(days=30),
        expires_at=now + timedelta(days=60),
    )
    db.add(notice)
    db.commit()

    res = client.get(
        "/api/v1/violations",
        params={"cctvId": cctv.id, "page": 1, "size": 10},
    )
    assert res.status_code == 200

    body = res.json()
    data = body["data"]

    assert data["cctvName"] == "Test CCTV"
    assert data["total"] == 1
    assert len(data["items"]) == 1

    item = data["items"][0]
    assert item["violationId"] == ve.id
    assert item["noticeNumber"] == "RN-20251117-1-000001"
    assert item["carNumber"] == "34다7890"
    assert item["violationCode"] == "LC"


# ============================================================
# 3. search_violations
# ============================================================

def test_search_violations_success(db, client, base_seed):
    """
    고지서 번호로 위반 이벤트 검색
    """
    station = base_seed["station"]
    cctv = base_seed["cctv"]
    vtype = base_seed["violation_type"]
    now = datetime.now(timezone.utc)

    # 차량 정보
    car = CarInfo(
        id="12감3456",
        name="홍길동",
        address="서울시 어딘가",
        phone_number="010-1234-5678",
    )
    db.add(car)

    # 위반 이벤트
    ve = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=vtype.id,
        license_plate=car.id,
        detected_at=now,
        status="SUCCEED",
        expiration_date=(now + timedelta(days=30)).date(),
        created_at=now,
    )
    db.add(ve)
    db.flush()

    # 미디어 파일 하나 (SCENE_IMG)
    mf_scene = MediaFile(
        violation_fk=ve.id,
        file_type="SCENE_IMG",
        file_path_s3="2025/11/17/scene.jpg",
        file_size=1234,
        created_at=now,
    )
    db.add(mf_scene)

    # 고지서
    notice = Notice(
        violation_fk=ve.id,
        station_fk=station.id,
        car_fk=car.id,
        notice_number="RN-20251117-1-000002",
        due_date=now + timedelta(days=30),
        expires_at=now + timedelta(days=60),
    )
    db.add(notice)
    db.commit()

    res = client.get(
        "/api/v1/violations/search",
        params={"noticeNumber": notice.notice_number},
    )
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    data = body["data"]

    assert data["violationId"] == ve.id
    assert data["noticeId"] == notice.id
    assert data["noticeNumber"] == notice.notice_number
    assert data["licensePlate"] == "12감3456"
    assert data["violationType"] == "실선구간 차선변경"
    assert data["fineAmount"] == 30000

    # 추가 필드들
    assert data["name"] == "홍길동"
    assert data["address"] == "서울시 어딘가"
    assert data["phoneNumber"] == "010-1234-5678"
    assert data["law"] == "도로교통법 제11조"


# ============================================================
# 4. get_violation_details
# ============================================================

def test_get_violation_details_success(db, client, base_seed):
    """
    특정 위반 이벤트 상세 조회
    """
    station = base_seed["station"]
    cctv = base_seed["cctv"]
    vtype = base_seed["violation_type"]
    now = datetime.now(timezone.utc)

    ve = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=vtype.id,
        license_plate="99허9999",
        detected_at=now,
        status="SUCCEED",
        expiration_date=(now + timedelta(days=30)).date(),
        created_at=now,
    )
    db.add(ve)
    db.flush()

    # SCENE_IMG (응답에 포함)
    mf_scene = MediaFile(
        violation_fk=ve.id,
        file_type="SCENE_IMG",
        file_path_s3="2025/11/17/scene_detail.jpg",
        file_size=1234,
        created_at=now,
    )
    db.add(mf_scene)

    # VIDEO (응답에서는 제외됨)
    mf_video = MediaFile(
        violation_fk=ve.id,
        file_type="VIDEO",
        file_path_s3="2025/11/17/video_detail.mp4",
        file_size=9999,
        created_at=now,
    )
    db.add(mf_video)

    notice = Notice(
        violation_fk=ve.id,
        station_fk=station.id,
        car_fk="99허9999",
        notice_number="RN-20251117-1-000003",
        due_date=now + timedelta(days=30),
        expires_at=now + timedelta(days=60),
    )
    db.add(notice)
    db.commit()

    res = client.get(f"/api/v1/violations/{ve.id}")
    assert res.status_code == 200

    body = res.json()
    data = body["data"]

    assert data["carNumber"] == "99허9999"
    assert data["code"] == "LC"
    assert data["violationName"] == "실선구간 차선변경"
    assert data["law"] == "도로교통법 제11조"
    assert data["noticeNumber"] == "RN-20251117-1-000003"

    media = data["mediaFiles"]
    assert "SCENE_IMG" in media
    assert media["SCENE_IMG"].startswith("https://example.com/")
    assert "VIDEO" not in media
