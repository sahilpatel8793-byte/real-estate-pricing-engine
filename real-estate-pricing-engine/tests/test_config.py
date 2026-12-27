import pytest
from app.rule_manager import validate_config

def test_valid_config(sample_config):
    assert validate_config(sample_config)

def test_duplicate_rule_id_rejected(sample_config):
    sample_config["rules"].append(dict(sample_config["rules"][0]))
    with pytest.raises(ValueError):
        validate_config(sample_config)

def test_invalid_percentage_rejected(sample_config):
    sample_config["rules"][0]["value"] = 150
    with pytest.raises(ValueError):
        validate_config(sample_config)
