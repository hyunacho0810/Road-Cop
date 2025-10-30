from __future__ import annotations
from typing import List, Tuple, Dict, Any
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import CCTV, ViolationEvent, ViolationType, PoliceStation
from app.utils.timebox import today_range_kst_to_utc

def _decimal_to_float(v):
    return float(v) if isinstance(v, Decimal) else v

def station_meta_and_cctvs(db: Session, station_id: int) -> tuple[PoliceStation, list[dict]]:
    st = db.get(PoliceStation, station_id)
    if not st:
        return None, []
    rows = (
        db.query(CCTV.id, CCTV.cctv_name, CCTV.x_coord, CCTV.y_coord, CCTV.address)
        .filter(CCTV.station_fk == station_id)
        .all()
    )
    cctvs = [
        {
            "id": r[0],
            "name": r[1],
            "x": _decimal_to_float(r[2]),
            "y": _decimal_to_float(r[3]),
            "address": r[4],
        } for r in rows
    ]
    return st, cctvs

def station_today(db: Session, station_id: int) -> Tuple[int, List[Dict[str, Any]]]:
    start_utc, end_utc = today_range_kst_to_utc()
    rows = (
        db.query(ViolationType.code, ViolationType.violation_name, func.count())
        .join(ViolationEvent, ViolationEvent.type_fk == ViolationType.id)
        .join(CCTV, CCTV.id == ViolationEvent.cctv_fk)
        .filter(
            CCTV.station_fk == station_id,
            ViolationEvent.detected_at >= start_utc,
            ViolationEvent.detected_at < end_utc,
        )
        .group_by(ViolationType.code, ViolationType.violation_name)
        .all()
    )
    by_type = [{"typeCode": code, "typeName": name, "count": cnt} for code, name, cnt in rows]
    total = sum(x["count"] for x in by_type)
    return total, by_type

def cctv_today(db: Session, cctv_id: int) -> Tuple[int, List[Dict[str, Any]]]:
    start_utc, end_utc = today_range_kst_to_utc()
    rows = (
        db.query(ViolationType.code, ViolationType.violation_name, func.count())
        .join(ViolationEvent, ViolationEvent.type_fk == ViolationType.id)
        .filter(
            ViolationEvent.cctv_fk == cctv_id,
            ViolationEvent.detected_at >= start_utc,
            ViolationEvent.detected_at < end_utc,
        )
        .group_by(ViolationType.code, ViolationType.violation_name)
        .all()
    )
    by_type = [{"typeCode": code, "typeName": name, "count": cnt} for code, name, cnt in rows]
    total = sum(x["count"] for x in by_type)
    return total, by_type
