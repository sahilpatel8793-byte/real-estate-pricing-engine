import pytest
from app.gst_calculator import calculate_gst

def test_five_percent_gst():
    assert calculate_gst(10000, "a", [{"category":"a","rate":5}]) == (500, 5)

def test_eighteen_percent_gst():
    assert calculate_gst(10000, "a", [{"category":"a","rate":18}]) == (1800, 18)

def test_zero_gst():
    assert calculate_gst(10000, "a", [{"category":"a","rate":0}]) == (0, 0)

def test_unknown_category_rejected():
    with pytest.raises(ValueError):
        calculate_gst(10000, "missing", [])
