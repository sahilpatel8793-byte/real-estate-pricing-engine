from datetime import date
import pytest
from app.coupon_engine import apply_coupon

COUPONS = [
    {"code":"PCT","type":"percentage","value":10,"enabled":True,"minimum_purchase":0},
    {"code":"FIX","type":"fixed","value":250,"enabled":True,"minimum_purchase":0},
    {"code":"OLD","type":"percentage","value":10,"enabled":True,"expires_on":"2020-01-01"},
    {"code":"MIN","type":"percentage","value":10,"enabled":True,"minimum_purchase":200}
]

def test_valid_percentage_coupon():
    remaining, info = apply_coupon(10000, "pct", COUPONS, date(2026,1,1))
    assert remaining == 9000 and info["code"] == "PCT"

def test_invalid_coupon():
    with pytest.raises(ValueError):
        apply_coupon(10000, "NOPE", COUPONS)

def test_expired_coupon():
    with pytest.raises(ValueError):
        apply_coupon(10000, "OLD", COUPONS, date(2026,1,1))

def test_minimum_purchase():
    with pytest.raises(ValueError):
        apply_coupon(10000, "MIN", COUPONS, date(2026,1,1))
