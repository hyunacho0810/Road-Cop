# seed_dummy.py
# 사용법:
#   pip install "sqlalchemy>=2" psycopg2-binary
#   export POSTGRESQL_DATABASE_URL="postgresql+psycopg2://user:pass@host:5432/dbname"
#   python seed_dummy.py

from __future__ import annotations
from datetime import datetime, timedelta, date, timezone
from typing import Any, Dict
import os
import csv
import secrets
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import create_engine, MetaData, Table, select, insert, update, func, text, and_, literal_column
from sqlalchemy.dialects.postgresql import insert as pg_insert
from app.utils.auth_utils import create_cctv_token, generate_qr_token, hash_password

DATABASE_URL = os.getenv("POSTGRESQL_DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("환경변수 DATABASE_URL을 설정하세요.")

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
    conn.execute(text('TRUNCATE TABLE video_qr RESTART IDENTITY CASCADE;'))
    conn.execute(text('TRUNCATE TABLE notice RESTART IDENTITY CASCADE;'))
    conn.execute(text('TRUNCATE TABLE media_file RESTART IDENTITY CASCADE;'))
    conn.execute(text('TRUNCATE TABLE car_info RESTART IDENTITY CASCADE;'))
    conn.execute(text('TRUNCATE TABLE violation_type RESTART IDENTITY CASCADE;'))
    conn.execute(text('TRUNCATE TABLE violation_event RESTART IDENTITY CASCADE;'))
    conn.execute(text('TRUNCATE TABLE cctv RESTART IDENTITY CASCADE;'))
    # conn.execute(text('TRUNCATE TABLE police_station RESTART IDENTITY CASCADE;'))
    print("✅ 기존 데이터 삭제 완료!")

    now = datetime.now(timezone.utc)

    # -----------------------------
    # 1) police_station
    # -----------------------------
    gangnam_id = 0
    with open("cctv_mapping/police_station_with_code.csv", "r", encoding="utf-8") as police_raw:
        lines = csv.reader(police_raw)
        header = next(lines)
        for line in lines:
            station_name = line[0]
            station_address = line[2]
            code = line[5]
            ran = str(secrets.randbelow(99999))
            ran = "0" * (5 - len(ran)) + ran

            station_row = conn.execute(
                select(police_station.c.id).where(police_station.c.station_name == station_name).limit(1)
            ).first()

            if station_row is None:
                final_code = "RC-" + code + "-" + ran
                # 디버깅용 진주 경찰서 정보 출력
                if station_name == "서울 강남 경찰서":
                    print(f"서울 강남 경찰서 ID/PW: {final_code}")

                res = conn.execute(
                    insert(police_station).values(
                        station_code=final_code,
                        password=hash_password(final_code),
                        station_name=station_name,
                        allowed_ip_range="0.0.0.0/0",
                        address=station_address,
                        created_at=func.now(),
                        updated_at=func.now(),
                    ).returning(police_station.c.id)
                )
                station_id = res.scalar_one()
            else:
                station_id = station_row.id

            if station_name == "서울 강남 경찰서":
                gangnam_id = station_id

    # --------------------------------
    # 2) violation_type
    # --------------------------------
    vt_defs = [
        # ("NO_TURN_SIGNAL", "방향지시등 불이행", "방향지시등 없이 차선 변경(도로교통법)", 30000),
        ("SOLID_LINE_CHANGE", "실선구간 차선변경", "실선구간에서의 차선 변경", "도로교통법 제14조 제5항 및 동법 시행규칙 별표 6 - '진로변경 위반’", 30000),
        ("SIMULTANEOUS_LANE_CHANGE", "동시 차로변경", "여러 차량과 동시에 차로 변경", "도로교통법 제19조 제3항", 30000),
        ("LANE_CROSSING", "차선 물기", "차선을 걸치거나 물며 주행", "도로교통법 제14조(차로의 설치 등) 제2항의 차로 통행 준수 의무 위반", 30000),
        ("DOUBLE_LANE_CHANGE", "2개 차로 연속 변경", "두 개 차로를 연속으로 변경", "도로교통법 제19조(안전거리 확보 등)", 30000),
        ("CENTER_LINE", "중앙선 침범", "중앙선 침범", "도로교통법 제13조 제3항", 60000),
        ("STOP_LINE", "정지선 침범",  "정지선 침범", "도로교통법 제5조 제1항(신호 또는 지시에 따를 의무)", 60000),
        ("TAILGATING", "꼬리물기", "꼬리물기", "도로교통법 제25조 5항", 40000)
    ]

    # code가 유니크 제약은 없다고 주어졌으므로, 존재 확인 후 없으면 insert
    code_to_type_id: Dict[str, int] = {}
    for code, name, desc, law, fine in vt_defs:
        row = conn.execute(
            select(violation_type.c.id).where(violation_type.c.code == code).limit(1)
        ).first()
        if row is None:
            r = conn.execute(
                insert(violation_type).values(
                    code=code,
                    violation_name=name,
                    description=desc,
                    law=law,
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
    # 4) cctv
    # --------------------------------
    with open("cctv_mapping/final_mapping_cctv.csv", "r", encoding="utf-8") as cctv_raw:
        lines = csv.reader(cctv_raw)
        header = next(lines)
        for line in lines:
            cctv_name = line[1]
            x_coord = line[3]
            y_coord = line[4]
            department_station = line[7]
            url = line[9]

            row = conn.execute(
                select(cctv.c.id).where(cctv.c.cctv_name == cctv_name).limit(1)
            ).first()

            department_row = conn.execute(
                select(police_station.c.id).where(police_station.c.station_name == department_station).limit(1)
            ).first()

            if row is None:
                active = True
                if department_row.id == gangnam_id or department_row.id == 7:
                    if cctv_name[0] == "[":
                        active = False
                r = conn.execute(
                    insert(cctv).values(
                        station_fk=department_row.id,
                        cctv_name=cctv_name,
                        external_url=url,
                        x_coord=x_coord,
                        y_coord=y_coord,
                        is_active=active,
                    ).returning(cctv.c.id)
                )
                cid = r.scalar_one()
            else:
                cid = row.id

            # 토큰 생성
            token_data = create_cctv_token(cid, department_row.id)

            # 토큰 업데이트
            conn.execute(
                update(cctv).where(cctv.c.id == cid).values(
                    device_token=token_data["token"],
                    token_issued_at=token_data["issued_at"],
                    last_heartbeat=token_data["issued_at"]
                )
            )

    # AI CCTV 추가 (진주 경찰서)
    if gangnam_id == 0:
        gangnam_id = 7
    ai_cctv = conn.execute(
        insert(cctv).values(
            station_fk=gangnam_id,
            cctv_name="AI CCTV - 멀티캠퍼스",
            x_coord=127.039646,
            y_coord=37.501286,
            is_active=True,
        ).returning(cctv.c.id)
    )
    ai_id = ai_cctv.scalar_one()
    ai_token_data = create_cctv_token(ai_id, gangnam_id)
    conn.execute(
        update(cctv).where(cctv.c.id == ai_id).values(
            device_token=ai_token_data["token"],
            token_issued_at=ai_token_data["issued_at"],
            last_heartbeat=ai_token_data["issued_at"]
        )
    )

    # ----------------------------------------
    # 5) violation_event: 5건 (E1,E2,E4 → notice 대상 / E3,E5 → 미생성)
    # ----------------------------------------
    # 이벤트 메타(어떤 위반/어느 CCTV/어떤 차량/감지시각)
    detected_now = datetime.now(timezone.utc)
    ev_defs = [
        # tag,     code,  cctv_id, plate,   detected_at offset (days)
        ("E1", "SOLID_LINE_CHANGE", 11095, "12가3456", detected_now - timedelta(days=2)),
        ("E2", "LANE_CROSSING", 11095, "34나5678", detected_now - timedelta(days=1)),
        ("E3", "LANE_CROSSING", 11095, "56다7890", detected_now - timedelta(days=0)),
        ("E4", "DOUBLE_LANE_CHANGE", 11095, "78라1234", detected_now - timedelta(days=0)),
        ("E5", "STOP_LINE", 11095, "90마5678", detected_now - timedelta(days=0)),
    ]
    tag_to_event_id: Dict[str, int] = {}
    for tag, vt_code, cctv_id, plate, detected_at in ev_defs:
        type_id = code_to_type_id[vt_code]
        r = conn.execute(
            insert(violation_event).values(
                type_fk=type_id,
                cctv_fk=cctv_id,
                license_plate=plate,
                detected_at=detected_at,
                status="PENDING",  # default PENDING > notice 생성되면 SUCCEED로 업데이트
                expiration_date=(detected_now + timedelta(days=30)).date(),
                created_at=func.now(),
                updated_at=func.now(),
            ).returning(violation_event.c.id)
        )
        ev_id = r.scalar_one()
        tag_to_event_id[tag] = ev_id

    # ----------------------------------------
    # 6) media_file: 각 이벤트마다 video 1개 + image 1개
    # ----------------------------------------
    detected_today=detected_at.strftime("%Y/%m/%d")
    media_rows = []
    for tag, ev_id in tag_to_event_id.items():
        media_rows.append({
            "violation_fk": ev_id,
            "file_type": "VIDEO",
            "file_path_s3": f"{detected_today}/violation_{tag}_video.mp4",
            "file_size": 1_048_576,
            "created_at": func.now(),
        })
        media_rows.append({
            "violation_fk": ev_id,
            "file_type": "SCENE_IMG",
            "file_path_s3": f"{detected_today}/violation_{tag}_scene.jpg",
            "file_size": 102_400,
            "created_at": func.now(),
        })
        media_rows.append({
            "violation_fk": ev_id,
            "file_type": "PLATE_IMG",
            "file_path_s3": f"{detected_today}/violation_{tag}_plate.jpg",
            "file_size": 51_200,
            "created_at": func.now(),
        })
        media_rows.append({
            "violation_fk": ev_id,
            "file_type": "CAR_IMG",
            "file_path_s3": f"{detected_today}/violation_{tag}_car.jpg",
            "file_size": 3_600,
            "created_at": func.now(),
        })
    conn.execute(insert(media_file).values(media_rows))

    # ----------------------------------------
    # 7) notice 생성(E1,E2,E4) + VideoQR 생성
    # ----------------------------------------
    detected_date = detected_now.strftime('%Y%m%d')
    notice_plan = [
        ("E1", f"RN-{detected_date}-1-000001"),
        ("E2", f"RN-{detected_date}-3-000001"),
        ("E3", f"RN-{detected_date}-3-000002"),
        ("E4", f"RN-{detected_date}-4-000001"),
        # ("E5", f"RN-{detected_date}-5-000001"),
    ]

    succeed_event_ids = []
    notice_to_qr_data = {}  # Notice ID → QR 데이터LANE_CROSSING

    for tag, notice_no in notice_plan:
        ev_id = tag_to_event_id[tag]

        # 이미 같은 violation_fk로 notice가 있으면 스킵
        exists_notice = conn.execute(
            select(notice.c.id).where(notice.c.violation_fk == ev_id).limit(1)
        ).first()

        if exists_notice:
            succeed_event_ids.append(ev_id)
            continue

        # 차량 번호 조회
        row = conn.execute(
            select(violation_event.c.license_plate)
            .where(violation_event.c.id == ev_id)
            .limit(1)
        ).first()

        if not row:
            continue

        plate = row.license_plate
        station_fk = conn.execute(
            select(cctv.c.station_fk)
            .where(violation_event.c.id == ev_id)
            .join(cctv, violation_event.c.cctv_fk == cctv.c.id)
            .limit(1)
        ).scalar_one_or_none()
        # QR 토큰 생성
        qr_data = generate_qr_token(expires_days=30)

        # Notice 생성
        res = conn.execute(
            insert(notice).values(
                station_fk=station_fk,
                violation_fk=ev_id,
                car_fk=plate,
                notice_number=notice_no,
                due_date=datetime.now(timezone.utc) + timedelta(days=30),
                created_at=func.now(),
                expires_at=datetime.now(timezone.utc) + timedelta(days=30),
            ).returning(notice.c.id)
        )
        notice_id = res.scalar_one()

        # QR 데이터 저장
        notice_to_qr_data[notice_id] = qr_data

        succeed_event_ids.append(ev_id)

    # ----------------------------------------
    # 8) VideoQR 생성 (Notice FK 포함)
    # ----------------------------------------
    for notice_id, qr_data in notice_to_qr_data.items():
        conn.execute(
            insert(video_qr).values(
                qr_token=qr_data["qr_token"],
                notice_fk=notice_id,
                expires_at=qr_data["expires_at"],
                created_at=qr_data["created_at"],
            )
        )

    # ----------------------------------------
    # 9) ViolationEvent status 업데이트
    # ----------------------------------------
    if succeed_event_ids:
        conn.execute(
            update(violation_event)
            .where(violation_event.c.id.in_(succeed_event_ids))
            .values(status="SUCCEED", updated_at=func.now())
        )

print("✅ SQLAlchemy(Core)로 PostgreSQL 더미데이터 삽입 완료!")