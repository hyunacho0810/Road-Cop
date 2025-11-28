# main.py
from fastapi import FastAPI, Request, status, Depends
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
from app.utils.mqtt_manager import mqtt_client
from app.socket_server import sio
import socketio

# 라우터 import 추가
from app.routers import auth, violations, notices, dashboards, violations_mqtt

import logging
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.schedulers.cleaner import daily_s3_cleanup, mark_expired_violations_deleted
from app.utils.redis_utils import get_cache_stats, reset_cache_stats, test_async_redis_connection
from app.utils.auth_utils import get_current_station, CurrentStation
import uuid

ENV = os.getenv("ENV", "development")
logger = logging.getLogger("uvicorn.error")
scheduler = BackgroundScheduler(timezone="Asia/Seoul")
INSTANCE_ID = uuid.uuid4().hex
logger.info(f"🔵 FASTAPI INSTANCE STARTED: {INSTANCE_ID}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ---- 🔥 Redis 비동기 연결 테스트 추가 ----
    logger.info("🔴 Redis 비동기 연결 테스트 시작...")
    redis_ok = await test_async_redis_connection()
    if not redis_ok:
        logger.error("⚠️ Redis 비동기 연결 실패 - Socket.IO 크로스 인스턴스 통신 불가")
    else:
        logger.info("✅ Redis 비동기 연결 성공 - Socket.IO 크로스 인스턴스 통신 가능")

    # ---- MQTT 연결 ----
    # try:
    #     logger.info("🚀 MQTT connection() 호출 시도")
    #     await mqtt_client.connection()  # ⭐ fastapi-mqtt 공식 예제
    #     logger.info("✅ MQTT connection() 호출 완료 (브로커 접속 시도 중)")
    # except Exception as e:
    #     logger.error(f"❌ MQTT connection() 실패: {e}", exc_info=True)


    # ---- 스케줄러 작업 등록 ----
    # S3에 저장된 파일 삭제: 매일 00:00 KST
    scheduler.add_job(
        daily_s3_cleanup,
        CronTrigger(hour=0, minute=0, timezone="Asia/Seoul"),  # 매일 00:00 KST
        id="daily_s3_cleanup",
        replace_existing=True
    )

    # ViolationEvent 만료 상태 변경: 매일 00:01 (조금 시간 차 두기)
    scheduler.add_job(
        mark_expired_violations_deleted,
        CronTrigger(hour=0, minute=1, timezone="Asia/Seoul"),
        id="mark_expired_violations_deleted",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started")
    yield

    # ---- 서버 종료 시 스케줄러도 종료 ----
    scheduler.shutdown()
    logger.info("Scheduler ended")

    # ---- MQTT 연결 종료 ----
    # try:
    #     await mqtt_client.client.disconnect()
    #     logger.info("🔌 MQTT client.disconnect() 완료")
    # except Exception as e:
    #     logger.error(f"❌ MQTT disconnect 실패: {e}", exc_info=True)

fastapi_app = FastAPI(
    lifespan=lifespan,
    docs_url="/docs" if ENV == "development" else None,
    redoc_url="/redoc" if ENV == "development" else None,
    openapi_url="/openapi.json" if ENV == "development" else None,
    # redirect_slashes=True (기본값) - trailing slash 자동 처리
)

fastapi_app.add_middleware(
    ProxyHeadersMiddleware,
    trusted_hosts=["k13a302.p.ssafy.io", "roadcop.store", "localhost"]
)

origins = [
    "http://localhost:5173",
    "https://k13a302.p.ssafy.io",
    "https://roadcop.store"
]

# CORS 설정
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 422 Validation Error
@fastapi_app.exception_handler(RequestValidationError)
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
@fastapi_app.exception_handler(StarletteHTTPException)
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
@fastapi_app.exception_handler(Exception)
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
fastapi_app.include_router(auth.router)
fastapi_app.include_router(violations.router)
fastapi_app.include_router(notices.router)
fastapi_app.include_router(dashboards.router)

@fastapi_app.get("/health")
def health():
    """헬스체크 엔드포인트 (Blue-Green 배포용)"""
    return {
        "status": "healthy",
        "service": "traffic-violation-api",
        "version": "1.0.0"
    }


# 🔥 새로운 엔드포인트 추가
@fastapi_app.get("/health/socketio")
async def socketio_health():
    """Socket.IO + Redis 상태 확인"""
    try:
        from app.socket_server import sio, INSTANCE_ID as SOCKETIO_INSTANCE_ID

        # Redis Manager 연결 상태 확인
        redis_connected = hasattr(sio.manager, 'redis') or isinstance(sio.manager, socketio.AsyncRedisManager)

        # 현재 활성 room 목록
        rooms = list(sio.manager.rooms.keys())

        # 전체 연결된 클라이언트 수
        total_clients = sum(len(clients) for clients in sio.manager.rooms.values())

        return {
            "success": True,
            "data": {
                "instance_id": SOCKETIO_INSTANCE_ID,
                "redis_manager_enabled": redis_connected,
                "active_rooms": rooms,
                "total_clients": total_clients,
                "room_details": {
                    room: len(clients)
                    for room, clients in sio.manager.rooms.items()
                }
            }
        }
    except Exception as e:
        logger.error(f"❌ Socket.IO health check 실패: {e}", exc_info=True)
        return {
            "success": False,
            "error": {"message": str(e)}
        }


@fastapi_app.get("/health/redis")
async def redis_health():
    """Redis 연결 상태 상세 확인"""
    from app.utils.redis_utils import redis_client, get_redis_url

    try:
        # 동기 Redis 테스트
        sync_ok = redis_client.ping()

        # 비동기 Redis 테스트
        async_ok = await test_async_redis_connection()

        return {
            "success": True,
            "data": {
                "instance_id": INSTANCE_ID,
                "sync_redis": "connected" if sync_ok else "disconnected",
                "async_redis": "connected" if async_ok else "disconnected",
                "redis_url": get_redis_url().split("@")[-1]  # 비밀번호 제외
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": {"message": str(e)}
        }


@fastapi_app.get("/api/v1/mqtt/status")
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

@fastapi_app.get("/api/v1/cache/stats")
async def cache_statistics():
    """캐시 통계 조회 (개발/모니터링용)"""
    return {
        "success": True,
        "data": get_cache_stats()
    }

@fastapi_app.delete("/api/v1/cache/stats")
async def reset_statistics():
    """캐시 통계 초기화"""
    reset_cache_stats()
    return {
        "success": True,
        "message": "캐시 통계가 초기화되었습니다."
    }

app = socketio.ASGIApp(
    socketio_server=sio,
    other_asgi_app=fastapi_app
    )

# 터미널에 "python main.py" 입력하면 서버 실행
if __name__ == "__main__" :
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        proxy_headers=True,
        forwarded_allow_ips="*",       # 또는 "127.0.0.1"
    )