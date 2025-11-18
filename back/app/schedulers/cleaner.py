from __future__ import annotations
from datetime import datetime, timezone, timedelta
import logging

from app.services.s3_service import S3Service
from app.database import SessionLocal
from app.models import ViolationEvent

logger = logging.getLogger("uvicorn.error")

def daily_s3_cleanup():
    """
    매일 KST 00:00에 실행되는 S3 삭제 작업
    """
    logger.info("[S3 Cleanup] 실행 시작")

    s3 = S3Service()
    deleted = s3.delete_files_in_date_folder()  # 오늘 날짜 기준 삭제

    logger.info(f"[S3 Cleanup] 완료 — 삭제된 파일 수: {deleted}")

def mark_expired_violations_deleted():
    """
    매일 KST 기준으로 expiration_date가 '오늘'인 ViolationEvent의 status를 'DELETED'로 변경
    """
    logger.info("[Violation Cleanup] 실행 시작")

    kst = timezone(timedelta(hours=9))
    today = datetime.now(kst).date()

    db = SessionLocal()
    try:
        # expiration_date == 오늘이면서 이미 DELETED 아닌 것만
        q = db.query(ViolationEvent).filter(
            ViolationEvent.expiration_date == today,
            ViolationEvent.status != "DELETED",
        )

        updated_count = q.update(
            {ViolationEvent.status: "DELETED"},
            synchronize_session=False,
        )
        db.commit()

        logger.info(
            f"[Violation Cleanup] expiration_date={today} 인 행 {updated_count}개를 DELETED로 변경"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"[Violation Cleanup] 에러 발생: {e}", exc_info=True)
    finally:
        db.close()