# main.py
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
import app.models as models
from app.database import engine
import uvicorn

# 라우터 import 추가
from app.routers import auth, violations, notices, dashboard, ws_dashboard

# DB 파일에 테이블 존재하지 않을 시 바로 생성
models.Base.metadata.create_all(bind=engine, checkfirst=True)
app = FastAPI()

origins = [
    "http://localhost:5173",
]

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Validation 에러를 사용자 친화적 메시지로 변환
    """
    errors = exc.errors()

    # 에러 타입별 한글 메시지 매핑
    error_messages = {
        "missing": "필수 입력값입니다",
        "string_type": "문자열 형식이어야 합니다",
        "int_parsing": "정수 형식이어야 합니다",
        "int_type": "정수 형식이어야 합니다",
        "value_error": "유효하지 않은 값입니다",
        "type_error": "타입이 올바르지 않습니다",
        "json_invalid": "JSON 형식이 올바르지 않습니다",
    }

    # 첫 번째 에러 처리
    first_error = errors[0]
    field_path = " > ".join(str(loc) for loc in first_error["loc"][1:])
    error_type = first_error["type"].split(".")[-1]  # "value_error.missing" -> "missing"

    # 커스텀 메시지 생성
    if error_type in error_messages:
        user_message = f"{field_path}: {error_messages[error_type]}"
    else:
        user_message = f"{field_path}: {first_error['msg']}"

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "message": user_message,
                "details": {
                    "field": field_path,
                    "value": first_error.get("input"),
                    "validation_errors": [
                        {
                            "field": " > ".join(str(loc) for loc in err["loc"][1:]),
                            "message": err["msg"],
                            "type": err["type"]
                        }
                        for err in errors
                    ] if len(errors) > 1 else None
                }
            }
        }
    )

# 라우터 등록 추가
app.include_router(auth.router)
app.include_router(violations.router)
app.include_router(notices.router)
app.include_router(dashboard.router)
app.include_router(ws_dashboard.router)

@app.get("/hello")
def hello():
    return {"message": "안녕하세요"}

@app.get("/health")
def health():
    """헬스체크 엔드포인트 (Blue-Green 배포용)"""
    return {
        "status": "healthy",
        "service": "traffic-violation-api",
        "version": "1.0.0"
    }

# 터미널에 "python main.py" 입력하면 서버 실행
if __name__ == "__main__" :
    uvicorn.run(app)