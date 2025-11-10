from __future__ import annotations
from typing import List, Optional

from app.schemas.base_schema import BaseSchema
from pydantic import ConfigDict

class CctvItem(BaseSchema):
    id: int
    name: str
    x_coord: float
    y_coord: float
    external_url: str
    total: int
    by_type: List[ViolationSummary] = []

class TypeItem(BaseSchema):
    id: int
    code: str
    name: str
    description: str
    law: Optional[str] = None
    fine_amount: int

class ViolationSummary(BaseSchema):
    type_code: str
    type_name: str
    count: int

class ViolationStatus(BaseSchema):
    today_total: int
    today_by_type: List[ViolationSummary]

class DashboardData(BaseSchema):
    cctv_list: List[CctvItem]
    type_list: List[TypeItem]
    status: ViolationStatus

class DashboardResponse(BaseSchema):
    success: bool = True
    data: DashboardData

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "data": {
                    "cctv": [
                        {
                            "id": 2,
                            "name": "역삼역",
                            "xCoord": 127.0286,
                            "yCoord": 37.4984,
                            "externalUrl": "https://www.utic.go.kr/jsp/map/openDataCctvStream.jsp?key=wCLPUJvJyXiwRAomvuRl655hJgwVLXSp6cwgS14doiA&cctvid=L010426&cctvName=%25EC%2597%25AD%25EC%2582%25BC%25EC%2597%25AD&kind=Seoul&cctvip=undefined&cctvch=53&id=296&cctvpasswd=undefined&cctvport=undefined",
                        },
                        {
                            "id": 1,
                            "name": "강남역",
                            "xCoord": 127.0276,
                            "yCoord": 37.4979,
                            "externalUrl": "https://www.utic.go.kr/jsp/map/openDataCctvStream.jsp?key=wCLPUJvJyXiwRAomvuRl655hJgwVLXSp6cwgS14doiA&cctvid=L010009&cctvName=%25EA%25B0%2595%25EB%2582%25A8%25EC%2597%25AD&kind=Seoul&cctvip=undefined&cctvch=52&id=207&cctvpasswd=undefined&cctvport=undefined",
                        }
                    ]
                }
            }

        }
    )
