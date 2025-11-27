from datetime import datetime, timezone

from fastapi import (
    APIRouter, HTTPException, Header, Depends, Query, Path,
    Security, HTTPException, status
)
from sqlalchemy.orm import Session
from fastapi.security import APIKeyHeader
from app.database import get_db
from app.models import Notice
from app.utils.auth_utils import verify_cctv_token

device_token_header = APIKeyHeader(name="X-Device-Token", auto_error=False)

def verify_device_token(x_device_token: str = Security(device_token_header)):
    if not x_device_token:
      raise HTTPException(
          status_code=status.HTTP_403_FORBIDDEN,
          detail="Could not validate device token"
      )
    # Perform token validation logic here
    payload = verify_cctv_token(x_device_token)
    return payload

def generate_notice_number(
        violation_type: int,
        now: datetime,
        db: Session
):
    # 해당 연도 마지막 번호 조회
    date = now.strftime('%Y%m%d')
    last_notice = db.query(Notice).filter(Notice.notice_number.like(f"RN-{date}-{violation_type}-%")).order_by(Notice.id.desc()).first()

    if last_notice:
        last_num = int(last_notice.notice_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1

    return f"RN-{date}-{violation_type}-{new_num:06d}"
