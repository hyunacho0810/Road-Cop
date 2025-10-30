from __future__ import annotations
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from typing import Tuple

def today_range_kst_to_utc() -> Tuple[datetime, datetime]:
    """
    오늘(KST 00:00 ~ 현재)을 UTC로 변환한 튜플을 반환.
    """
    now_kst = datetime.now(ZoneInfo("Asia/Seoul"))
    start_kst = now_kst.replace(hour=0, minute=0, second=0, microsecond=0)
    return start_kst.astimezone(timezone.utc), now_kst.astimezone(timezone.utc)
