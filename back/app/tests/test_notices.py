# app/tests/test_notices.py

from datetime import datetime, timedelta
import pytest

from app.models import (
    Notice,
    VideoQR,
    ViolationEvent,
    CCTV,
    PoliceStation,
    CarInfo,
    ViolationType,
    MediaFile,
)


# 🔹 공통 seed fixture: Notice + VideoQR + 관련 엔티티 생성
@pytest.fixture
def notice_seed(db):
    """
    /api/v1/notices/1/qr 호출 시 참조할 더미 데이터 세팅
    """
    now = datetime.now()

    # 1) 경찰서
    station = PoliceStation(
        station_code="TEST-STATION-001",
        station_name="Test Police Station",
        password="test_password",
    )
    db.add(station)
    db.flush()  # station.id 확보

    # 2) CCTV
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

    # 3) 차량 정보
    car_info = CarInfo(
        id="12감3456",
        name="Test Owner",
        address="Test Address",
        phone_number="010-1234-5678",
    )
    db.add(car_info)

    # 4) 위반 유형
    violation_type = ViolationType(
        code="LC",
        violation_name="실선구간 차선변경",
        description="테스트용 위반 유형",
        law="도로교통법 제11조",
        fine_amount=30000,
    )
    db.add(violation_type)
    db.flush()

    # 5) 위반 이벤트
    violation_event = ViolationEvent(
        cctv_fk=cctv.id,
        type_fk=violation_type.id,
        license_plate=car_info.id,
        detected_at=now,
        status="PENDING",
        expiration_date=(now + timedelta(days=30)).date(),
        created_at=now,
    )
    db.add(violation_event)
    db.flush()  # violation_event.id 확보

    # 6) 미디어 파일 (VIDEO)
    media_file = MediaFile(
        violation_fk=violation_event.id,
        file_type="VIDEO",
        file_path_s3="2025/11/17/violation_video.mp4",
        file_size=1024,
        created_at=now,
    )
    db.add(media_file)

    # 7) 고지서 (id = 1이 될 것)
    notice = Notice(
        violation_fk=violation_event.id,
        station_fk=station.id,
        car_fk=car_info.id,
        notice_number=f"RN-{now.strftime('%Y%m%d')}-1-999999",
        due_date=now + timedelta(days=30),
        expires_at=now + timedelta(days=60),
    )
    db.add(notice)
    db.flush()  # notice.id 확보

    # 8) QR 토큰
    video_qr = VideoQR(
        qr_token="valid-test-token",
        notice_fk=notice.id,
        expires_at=now + timedelta(days=30),
    )
    db.add(video_qr)

    db.commit()

    # 다른 테스트에서 쓸 수 있게 반환
    return {
        "station": station,
        "cctv": cctv,
        "car_info": car_info,
        "violation_type": violation_type,
        "violation_event": violation_event,
        "media_file": media_file,
        "notice": notice,
        "video_qr": video_qr,
    }


def test_verify_qr_token_success(db, client, notice_seed):
    """
    Test successful QR token verification
    """
    response = client.get(
        "/api/v1/notices/1/qr",
        headers={"X-QR-Token": "valid-test-token"},
    )

    assert response.status_code == 200
    body = response.json()
    assert "success" in body and body["success"] is True
    assert "data" in body

    data = body["data"]
    assert "videoUrl" in data
    assert data["videoUrl"].startswith("https://")  # presigned URL
    assert "dueDate" in data
    assert "noticeNumber" in data


def test_verify_qr_token_invalid_notice(db, client, notice_seed):
    """
    Test QR token verification with non-existent notice
    """
    response = client.get(
        "/api/v1/notices/9999/qr",
        headers={"X-QR-Token": "valid-test-token"},
    )

    assert response.status_code == 404
    body = response.json()
    assert body["success"] is False
    assert "error" in body
    assert "message" in body["error"]
    assert body["error"]["message"] == "해당하는 고지서가 없습니다."


def test_verify_qr_token_invalid_token(db, client, notice_seed):
    """
    Test QR token verification with invalid token
    """
    response = client.get(
        "/api/v1/notices/1/qr",
        headers={"X-QR-Token": "invalid-token"},
    )

    assert response.status_code == 401
    body = response.json()
    assert body["success"] is False
    assert "error" in body
    assert "message" in body["error"]
    assert body["error"]["message"] == "유효하지 않은 인증 토큰입니다."


def test_verify_qr_token_expired(db, client, notice_seed):
    """
    Test QR token verification with expired token
    """
    # seed된 valid-test-token을 만료 상태로 변경
    video_qr = db.query(VideoQR).filter(
        VideoQR.qr_token == "valid-test-token"
    ).first()
    assert video_qr is not None  # 방어 코드
    video_qr.expires_at = datetime.now() - timedelta(days=1)
    db.commit()  # ✅ commit만 하고 db.close()는 하지 않기 (fixture가 관리)

    response = client.get(
        "/api/v1/notices/1/qr",
        headers={"X-QR-Token": "valid-test-token"},
    )

    assert response.status_code == 403
    body = response.json()
    assert body["success"] is False
    assert "error" in body
    assert "message" in body["error"]
    assert body["error"]["message"] == "인증 토큰이 만료됐습니다."
