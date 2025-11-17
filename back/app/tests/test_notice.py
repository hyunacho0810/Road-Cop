from datetime import datetime, timezone, timedelta

import pytest
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Notice

def test_generate_notice_number(db: Session = next(get_db())):
    """
    Test the generation of notice numbers
    """
    # Arrange
    now_utc = datetime.now(timezone.utc)
    violation_type = 1  # Example violation type

    # Act
    first_notice_number = generate_notice_number(violation_type, now_utc, db)

    # Assert
    assert first_notice_number.startswith(f"RN-{now_utc.strftime('%Y%m%d')}-{violation_type}-")
    assert len(first_notice_number.split('-')[-1]) == 6  # 6-digit zero-padded number

def test_generate_notice_number_sequence(db: Session = next(get_db())):
    """
    Test that subsequent notice numbers increment correctly
    """
    now_utc = datetime.now(timezone.utc)
    violation_type = 2

    # 1. 첫 notice 번호 생성
    first_notice_number = generate_notice_number(violation_type, now_utc, db)

    # 2. "실제처럼" Notice 레코드를 하나 저장
    notice = Notice(
        violation_fk=1,  # FK 필수면 알맞게 채우기
        station_fk=1,
        car_fk="12가3456",
        notice_number=first_notice_number,
        due_date=now_utc + timedelta(days=30),
        created_at=now_utc,
        expires_at=now_utc + timedelta(days=60),
    )
    db.add(notice)
    db.commit()

    # 3. 두 번째 notice 번호 생성
    second_notice_number = generate_notice_number(violation_type, now_utc, db)

    first_num = int(first_notice_number.split('-')[-1])
    second_num = int(second_notice_number.split('-')[-1])

    assert second_num == first_num + 1

def generate_notice_number(
    violation_type: int,
    now: datetime,
    db: Session
):
    """
    Generate a unique notice number based on date and violation type

    Args:
        violation_type (int): Type of violation
        now (datetime): Current datetime
        db (Session): Database session

    Returns:
        str: Unique notice number in format RN-YYYYMMDD-ViolationType-Sequence
    """
    # Get the date in YYYYMMDD format
    date = now.strftime('%Y%m%d')

    # Query the last notice for this date and violation type
    last_notice = db.query(Notice).filter(
        Notice.notice_number.like(f"RN-{date}-{violation_type}-%")
    ).order_by(Notice.id.desc()).first()

    # Determine the next sequence number
    if last_notice:
        last_num = int(last_notice.notice_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1

    # Generate the full notice number
    return f"RN-{date}-{violation_type}-{new_num:06d}"

if __name__ == "__main__":
    # Optional: Add some basic demonstration or testing
    now_utc = datetime.now(timezone.utc)
    db_gen = get_db()
    db = next(db_gen)

    try:
        notice_number = generate_notice_number(3, now_utc, db)
        print(f"Generated Notice Number: {notice_number}")
    finally:
        # Ensure database session is properly closed
        try:
            next(db_gen)
        except StopIteration:
            pass