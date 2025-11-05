from __future__ import annotations
from typing import List, Optional
from app.schemas.base_schema import BaseSchema

class CctvItem(BaseSchema):
    id: int
    name: str
    x_coord: float
    y_coord: float
    external_kind: str
    external_key: str
    address: Optional[str] = None

class DashboardData(BaseSchema):
    items: List[CctvItem]

class DashboardResponse(BaseSchema):
    success: bool = True
    data: DashboardData
