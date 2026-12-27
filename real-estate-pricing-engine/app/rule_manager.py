"""Loads and validates pricing configuration from JSON (or YAML)."""
import json
from pathlib import Path

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "pricing_rules.json"

def load_config(path=None):
    config_path = Path(path or DEFAULT_CONFIG_PATH)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    suffix = config_path.suffix.lower()
    raw = config_path.read_text(encoding="utf-8")
    if suffix in {".yaml", ".yml"}:
        import yaml
        data = yaml.safe_load(raw)
    else:
        data = json.loads(raw)
    validate_config(data)
    return data

def validate_config(data):
    if not isinstance(data, dict):
        raise ValueError("Configuration must be a JSON/YAML object.")
    for key in ("rules", "coupons", "gst_slabs"):
        if not isinstance(data.get(key), list):
            raise ValueError(f"'{key}' must be a list.")
    seen = set()
    for rule in data["rules"]:
        if not isinstance(rule, dict) or not rule.get("id"):
            raise ValueError("Every rule must be an object with an id.")
        if rule["id"] in seen:
            raise ValueError(f"Duplicate rule id: {rule['id']}")
        seen.add(rule["id"])
        if rule.get("type") != "discount":
            raise ValueError(f"Unsupported rule type: {rule.get('type')}")
        if rule.get("discount_type") not in {"percentage", "fixed"}:
            raise ValueError("Discount type must be percentage or fixed.")
        value = float(rule.get("value", -1))
        if value < 0:
            raise ValueError("Discount value cannot be negative.")
        if rule.get("discount_type") == "percentage" and value > 100:
            raise ValueError("Percentage discount cannot exceed 100.")
    coupon_codes = set()
    for coupon in data["coupons"]:
        code = str(coupon.get("code", "")).strip().upper()
        if not code or code in coupon_codes:
            raise ValueError("Coupon codes must be present and unique.")
        coupon_codes.add(code)
        if coupon.get("type") not in {"percentage", "fixed"}:
            raise ValueError("Coupon type must be percentage or fixed.")
        value = float(coupon.get("value", -1))
        if value < 0:
            raise ValueError("Coupon value cannot be negative.")
        if coupon.get("type") == "percentage" and value > 100:
            raise ValueError("Percentage coupon cannot exceed 100.")
    for slab in data["gst_slabs"]:
        rate = float(slab.get("rate", -1))
        if not 0 <= rate <= 100:
            raise ValueError("GST rate must be between 0 and 100.")
    return True

def save_config(data, path=None):
    validate_config(data)
    config_path = Path(path or DEFAULT_CONFIG_PATH)
    config_path.parent.mkdir(parents=True, exist_ok=True)
    temp = config_path.with_suffix(config_path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(config_path)
