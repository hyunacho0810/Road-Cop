# seed_dummy.py
# 사용법:
#   pip install "sqlalchemy>=2" psycopg2-binary
#   export POSTGRESQL_DATABASE_URL="postgresql+psycopg2://user:pass@host:5432/dbname"
#   python seed_dummy_postgres.py

from __future__ import annotations
from datetime import datetime, timedelta, date, timezone
from typing import Any, Dict
import os
from dotenv import load_dotenv
# Docker 환경에서는 환경변수가 이미 전달되므로 load_dotenv() 불필요
# 로컬 실행 시에만 필요한 경우 주석 해제
# load_dotenv()

from sqlalchemy import (
    create_engine, MetaData, Table, select, insert, update, func, and_, literal_column
)
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.utils.auth_utils import create_cctv_token

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("환경변수 DATABASE_URL(postgresql+psycopg2://...)을 설정하세요.")

engine = create_engine(DATABASE_URL, future=True)
md = MetaData()

with engine.begin() as conn:
    # --- 스키마 반영(테이블 이미 존재한다고 가정) ---
    md.reflect(conn)

    police_station: Table = md.tables["police_station"]
    violation_type: Table = md.tables["violation_type"]
    car_info: Table = md.tables["car_info"]
    cctv: Table = md.tables["cctv"]
    violation_event: Table = md.tables["violation_event"]
    media_file: Table = md.tables["media_file"]
    notice: Table = md.tables["notice"]
    video_qr: Table = md.tables["video_qr"]

    # --- 기존 데이터 삭제 (순서 중요: 외래 키 제약조건 고려) ---
    print("🗑️ 기존 데이터 삭제 중...")

    # 삭제 순서: 외래 키 제약조건을 고려하여 자식 테이블부터 삭제
    conn.execute(notice.delete())
    conn.execute(media_file.delete())
    conn.execute(violation_event.delete())
    conn.execute(video_qr.delete())
    conn.execute(cctv.delete())
    conn.execute(car_info.delete())
    conn.execute(violation_type.delete())
    conn.execute(police_station.delete())

    print("✅ 기존 데이터 삭제 완료!")

    now = datetime.now(timezone.utc)

    # -----------------------------
    # 1) police_station: 강남경찰서 1건 확보
    # -----------------------------
    station_name = "강남경찰서"
    station_row = conn.execute(
        select(police_station.c.id).where(police_station.c.station_name == station_name).limit(1)
    ).first()

    if station_row is None:
        res = conn.execute(
            insert(police_station).values(
                station_code="RC-1810357-12345",
                password="$2b$12$i2JRB9MD9G4Vpu4wfIEeqOMvAx1JesYGQzn.BCjHuUFWUYWCH/w/e",
                station_name=station_name,
                allowed_ip_range="0.0.0.0/0",
                address="서울특별시 강남구 테헤란로 114",
                boundary_polygon={
                    "type": "Polygon",
                    "coordinates": [[[127.0276, 37.4979], [127.0286, 37.4979],
                                     [127.0286, 37.4989], [127.0276, 37.4989],
                                     [127.0276, 37.4979]]]
                },
                created_at=func.now(),
                updated_at=func.now(),
            ).returning(police_station.c.id)
        )
        station_id = res.scalar_one()
    else:
        station_id = station_row.id

    # --------------------------------
    # 2) violation_type: 7건 보장(코드 기준)
    # --------------------------------
    vt_defs = [
        ("NO_TURN_SIGNAL",         "방향지시등 불이행",         "방향지시등 없이 차선 변경(도로교통법)",           30000),
        ("SOLID_LINE_CHANGE",      "실선구간 차선변경",         "실선구간에서의 차선 변경",                       30000),
        ("SIMULTANEOUS_LANE_CHANGE","동시 차로변경",           "여러 차량과 동시에 차로 변경",                   30000),
        ("LANE_CROSSING",          "차선 물기",                 "차선을 걸치거나 물며 주행",                       30000),
        ("DOUBLE_LANE_CHANGE",     "2개 차로 연속 변경",        "두 개 차로를 연속으로 변경",                     30000),
        ("CONGESTED_LANE_CHANGE",  "정체구간 차선변경",         "정체 중 차선 변경",                              30000),
        ("UNSAFE_DISTANCE_CHANGE", "안전거리 미확보 차선변경",  "앞차와 거리 미확보 상태에서 차선 변경",           20000),
    ]

    # code가 유니크 제약은 없다고 주어졌으므로, 존재 확인 후 없으면 insert
    code_to_type_id: Dict[str, int] = {}
    for code, name, desc, fine in vt_defs:
        row = conn.execute(
            select(violation_type.c.id).where(violation_type.c.code == code).limit(1)
        ).first()
        if row is None:
            r = conn.execute(
                insert(violation_type).values(
                    code=code,
                    violation_name=name,
                    description=desc,
                    law=None,
                    fine_amount=fine,
                    created_at=func.now(),
                ).returning(violation_type.c.id)
            )
            type_id = r.scalar_one()
        else:
            type_id = row.id
        code_to_type_id[code] = type_id

    # ------------------------------
    # 3) car_info: 5건 upsert (PK=id)
    # ------------------------------
    cars = [
        {"id": "12가3456", "car_type": "승용차", "name": "강수민", "address": "서울특별시 강남구 역삼동 123-45", "phone_number": "01012345678"},
        {"id": "34나5678", "car_type": "승용차", "name": "구하린", "address": "서울특별시 강남구 역삼동 678-90", "phone_number": "01023456789"},
        {"id": "56다7890", "car_type": "승용차", "name": "김진효", "address": "서울특별시 강남구 역삼동 987-65", "phone_number": "01034567890"},
        {"id": "78라1234", "car_type": "승용차", "name": "이상민", "address": "서울특별시 강남구 역삼동 432-10", "phone_number": "01045678901"},
        {"id": "90마5678", "car_type": "승용차", "name": "이상용", "address": "서울특별시 강남구 역삼동 192-83", "phone_number": "01056789012"},
        {"id": "01바9101", "car_type": "승용차", "name": "조현아", "address": "서울특별시 강남구 역삼동 746-50", "phone_number": "01056789012"},
    ]
    conn.execute(
        pg_insert(car_info).values(cars).on_conflict_do_nothing(index_elements=[car_info.c.id])
    )

    # --------------------------------
    # 4) cctv: 3대
    # --------------------------------
    cctv_defs = [
        ("CCTV-GL-001", "강남대로 CCTV 1", 127.02760000, 37.49790000, "서울 강남구 강남대로 1"),
        ("CCTV-GL-002", "강남대로 CCTV 2", 127.02860000, 37.49840000, "서울 강남구 강남대로 2"),
        ("CCTV-GL-003", "강남대로 CCTV 3", 127.02690000, 37.49890000, "서울 강남구 강남대로 3"),
    ]
    external_to_cctv_id: Dict[str, int] = {}
    for ek, name, x, y, addr in cctv_defs:
        row = conn.execute(
            select(cctv.c.id).where(cctv.c.external_key == ek).limit(1)
        ).first()
        if row is None:
            r = conn.execute(
                insert(cctv).values(
                    station_fk=station_id,
                    cctv_name=name,
                    external_kind="GN",
                    external_key=ek,
                    x_coord=x,
                    y_coord=y,
                    address=addr,
                    is_active=True,
                ).returning(cctv.c.id)
            )
            cid = r.scalar_one()
        else:
            cid = row.id
        external_to_cctv_id[ek] = cid

        # 토큰 생성
        token_data = create_cctv_token(cid, station_id)

        # 토큰 업데이트
        conn.execute(
            update(cctv).where(cctv.c.id == cid).values(
                device_token=token_data["token"],
                token_issued_at=token_data["issued_at"],
                last_heartbeat=token_data["issued_at"]
            )
        )
    # ----------------------------------------
    # 5) violation_event: 5건 (E1,E2,E4 → notice 대상 / E3,E5 → 미생성)
    # ----------------------------------------
    # 이벤트 메타(어떤 위반/어느 CCTV/어떤 차량/감지시각)
    detected_now = datetime.now(timezone.utc)
    ev_defs = [
        # tag,          code,                    cctv_external, plate,   detected_at offset (days)
        ("E1", "NO_TURN_SIGNAL",          "CCTV-GL-001", "12가3456", detected_now - timedelta(days=2)),
        ("E2", "SOLID_LINE_CHANGE",       "CCTV-GL-002", "34나5678", detected_now - timedelta(days=1)),
        ("E3", "LANE_CROSSING",           "CCTV-GL-002", "56다7890", detected_now - timedelta(days=0)),
        ("E4", "DOUBLE_LANE_CHANGE",      "CCTV-GL-003", "78라1234", detected_now - timedelta(days=0)),
        ("E5", "CONGESTED_LANE_CHANGE",   "CCTV-GL-001", "90마5678", detected_now - timedelta(days=0)),
    ]
    tag_to_event_id: Dict[str, int] = {}
    for tag, vt_code, cctv_key, plate, detected_at in ev_defs:
        type_id = code_to_type_id[vt_code]
        cctv_id = external_to_cctv_id[cctv_key]
        r = conn.execute(
            insert(violation_event).values(
                type_fk=type_id,
                cctv_fk=cctv_id,
                license_plate=plate,
                detected_at=detected_at,
                status="pending",  # notice 생성되면 succeed로 업데이트
                expiration_date=(detected_now + timedelta(days=60)).date(),
                created_at=func.now(),
                updated_at=func.now(),
            ).returning(violation_event.c.id)
        )
        ev_id = r.scalar_one()
        tag_to_event_id[tag] = ev_id

    # ----------------------------------------
    # 6) media_file: 각 이벤트마다 video 1개 + image 1개
    # ----------------------------------------
    media_rows = []
    for tag, ev_id in tag_to_event_id.items():
        media_rows.append({
            "violation_fk": ev_id,
            "file_type": "VIDEO",
            "file_path_s3": f"s3://demo-bucket/events/{tag}/video.mp4",
            "file_name": f"{tag}_video.mp4",
            "file_size": 25_000_000,
            "created_at": func.now(),
        })
        media_rows.append({
            "violation_fk": ev_id,
            "file_type": "IMAGE",
            "file_path_s3": f"s3://demo-bucket/events/{tag}/image.jpg",
            "file_name": f"{tag}_image.jpg",
            "file_size": 2_000_000,
            "created_at": func.now(),
        })
    conn.execute(insert(media_file).values(media_rows))

    # ----------------------------------------
    # 7) video_qr: notice 만들 이벤트(E1,E2,E4)용 QR (PK 충돌시 무시)
    # ----------------------------------------
    qr_defs = [
        # TODO token 랜덤화 필요
        {"qr_token": "QR-VID-001", "qr_url": "https://example.com/qr/QR-VID-001"},
        {"qr_token": "QR-VID-002", "qr_url": "https://example.com/qr/QR-VID-002"},
        {"qr_token": "QR-VID-004", "qr_url": "https://example.com/qr/QR-VID-004"},
    ]
    for qr in qr_defs:
        conn.execute(
            pg_insert(video_qr)
            .values(
                qr_token=qr["qr_token"],
                qr_url=qr["qr_url"],
                expires_at=datetime.now(timezone.utc) + timedelta(days=30),
                created_at=func.now(),
            )
            .on_conflict_do_nothing(index_elements=[video_qr.c.qr_token])
        )

    # ----------------------------------------
    # 8) notice 생성(E1,E2,E4) 및 해당 이벤트 status='succeed'
    # ----------------------------------------
    notice_plan = [
        ("E1", "QR-VID-001", "NT-2025-0001"),
        ("E2", "QR-VID-002", "NT-2025-0002"),
        ("E4", "QR-VID-004", "NT-2025-0003"),
    ]

    succeed_event_ids = []
    for tag, qr_token, notice_no in notice_plan:
        ev_id = tag_to_event_id[tag]
        # 이미 같은 violation_fk로 notice가 있으면 스킵
        exists_notice = conn.execute(
            select(notice.c.id).where(and_(notice.c.violation_fk == ev_id))
        ).first()
        if exists_notice:
            succeed_event_ids.append(ev_id)
            continue

        plate = None
        row = conn.execute(
            select(violation_event.c.license_plate)
            .where(violation_event.c.id == ev_id)
            .limit(1)
        ).first()
        if row:
            plate = row.license_plate

        # QR 존재 체크
        qr_exists = conn.execute(
            select(video_qr.c.qr_token).where(video_qr.c.qr_token == qr_token).limit(1)
        ).first()
        if not qr_exists:
            # 방어적으로 생성 (이미 위에서 만들었지만 혹시 모를 경우)
            conn.execute(
                pg_insert(video_qr)
                .values(
                    qr_token=qr_token,
                    qr_url=f"https://example.com/qr/{qr_token}",
                    expires_at=datetime.now(timezone.utc) + timedelta(days=30),
                    created_at=func.now(),
                )
                .on_conflict_do_nothing(index_elements=[video_qr.c.qr_token])
            )

        conn.execute(
            insert(notice).values(
                station_fk=station_id,
                violation_fk=ev_id,
                car_fk=plate,              # car_info.id(=번호판)
                qr_fk=qr_token,
                notice_number=notice_no,
                due_date=datetime.now(timezone.utc) + timedelta(days=30),
                created_at=func.now(),
                expires_at=datetime.now(timezone.utc) + timedelta(days=90),
            )
        )
        succeed_event_ids.append(ev_id)

    if succeed_event_ids:
        conn.execute(
            update(violation_event)
            .where(violation_event.c.id.in_(succeed_event_ids))
            .values(status="succeed", updated_at=func.now())
        )

print("✅ SQLAlchemy(Core)로 PostgreSQL 더미데이터 삽입 완료!")