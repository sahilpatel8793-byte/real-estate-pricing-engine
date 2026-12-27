import pytest
from app.pricing_engine import calculate_price

def test_normal_price(sample_config):
    result = calculate_price("1000", "zero", config=sample_config)
    assert result["original_price"] == "1000.00"
    assert result["final_price"] == "855.00"

def test_zero_price_rejected(sample_config):
    with pytest.raises(ValueError):
        calculate_price("0", "standard", config=sample_config)

def test_negative_price_rejected(sample_config):
    with pytest.raises(ValueError):
        calculate_price("-1", "standard", config=sample_config)

def test_large_price(sample_config):
    result = calculate_price("999999999.99", "zero", config=sample_config)
    assert int(result["final_price_paise"]) > 0

def test_coupon_included_in_final_price(sample_config):
    result = calculate_price("1000", "zero", "WELCOME10", sample_config)
    assert result["coupon_discount"] == "85.50"
    assert result["final_price"] == "769.50"
