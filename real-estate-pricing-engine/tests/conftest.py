import pytest
from app.rule_manager import load_config

@pytest.fixture
def sample_config():
    return {
        "currency": "INR",
        "rules": [
            {"id": "A", "name": "Ten percent", "type": "discount", "priority": 1,
             "enabled": True, "discount_type": "percentage", "value": 10, "exclusive_group": None},
            {"id": "B", "name": "Five percent", "type": "discount", "priority": 2,
             "enabled": True, "discount_type": "percentage", "value": 5, "exclusive_group": None}
        ],
        "coupons": [
            {"code": "WELCOME10", "type": "percentage", "value": 10, "enabled": True, "minimum_purchase": 0},
            {"code": "FIXED", "type": "fixed", "value": 500, "enabled": True, "minimum_purchase": 0},
            {"code": "OLD", "type": "percentage", "value": 10, "enabled": True,
             "expires_on": "2020-01-01", "minimum_purchase": 0}
        ],
        "gst_slabs": [{"category": "standard", "rate": 5}, {"category": "zero", "rate": 0}]
    }
