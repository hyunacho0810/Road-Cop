# app/routers/dashboards.py

from __future__ import annotations

from typing import List, Dict, Any
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.database import get_db
from app.utils.auth_utils import get_current_station, CurrentStation
from app.utils.timebox import today_range
from app.schemas.base_schema import ErrorResponse
from app.schemas.dashboard import (
    DashboardResponse,
    DashboardData,
    CctvItem,
    TypeItem,
    ViolationStatus,
    ViolationSummary,
)
from app.models import CCTV, PoliceStation, ViolationEvent, ViolationType
from app.utils.redis_utils import cache_station_snapshot, get_cached_station_snapshot, invalidate_station_snapshot, record_cache_hit, record_cache_miss


router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


def _decimal_to_float(v):
    if isinstance(v, Decimal):
        return float(v)
    return v


def station_snapshot(
    db: Session,
    cctv_ids: List[int],
) -> Dict[str, Any]:
    """
    - DB 쿼리는 최소화
    - 반환:
      {
        "status": {
          "today_total": int,
          "today_by_type": [ {type_code, type_name, count}, ... ]
        },
        "per_cctv_map": {
          <cctv_id>: { "total": int, "by_type": [ {type_code, type_name, count}, ... ] },
          ...
        }
      }
    """
    if not cctv_ids:
        return {
            "status": {
                "today_total": 0,
                "today_by_type": [],
            },
            "per_cctv_map": {},
        }

    start_utc, end_utc = today_range()

    # ---------- (1) 전체(경찰서) 기준 violation type별 카운트 ----------
    station_by_type_stmt = (
        select(
            ViolationType.code,
            ViolationType.violation_name,
            func.count(ViolationEvent.id),
        )
        .select_from(ViolationEvent)
        .join(ViolationType, ViolationType.id == ViolationEvent.type_fk)
        .where(
            ViolationEvent.cctv_fk.in_(cctv_ids),
            ViolationEvent.detected_at >= start_utc,
            ViolationEvent.detected_at < end_utc,
        )
        .group_by(ViolationType.code, ViolationType.violation_name)
    )

    station_by_type_rows = db.execute(station_by_type_stmt).all()
    today_by_type = [
        {"type_code": code, "type_name": name, "count": cnt}
        for code, name, cnt in station_by_type_rows
    ]
    today_total = sum(item["count"] for item in today_by_type)

    # ---------- (2) 각 CCTV별 violation type별 카운트 ----------
    cctv_by_type_stmt = (
        select(
            ViolationEvent.cctv_fk.label("cctv_id"),
            ViolationType.code,
            ViolationType.violation_name,
            func.count(ViolationEvent.id).label("count"),
        )
        .select_from(ViolationEvent)
        .join(ViolationType, ViolationType.id == ViolationEvent.type_fk)
        .where(
            ViolationEvent.cctv_fk.in_(cctv_ids),
            ViolationEvent.detected_at >= start_utc,
            ViolationEvent.detected_at < end_utc,
        )
        .group_by(
            ViolationEvent.cctv_fk,
            ViolationType.code,
            ViolationType.violation_name,
        )
    )

    rows = db.execute(cctv_by_type_stmt).all()

    # CCTV별로 미리 0으로 초기화
    per_cctv_map: Dict[int, Dict[str, Any]] = {
        cctv_id: {"total": 0, "by_type": []} for cctv_id in cctv_ids
    }

    for cctv_id, code, name, cnt in rows:
        item = per_cctv_map.get(cctv_id)
        if item is None:
            continue
        item["total"] += cnt
        item["by_type"].append(
            {"type_code": code, "type_name": name, "count": cnt}
        )

    return {
        "status": {
            "today_total": today_total,
            "today_by_type": today_by_type,
        },
        "per_cctv_map": per_cctv_map,
    }


@router.get(
    "",
    status_code=200,
    response_model=DashboardResponse,
    responses={
        404: {"model": ErrorResponse, "description": "경찰서 없음"},
    },
)
def get_dashboard(
    me: CurrentStation = Depends(get_current_station),
    db: Session = Depends(get_db),
):
    """
    대시보드용 데이터
    - cctv_list: CCTV 기본 정보 + 오늘 기준 위반 통계(total, by_type)
    - type_list: 전체 위반 타입 목록
    - status: 경찰서 전체 기준 오늘 통계 (total, by_type)
    """
    print(f"\n{'=' * 50}")
    print(f"[Dashboard] 요청 station_id: {me.id}")

    # # 🔍 1. 캐시 확인
    # cached_data = get_cached_station_snapshot(me.id)
    # if cached_data:
    #     record_cache_hit()  # 🔥 통계 기록
    #     print(f"[Dashboard] ✅ 캐시에서 반환")
    #     return {
    #         "success": True,
    #         "data": cached_data
    #     }
    #
    # record_cache_miss()  # 🔥 통계 기록
    # print(f"[Dashboard] 💨 캐시 미스 - DB 조회 시작")

    # 2. 경찰서 존재 여부 확인
    station = db.get(PoliceStation, me.id)
    if not station:
        raise HTTPException(
            status_code=404,
            detail="요청한 경찰서 코드 데이터를 찾을 수 없습니다.",
        )

    # 3. CCTV 목록 조회
    cctv_rows = (
        db.query(
            CCTV.id,
            CCTV.cctv_name,
            CCTV.x_coord,
            CCTV.y_coord,
            CCTV.external_url,
            CCTV.is_active
        )
        .filter(CCTV.station_fk == me.id)
        .all()
    )
    cctv_ids: List[int] = [r[0] for r in cctv_rows]
    print(f"[Dashboard] CCTV 개수: {len(cctv_ids)}")

    # 4. 오늘 기준 집계 스냅샷 (station 전체 + per cctv)
    snapshot = station_snapshot(db=db, cctv_ids=cctv_ids)
    per_cctv_map: Dict[int, Dict[str, Any]] = snapshot["per_cctv_map"]

    # 5. CCTV 목록 + per_cctv 정보 합치기
    cctv_items_data = []
    for (cid, name, x, y, url, active) in cctv_rows:
        stats = per_cctv_map.get(cid, {"total": 0, "by_type": []})
        cctv_items_data.append(
            {
                "id": cid,
                "name": name,
                "x_coord": _decimal_to_float(x),
                "y_coord": _decimal_to_float(y),
                "is_active": active,
                "external_url": url or "",
                "total": stats["total"],
                "by_type": stats["by_type"],
            }
        )

    cctv_list = [CctvItem(**row) for row in cctv_items_data]

    # 6. 위반 타입 목록 조회
    violation_types = db.query(ViolationType).all()
    type_items_data = [
        {
            "id": vt.id,
            "code": vt.code,
            "name": vt.violation_name,
            "description": vt.description,
            "law": vt.law,
            "fine_amount": vt.fine_amount,
        }
        for vt in violation_types
    ]
    type_list = [TypeItem(**row) for row in type_items_data]

    # 7. 전체 상태(status) 구성
    status = ViolationStatus(**snapshot["status"])

    # 8. 응답 데이터 구성
    dashboard_data = DashboardData(
        cctv_list=cctv_list,
        type_list=type_list,
        status=status,
    )

    # # 🔥 9. 캐시 저장
    # cache_dict = {
    #     "cctv_list": [item.model_dump() for item in cctv_list],
    #     "type_list": [item.model_dump() for item in type_list],
    #     "status": status.model_dump(),
    # }
    #
    # print(f"[Dashboard] 🔥 캐시 저장 시작")
    # cache_station_snapshot(me.id, cache_dict)
    print(f"{'=' * 50}\n")

    return DashboardResponse(
        success=True,
        data=dashboard_data,
    )
