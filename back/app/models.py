from sqlalchemy import Column, ForeignKey, Integer, String, Text, Numeric, JSON, TIMESTAMP, func
from sqlalchemy.orm import relationship

# database 에서 생성한 Base 클래스 불러오기
from app.database import Base

# Base를 상속받아 SQLAlchemy models 생성
class PoliceStation(Base):
    # 해당 모델이 사용할 table 이름 설정
    __tablename__ = "police_station"

    # Model의 attribute(column) 생성 -> "="를 사용하여 속성을 정의
    id = Column(Integer, primary_key=True, autoincrement=True)
    # 로그인 ID로 사용할 경찰서 식별코드: RC-{행정기관코드}-{난수} 행정기관코드(https://www.code.go.kr/index.do)
    station_code = Column(String(255), unique=True)
    password = Column(String(255), nullable=False)
    station_name = Column(String(100), nullable=False)
    allowed_ip_range = Column(String(100))
    address = Column(String(255), nullable=False)
    boundary_polygon = Column(JSON, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP, nullable=False, onupdate=func.now(), server_default=func.now())


class CCTV(Base):
    __tablename__ = "cctv"

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_fk = Column(Integer, ForeignKey("police_station.id"))
    cctv_name = Column(String(100), nullable=False)
    external_kind = Column(String(20), nullable=False)
    external_key = Column(String(20), nullable=False)
    x_coord = Column(Numeric(12, 8), nullable=False)
    y_coord = Column(Numeric(12, 8), nullable=False)
    address = Column(String(255), nullable=False)

    # 다른 테이블과의 관계 생성
    police_station = relationship("PoliceStation", backref="cctv")

class ViolationType(Base):
    __tablename__ = "violation_type"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 위반코드: [NO_TURN_SIGNAL, SOLID_LINE_CHANGE, SIMULTANEOUS_LANE_CHANGE, LANE_CROSSING, DOUBLE_LANE_CHANGE, CONGESTED_LANE_CHANGE, UNSAFE_DISTANCE_CHANGE]
    code = Column(String(50), nullable=False)
    # 위반명: [방향지시등 불이행, 실선구간 차선변경, 동시 차로변경, 차선 물기, 2개 차로 연속 변경, 정체구간 차선변경, 안전거리 미확보 차선변경]
    violation_name = Column(String(100), nullable=False)
    # 위반 설명: [방향지시등 없이 차선 변경(도로교통법), 실선구간에서의 차선 변경, 여러 차량과 동시에 차로 변경, 차선을 걸치거나 물며 주행, 두 개 차로를 연속으로 변경, 정체 중 차선 변경, 앞차와 거리 미확보 상태에서 차선 변경]
    description = Column(String(255), nullable=False)
    law = Column(Text)
    fine_amount = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

class ViolationEvent(Base):
    __tablename__ = "violation_event"
    id = Column(Integer, primary_key=True, autoincrement=True)
    type_fk = Column(Integer, ForeignKey("violation_type.id"))
    cctv_fk = Column(Integer, ForeignKey("cctv.id"))
    license_plate = Column(String(20), nullable=False)
    detected_at = Column(TIMESTAMP, nullable=False)
    status = Column(String(20), nullable=False, default="PENDING")
    expiration_date = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP, nullable=False, onupdate=func.now(), server_default=func.now())

    violation_type = relationship("ViolationType", backref="violation_event")
    cctv = relationship("CCTV", backref="violation_event")


class MediaFile(Base):
    __tablename__ = "media_file"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_fk = Column(Integer, ForeignKey("violation_event.id"))
    file_type = Column(String(20), nullable=False)
    file_path_s3 = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

    violation_event = relationship("ViolationEvent", backref="media_file")


class CarInfo(Base):
    __tablename__ = "car_info"

    id = Column(String(20), primary_key=True)
    car_type = Column(String(255), nullable=False)
    name = Column(String(20), nullable=False)
    address = Column(String(255), nullable=False)
    phone_number = Column(Integer, nullable=False)


class Notice(Base):
    __tablename__ = "notice"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_fk = Column(Integer, ForeignKey("violation_event.id"))
    station_fk = Column(Integer, ForeignKey("police_station.id"))
    car_fk = Column(String(20), ForeignKey("car_info.id"))
    notice_number = Column(String(50), nullable=False)
    video_access_token = Column(String(20), nullable=False)
    due_date = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    expires_at = Column(TIMESTAMP, nullable=False)

    violation_event = relationship("ViolationEvent", backref="notice")
    police_station = relationship("PoliceStation", backref="notice")
    car_info = relationship("CarInfo", backref="notice")
