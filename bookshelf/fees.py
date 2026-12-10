from __future__ import annotations

from datetime import date

DAILY_FEE_CENTS = 25
MAX_FEE_CENTS = 1000


def late_fee_cents(due_on: date, returned_on: date) -> int:
    """Fee for returning a book after its due date, capped at MAX_FEE_CENTS."""
    days_late = (returned_on - due_on).days
    if days_late <= 0:
        return 0
    return min(days_late * DAILY_FEE_CENTS, MAX_FEE_CENTS)
