"""Coupon validation and application."""
from datetime import date
from .money import percentage_of, rupees_to_paise

def apply_coupon(amount_paise, code, coupons, today=None):
    if not code:
        return amount_paise, None
    today = today or date.today()
    wanted = code.strip().upper()
    coupon = next((c for c in coupons if str(c.get("code", "")).upper() == wanted), None)
    if not coupon or not coupon.get("enabled", True):
        raise ValueError("Invalid or disabled coupon code.")
    expiry = coupon.get("expires_on")
    if expiry and date.fromisoformat(expiry) < today:
        raise ValueError("Coupon has expired.")
    minimum = rupees_to_paise(coupon.get("minimum_purchase", 0))
    if amount_paise < minimum:
        raise ValueError("Minimum purchase amount not met for this coupon.")
    kind, value = coupon["type"], coupon["value"]
    if kind == "percentage":
        discount = percentage_of(amount_paise, value)
    elif kind == "fixed":
        discount = min(rupees_to_paise(value), amount_paise)
    else:
        raise ValueError(f"Unsupported coupon type: {kind}")
    discount = min(discount, amount_paise)
    remaining = amount_paise - discount
    return remaining, {
        "code": wanted,
        "discount_paise": discount,
        "discount_rupees": f"{discount / 100:.2f}"
    }
