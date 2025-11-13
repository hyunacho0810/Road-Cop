from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import Tuple

seoul_tz = timezone(timedelta(hours=9))
now_seoul = datetime.now(seoul_tz)

def today_range() -> Tuple[datetime, datetime]:
    """
    오늘을 UTC로 변환한 튜플을 반환.
    """
    now = datetime.now(seoul_tz)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return start.astimezone(seoul_tz), now.astimezone(seoul_tz)
