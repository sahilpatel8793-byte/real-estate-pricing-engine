"""Orchestrates configured discounts, coupon, and GST calculations."""
from .money import rupees_to_paise, paise_to_rupees
from .discount_engine import apply_discounts
from .coupon_engine import apply_coupon
from .gst_calculator import calculate_gst
from .rule_manager import load_config

def calculate_price(property_price, category, coupon_code=None, config=None):
    config = config or load_config()
    original = rupees_to_paise(property_price)
    if original <= 0:
        raise ValueError("Property price must be greater than zero.")
    discount_rules = [r for r in config["rules"] if r.get("type") == "discount"]
    after_discounts, discounts, skipped = apply_discounts(original, discount_rules)
    after_coupon, coupon = apply_coupon(after_discounts, coupon_code, config["coupons"])
    gst_paise, gst_rate = calculate_gst(after_coupon, category, config["gst_slabs"])
    final = after_coupon + gst_paise
    return {
        "currency": config.get("currency", "INR"),
        "original_price": paise_to_rupees(original),
        "discounts": discounts,
        "skipped_rules": skipped,
        "discount_total": paise_to_rupees(original - after_discounts),
        "coupon": coupon,
        "coupon_discount": paise_to_rupees(after_discounts - after_coupon),
        "taxable_amount": paise_to_rupees(after_coupon),
        "gst_rate": gst_rate,
        "gst_amount": paise_to_rupees(gst_paise),
        "final_price": paise_to_rupees(final),
        "final_price_paise": final
    }
