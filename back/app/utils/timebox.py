from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import Tuple


def today_range() -> Tuple[datetime, datetime]:
    """
    오늘을 UTC로 변환한 튜플을 반환.
    """
    seoul_tz = timezone(timedelta(hours=9))
    now = datetime.now(seoul_tz)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = now + timedelta(days=1)
    start -= timedelta(days=1)
    return start.astimezone(timezone.utc), end.astimezone(timezone.utc)
