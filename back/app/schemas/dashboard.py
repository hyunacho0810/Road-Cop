from __future__ import annotations
from typing import List, Optional

from app.schemas.base_schema import BaseSchema
from pydantic import ConfigDict

class CctvItem(BaseSchema):
    id: int
    name: str
    x_coord: float
    y_coord: float
    is_active: bool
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
                        "cctvList": [
                                {
                                    "id": 10818,
                                    "name": "강남역",
                                    "xCoord": 127.02783,
                                    "yCoord": 37.49823,
                                    "externalUrl": "https://www.utic.go.kr/jsp/map/openDataCctvStream.jsp?key=wCLPUJvJyXiwRAomvuRl655hJgwVLXSp6cwgS14doiA&cctvid=L010009&cctvName=%25EA%25B0%2595%25EB%2582%25A8%25EC%2597%25AD&kind=Seoul&cctvip=undefined&cctvch=52&id=207&cctvpasswd=undefined&cctvport=undefined",
                                    "total": 0,
                                    "byType": []
                                },
                                {
                                    "id": 11095,
                                    "name": "역삼역",
                                    "xCoord": 127.0365622,
                                    "yCoord": 37.50071403,
                                    "externalUrl": "https://www.utic.go.kr/jsp/map/openDataCctvStream.jsp?key=wCLPUJvJyXiwRAomvuRl655hJgwVLXSp6cwgS14doiA&cctvid=L010426&cctvName=%25EC%2597%25AD%25EC%2582%25BC%25EC%2597%25AD&kind=Seoul&cctvip=undefined&cctvch=53&id=296&cctvpasswd=undefined&cctvport=undefined",
                                    "total": 3,
                                    "byType": [
                                        {
                                            "typeCode": "CENTER_LINE",
                                            "typeName": "중앙선 침범",
                                            "count": 1
                                        },
                                        {
                                            "typeCode": "DOUBLE_LANE_CHANGE",
                                            "typeName": "2개 차로 연속 변경",
                                            "count": 1
                                        },
                                        {
                                            "typeCode": "LANE_CROSSING",
                                            "typeName": "차선 물기",
                                            "count": 1
                                        }
                                    ]
                                },
                                {
                                    "id": 12885,
                                    "name": "서울 강남 강남대로",
                                    "xCoord": 127.0261993,
                                    "yCoord": 37.5013504,
                                    "externalUrl": "https://www.utic.go.kr/jsp/map/openDataCctvStream.jsp?key=wCLPUJvJyXiwRAomvuRl655hJgwVLXSp6cwgS14doiA&cctvid=L933107&cctvName=%25EC%2584%259C%25EC%259A%25B8%2520%25EA%25B0%2595%25EB%2582%25A8%2520%25EA%25B0%2595%25EB%2582%25A8%25EB%258C%2580%25EB%25A1%259C&kind=KB&cctvip=9999&cctvch=undefined&id=undefined&cctvpasswd=undefined&cctvport=undefined",
                                    "total": 0,
                                    "byType": []
                                }
                            ],
                        "typeList": [
                            {
                                "id": 1,
                                "code": "SOLID_LINE_CHANGE",
                                "name": "실선구간 차선변경",
                                "description": "실선구간에서의 차선 변경",
                                "law": "도로교통법 제14조 제5항 및 동법 시행규칙 별표 6 - '진로변경 위반’",
                                "fineAmount": 30000
                            },
                            {
                                "id": 2,
                                "code": "SIMULTANEOUS_LANE_CHANGE",
                                "name": "동시 차로변경",
                                "description": "여러 차량과 동시에 차로 변경",
                                "law": "도로교통법 제19조 제3항",
                                "fineAmount": 30000
                            },
                            {
                                "id": 3,
                                "code": "LANE_CROSSING",
                                "name": "차선 물기",
                                "description": "차선을 걸치거나 물며 주행",
                                "law": "도로교통법 제14조(차로의 설치 등) 제2항의 차로 통행 준수 의무 위반",
                                "fineAmount": 30000
                            },
                        ],
                    "status": {
                        "todayTotal": 3,
                        "todayByType": [
                            {
                                "typeCode": "CENTER_LINE",
                                "typeName": "중앙선 침범",
                                "count": 1
                            },
                            {
                                "typeCode": "DOUBLE_LANE_CHANGE",
                                "typeName": "2개 차로 연속 변경",
                                "count": 1
                            },
                            {
                                "typeCode": "LANE_CROSSING",
                                "typeName": "차선 물기",
                                "count": 1
                            }
                        ]
                    }
                }
            }
        }
    )
