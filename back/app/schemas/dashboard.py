from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime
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

# 새로운 API를 위한 스키마
class CCTVItem(BaseSchema):
    violation_id: int
    violation_code: str  # violation_type의 code
    car_number: str      # notice의 car_fk
    violation_name: str  # violation_type의 name
    detected_at: datetime  # violation_event의 detected_at

class CCTVResult(BaseSchema):
    items: List[CCTVItem]
    total: int
    page: int
    size: int
    total_pages: int

class CCTVData(BaseSchema):
    message: str = "CCTV 위반 목록 조회 성공"
    result: CCTVResult

class CCTVEventResponse(BaseSchema):
    success: bool = True
    data: CCTVData

class MediaFileInfo(BaseSchema):
    file_type: str
    file_path_s3: str
    file_name: str

class EventDetailResult(BaseSchema):
    code: str
    car_number: str
    violation_name: str
    detected_at: datetime
    law: Optional[str] = None
    media: List[MediaFileInfo]

class EventDetailData(BaseSchema):
    message: str = "이벤트 조회에 성공했습니다."
    result: EventDetailResult

class EventDetailResponse(BaseSchema):
    success: bool = True
    data: EventDetailData