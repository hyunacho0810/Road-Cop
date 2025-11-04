from __future__ import annotations
from typing import List, Optional, Dict, Any
from app.schemas.base_schema import BaseSchema

class CctvItem(BaseSchema):
    id: int
    name: str
    x_coord: float
    y_coord: float
    external_kind: str
    external_key: str
    address: Optional[str] = None

class TypeCount(BaseSchema):
    type_code: str
    type_name: str
    count: int

class DashboardResult(BaseSchema):
    items: List[CctvItem]
    # TODO: CCTV 목록 페이지네이션으로 한 번에 많은 데이터 전송으로 인한 부하 경감

class DashboardData(BaseSchema):
    message: str = "CCTV 목록 조회 성공"
    result: DashboardResult

class DashboardMainResponse(BaseSchema):
    success: bool = True
    data: DashboardData

class CctvDetailResponse(BaseSchema):
    cctv_id: int
    today_total: int
    today_by_type: List[TypeCount]
