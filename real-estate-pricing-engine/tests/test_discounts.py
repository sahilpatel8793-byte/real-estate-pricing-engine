import pytest
from app.discount_engine import apply_discounts

def test_single_percentage_discount():
    remaining, applied, _ = apply_discounts(10000, [{"id":"a","enabled":True,"priority":1,"discount_type":"percentage","value":10}])
    assert remaining == 9000 and len(applied) == 1

def test_multiple_discounts_stack():
    rules = [{"id":"a","priority":1,"discount_type":"percentage","value":10},
             {"id":"b","priority":2,"discount_type":"percentage","value":5}]
    remaining, applied, _ = apply_discounts(10000, rules)
    assert remaining == 8550 and len(applied) == 2

def test_fixed_discount():
    remaining, _, _ = apply_discounts(10000, [{"id":"a","priority":1,"discount_type":"fixed","value":25}])
    assert remaining == 7500

def test_discount_cannot_make_negative():
    remaining, _, _ = apply_discounts(10000, [{"id":"a","priority":1,"discount_type":"fixed","value":999999}])
    assert remaining == 0

def test_disabled_discount_ignored():
    remaining, applied, _ = apply_discounts(10000, [{"id":"a","enabled":False,"priority":1,"discount_type":"percentage","value":50}])
    assert remaining == 10000 and applied == []
