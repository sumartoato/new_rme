from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session


def generate_sequence_number(db: Session, model, column, prefix: str, pad: int = 6) -> str:
    """Generate a sequential business number like MRN, invoice number, etc.

    Format: {PREFIX}-{YYYYMMDD}-{sequence}. The sequence resets daily and is derived
    from the count of existing rows created "today" to keep things simple and portable.
    """
    today_str = datetime.now().strftime("%Y%m%d")
    like_pattern = f"{prefix}-{today_str}-%"
    count = db.scalar(select(func.count()).select_from(model).where(column.like(like_pattern))) or 0
    sequence = str(count + 1).zfill(pad)
    return f"{prefix}-{today_str}-{sequence}"
