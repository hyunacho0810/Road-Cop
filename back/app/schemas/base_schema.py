from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from pydantic.alias_generators import to_camel

# ==================== FE 통신 Schemas (snake-camel visa versa)====================

class BaseSchema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True
    )


# ==================== Error Schemas ====================

class ErrorDetail(BaseSchema):
    """에러 상세 정보"""
    message: str = Field(..., description="에러 메시지")
    details: Optional[dict] = Field(None, description="추가 에러 상세 정보")


class ErrorResponse(BaseSchema):
    """공통 에러 응답"""
    success: bool = Field(False, description="성공 여부")
    error: ErrorDetail = Field(..., description="에러 정보")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": False,
                "error": {
                    "message": "요청한 리소스를 찾을 수 없습니다.",
                    "details": None
                }
            }
        }
    )