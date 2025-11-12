# main.py
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
import os
from dotenv import load_dotenv

load_dotenv()

from app.database import engine
import uvicorn
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware
# from app.utils.mqtt_manager import mqtt_client

# 라우터 import 추가
from app.routers import auth, violations, notices, dashboards, ws_dashboard, violations_mqtt

ENV = os.getenv("ENV", "development")

app = FastAPI(
    docs_url="/docs" if ENV == "development" else None,
    redoc_url="/redoc" if ENV == "development" else None,
    openapi_url="/openapi.json" if ENV == "development" else None
)

app.add_middleware(
    ProxyHeadersMiddleware,
    trusted_hosts=["k13a302.p.ssafy.io", "roadcop.store", "localhost"]
)

origins = [
    "http://localhost:5173",
    "https://k13a302.p.ssafy.io",
    "https://roadcop.store"
]

# mqtt_client.init_app(app)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 422 Validation Error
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

# 400, 404, 403, 500 등 HTTP Exception
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "message": exc.detail,
                "details": None
            }
        }
    )

# 500 Unhandled Exception
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    print(f"Unhandled error: {exc}")  # 로그 남기기
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "message": "서버 내부 오류가 발생했습니다.",
                "details": None
            }
        }
    )

# 라우터 등록 추가
app.include_router(auth.router)
app.include_router(violations.router)
app.include_router(notices.router)
app.include_router(dashboards.router)
app.include_router(ws_dashboard.router)


@app.get("/")
async def root():
    return {"health_status": "ok"}


@app.get("/api/v1/mqtt/status")
async def mqtt_status():
    """MQTT 연결 상태 확인"""
    return {
        "success": True,
        "data": {
            "broker": mqtt_client.config.host,
            "port": mqtt_client.config.port,
            "version": "MQTTv311"
        }
    }

@app.get("/health")
def health():
    """헬스체크 엔드포인트 (Blue-Green 배포용)"""
    return {
        "status": "healthy",
        "service": "traffic-violation-api",
        "version": "1.0.0"
    }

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
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        proxy_headers=True,
        forwarded_allow_ips="*",       # 또는 "127.0.0.1"
    )