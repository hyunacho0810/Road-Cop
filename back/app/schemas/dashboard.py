from __future__ import annotations
from typing import List, Optional
from app.schemas.base_schema import BaseSchema
from pydantic import ConfigDict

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

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "data": {
                    "items": [
                        {
                            "id": 2,
                            "name": "강남대로 CCTV 2",
                            "xCoord": 127.0286,
                            "yCoord": 37.4984,
                            "externalKind": "GN",
                            "externalKey": "CCTV-GL-002",
                            "address": "서울 강남구 강남대로 2"
                        },
                        {
                            "id": 1,
                            "name": "강남대로 CCTV 1",
                            "xCoord": 127.0276,
                            "yCoord": 37.4979,
                            "externalKind": "GN",
                            "externalKey": "CCTV-GL-001",
                            "address": "서울 강남구 강남대로 1"
                        }
                    ]
                }
            }

        }
    )
