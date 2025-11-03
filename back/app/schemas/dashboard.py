from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class CctvItem(BaseModel):
    id: int
    name: str
    x_coord: float
    y_coord: float
    external_kind: str
    external_key: str
    address: Optional[str] = None

class TypeCount(BaseModel):
    typeCode: str
    typeName: str
    count: int

class DashboardResult(BaseModel):
    items: List[CctvItem]
    # TODO: CCTV 목록 페이지네이션으로 한 번에 많은 데이터 전송으로 인한 부하 경감

class DashboardData(BaseModel):
    message: str = "CCTV 목록 조회 성공"
    result: DashboardResult

class DashboardMainResponse(BaseModel):
    success: bool = True
    data: DashboardData

class CctvDetailResponse(BaseModel):
    cctvId: int
    todayTotal: int
    todayByType: List[TypeCount]
