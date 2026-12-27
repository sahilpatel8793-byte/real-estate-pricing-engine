import pytest
from app.money import rupees_to_paise, paise_to_rupees, percentage_of

def test_rupees_to_paise():
    assert rupees_to_paise("12.34") == 1234

def test_rounding_half_up():
    assert rupees_to_paise("1.005") == 101

def test_paise_to_rupees():
    assert paise_to_rupees(1234) == "12.34"

def test_percentage_precision():
    assert percentage_of(10001, 10) == 1000

def test_negative_money_rejected():
    with pytest.raises(ValueError):
        rupees_to_paise("-0.01")
