from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class CctvItem(BaseModel):
    id: int
    name: str
    x: float
    y: float
    address: Optional[str] = None

class TypeCount(BaseModel):
    typeCode: str
    typeName: str
    count: int

class DashboardMainResponse(BaseModel):
    stationId: int
    stationName: str
    boundaryPolygon: Optional[Dict[str, Any]] = None
    cctvs: List[CctvItem]
    todayTotal: int
    todayByType: List[TypeCount]

class CctvDetailResponse(BaseModel):
    cctvId: int
    todayTotal: int
    todayByType: List[TypeCount]

class StreamUrlResponse(BaseModel):
    url: str
    expiresAt: int
