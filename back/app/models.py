from sqlalchemy import Column, ForeignKey, Integer, String, Text, Numeric, JSON, TIMESTAMP, func, DATE, Boolean
from sqlalchemy.orm import relationship

# database 에서 생성한 Base 클래스 불러오기
from app.database import Base

# Base를 상속받아 SQLAlchemy models 생성
class PoliceStation(Base):
    # 해당 모델이 사용할 table 이름 설정
    __tablename__ = "police_station"
    __table_args__ = {"comment": "로그인에 사용하는 유저 정보입니다. 하나의 경찰서가 하나의 유저입니다."}

    # Model의 attribute(column) 생성 -> "="를 사용하여 속성을 정의
    id = Column(Integer, primary_key=True, autoincrement=True, comment="PK")
    # 로그인 ID로 사용할 경찰서 식별코드: RC-{행정기관코드}-{난수} 행정기관코드(https://www.code.go.kr/index.do)
    station_code = Column(String(255), unique=True, nullable=False, comment="로그인 ID로 사용할 경찰서 식별코드")
    password = Column(String(255), nullable=False, comment="비밀번호")
    station_name = Column(String(100), nullable=False, comment="경찰서 이름")
    allowed_ip_range = Column(String(100), comment="로그인 허용 IP 주소 범위. 아무것도 입력하지 않으면(NULL) 모든 IP 허용")
    address = Column(String(255), comment="경찰서 실제 주소")
    boundary_polygon = Column(JSON, comment="경찰서의 관할구역 경계")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP, nullable=False, onupdate=func.now(), server_default=func.now())


class CCTV(Base):
    __tablename__ = "cctv"
    __table_args__ = {"comment": "CCTV 정보"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="PK")
    station_fk = Column(Integer, ForeignKey("police_station.id"), comment="이 CCTV의 관할 경찰서 FK")
    cctv_name = Column(String(100), nullable=False, comment="CCTV 이름")
    external_kind = Column(String(20), nullable=False, comment="외부제공 기관")
    external_key = Column(String(20), nullable=False, comment="외부제공 CCTV ID")
    x_coord = Column(Numeric(12, 8), nullable=False, comment="X좌표")
    y_coord = Column(Numeric(12, 8), nullable=False, comment="Y좌표")
    address = Column(String(255), comment="CCTV 실제 주소")

    # 엣지 디바이스 통신 인증용
    device_token = Column(String(500), comment="현재 활성화된 JWT 토큰")
    token_issued_at = Column(TIMESTAMP, comment="토큰 발급 시각")
    last_heartbeat = Column(TIMESTAMP, comment="마지막 통신 시각")
    is_active = Column(Boolean, default=True, comment="디바이스 활성화 상태")

    # 다른 테이블과의 관계 생성
    police_station = relationship("PoliceStation", backref="cctv")

class ViolationType(Base):
    __tablename__ = "violation_type"
    __table_args__ = {"comment": "비정상주행의 타입 정보"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="PK")
    # 위반코드: [NO_TURN_SIGNAL, SOLID_LINE_CHANGE, SIMULTANEOUS_LANE_CHANGE, LANE_CROSSING, DOUBLE_LANE_CHANGE, CONGESTED_LANE_CHANGE, UNSAFE_DISTANCE_CHANGE]
    code = Column(String(50), nullable=False, comment="비정상주행 코드")
    # 위반명: [방향지시등 불이행, 실선구간 차선변경, 동시 차로변경, 차선 물기, 2개 차로 연속 변경, 정체구간 차선변경, 안전거리 미확보 차선변경]
    violation_name = Column(String(100), nullable=False, comment="비정상주행 이름")
    # 위반 설명: [방향지시등 없이 차선 변경(도로교통법), 실선구간에서의 차선 변경, 여러 차량과 동시에 차로 변경, 차선을 걸치거나 물며 주행, 두 개 차로를 연속으로 변경, 정체 중 차선 변경, 앞차와 거리 미확보 상태에서 차선 변경]
    description = Column(String(255), nullable=False, comment="비정상주행 설명")
    law = Column(Text, comment="비정상주행 관계 법령")
    fine_amount = Column(Integer, nullable=False, comment="위반 과태료 (단위: 원)")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

class ViolationEvent(Base):
    __tablename__ = "violation_event"
    __table_args__ = {"comment": "CCTV가 감지한 비정상주행 이벤트 목록"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="PK")
    type_fk = Column(Integer, ForeignKey("violation_type.id"), comment="비정상주행 타입 FK")
    cctv_fk = Column(Integer, ForeignKey("cctv.id"), comment="CCTV FK")
    license_plate = Column(String(20), nullable=False, comment="차량번호")
    detected_at = Column(TIMESTAMP, nullable=False, comment="비정상주행 이벤트 발생 시각")
    status = Column(String(20), nullable=False, default="PENDING", comment="비정상주행 이벤트 처리 상태")
    expiration_date = Column(DATE, nullable=False, comment="파일 만료일시")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP, nullable=False, onupdate=func.now(), server_default=func.now())

    violation_type = relationship("ViolationType", backref="violation_event")
    cctv = relationship("CCTV", backref="violation_event")


class MediaFile(Base):
    __tablename__ = "media_file"
    __table_args__ = {"comment": "비정상주행 관련 영상/이미지 파일 정보"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="PK")
    violation_fk = Column(Integer, ForeignKey("violation_event.id"), comment="비정상주행 이벤트 FK")
    # 파일 타입 종류: [VIDEO / PLATE_IMG / CAR_IMG / SCENE_IMG]
    file_type = Column(String(20), nullable=False, comment="파일 타입")
    file_path_s3 = Column(String(500), nullable=False, comment="S3에 저장된 파일 경로")
    file_name = Column(String(255), nullable=False, comment="S3에 저장된 파일 이름")
    file_size = Column(Integer, nullable=False, comment="파일 크기")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

    violation_event = relationship("ViolationEvent", backref="media_file")


class CarInfo(Base):
    __tablename__ = "car_info"
    __table_args__ = {"comment": "TCS 경찰교통전산을 가정한 차량 정보 더미데이터"}

    id = Column(String(20), primary_key=True, comment="PK, 차량 번호")
    car_type = Column(String(255), nullable=False, comment="차량 종류", default="승용차")
    name = Column(String(20), nullable=False, comment="소유자 이름")
    address = Column(String(255), nullable=False, comment="소유자 주소")
    phone_number = Column(String(20), nullable=False, comment="소유자 전화번호")


class VideoQR(Base):
    __tablename__ = "video_qr"
    __table_args__ = {"comment": "S3에 저장된 비정상주행 이벤트 영상 조회를 위한 QR코드 정보"}

    qr_token = Column(String(100), primary_key=True, comment="PK, QR코드 접근 권한 확인용 고유 토큰")
    qr_url = Column(String(255), nullable=False, comment="QR코드를 생성하기 위한 URL")
    expires_at = Column(TIMESTAMP, nullable=False, comment="영상 저장기한 만료일시")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())


class Notice(Base):
    __tablename__ = "notice"
    __table_args__ = {"comment": "비정상주행 이벤트를 기반으로 발급되는 고지서 정보"}

    id = Column(Integer, primary_key=True, autoincrement=True, comment="PK")
    violation_fk = Column(Integer, ForeignKey("violation_event.id"), comment="비정상주행 이벤트 FK")
    station_fk = Column(Integer, ForeignKey("police_station.id"), comment="경찰서 FK")
    car_fk = Column(String(20), ForeignKey("car_info.id"), comment="차량번호 FK")
    qr_fk = Column(String(20), ForeignKey("video_qr.qr_token"), comment="QR코드 고유 토큰 FK")
    notice_number = Column(String(50), nullable=False, comment="고지서 번호")
    due_date = Column(TIMESTAMP, nullable=False, comment="과태료 납부 기한")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    expires_at = Column(TIMESTAMP, nullable=False, comment="이의제기 기한")

    violation_event = relationship("ViolationEvent", backref="notice")
    police_station = relationship("PoliceStation", backref="notice")
    car_info = relationship("CarInfo", backref="notice")
    video_qr = relationship("VideoQR", backref="video_qr", uselist=False)
