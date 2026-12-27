"""Exact INR money helpers. All internal amounts are integer paise."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

PAISE_PER_RUPEE = 100

def rupees_to_paise(value) -> int:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Amount must be a valid number.")
    if not amount.is_finite() or amount < 0:
        raise ValueError("Amount must be a finite, non-negative number.")
    return int((amount * PAISE_PER_RUPEE).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def paise_to_rupees(paise: int) -> str:
    return f"{Decimal(paise) / PAISE_PER_RUPEE:.2f}"

def percentage_of(amount_paise: int, rate) -> int:
    rate_decimal = Decimal(str(rate))
    if not rate_decimal.is_finite() or rate_decimal < 0 or rate_decimal > 100:
        raise ValueError("Percentage must be between 0 and 100.")
    result = (Decimal(amount_paise) * rate_decimal / Decimal(100))
    return int(result.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
