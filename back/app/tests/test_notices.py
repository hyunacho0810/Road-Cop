from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from datetime import datetime, timedelta
import pytest

from app.main import app
from app.database import Base, get_db
from app.models import (
    Notice,
    VideoQR,
    ViolationEvent,
    CCTV,
    PoliceStation,
    CarInfo,
    ViolationType,
    MediaFile
)

# Create a test database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

client = TestClient(app)

@pytest.fixture(scope="function")
def test_db():
    # Create all tables
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    try:
        # Create test data
        # Create a police station
        station = PoliceStation(
            station_code="TEST-STATION-001",
            station_name="Test Police Station",
            password="test_password"
        )
        db.add(station)

        # Create a CCTV
        cctv = CCTV(
            station_fk=1,
            cctv_name="Test CCTV",
            external_url="Test",
            x_coord=127.0,
            y_coord=37.0
        )
        db.add(cctv)

        # Create a car info
        car_info = CarInfo(
            id="12감3456",
            name="Test Owner",
            address="Test Address",
            phone_number="010-1234-5678"
        )
        db.add(car_info)

        # Create a violation event
        violation_event = ViolationEvent(
            type_fk=1,
            cctv_fk=12890,
            license_plate="12감3456",
            detected_at=datetime.now(),
            status="PENDING",
            expiration_date=datetime.now().date() + timedelta(days=30),
        )
        db.add(violation_event)

        # Create a media file
        media_file = MediaFile(
            violation_fk=1,
            file_type="VIDEO",
            file_path_s3="s3://test-bucket/test-video.mp4",
            file_size=1024
        )
        db.add(media_file)

        # Create a notice first
        notice = Notice(
            violation_fk=1,
            station_fk=1,
            car_fk="34다7890",
            notice_number=f"RN-{datetime.now().strftime('%Y%m%d')}-1-999999",
            due_date=datetime.now() + timedelta(days=30),
            expires_at=datetime.now() + timedelta(days=60)
        )
        db.add(notice)
        db.flush()  # Ensure notice gets an ID before creating VideoQR

        # Create a video QR linked to the notice
        video_qr = VideoQR(
            qr_token="valid-test-token",
            notice_fk=notice.id,  # Link to the notice we just created
            expires_at=datetime.now() + timedelta(days=30)
        )
        db.add(video_qr)

        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_verify_qr_token_success(test_db):
    """
    Test successful QR token verification
    """
    response = client.get(
        "/api/v1/notices/1/qr",
        headers={"X-QR-Token": "valid-test-token"}
    )

    assert response.status_code == 200
    data = response.json()
    assert "success" in data and data["success"] is True
    assert "data" in data
    assert "video_url" in data["data"]
    assert data["data"]["video_url"].startswith("https://")  # Use the generated S3 presigned URL
    assert "due_date" in data["data"]

def test_verify_qr_token_invalid_notice(test_db):
    """
    Test QR token verification with non-existent notice
    """
    response = client.get(
        "/api/v1/notices/9999/qr",
        headers={"X-QR-Token": "valid-test-token"}
    )

    assert response.status_code == 404
    raise "해당하는 고지서가 없습니다." in response.json()["detail"]

def test_verify_qr_token_invalid_token(test_db):
    """
    Test QR token verification with invalid token
    """
    response = client.get(
        "/api/v1/notices/1/qr",
        headers={"X-QR-Token": "invalid-token"}
    )

    assert response.status_code == 401
    raise "유효하지 않은 인증 토큰입니다." in response.json()["detail"]

def test_verify_qr_token_expired(test_db):
    """
    Test QR token verification with expired token
    """
    # Modify the existing token to be expired
    db = TestingSessionLocal()
    video_qr = db.query(VideoQR).filter(VideoQR.qr_token == "valid-test-token").first()
    video_qr.expires_at = datetime.now() - timedelta(days=1)
    db.commit()
    db.close()

    response = client.get(
        "/api/v1/notices/1/qr",
        headers={"X-QR-Token": "valid-test-token"}
    )

    assert response.status_code == 418
    raise "인증 토큰이 만료됐습니다." in response.json()["detail"]