"""Discount evaluation with deterministic priority and exclusive groups."""
from .money import percentage_of, rupees_to_paise

def apply_discounts(amount_paise, rules):
    current = amount_paise
    applied = []
    skipped = []
    used_exclusive_groups = set()
    eligible = sorted(
        (r for r in rules if r.get("enabled", True)),
        key=lambda r: (int(r.get("priority", 100)), str(r.get("id", "")))
    )
    for rule in eligible:
        group = rule.get("exclusive_group")
        if group and group in used_exclusive_groups:
            skipped.append({"id": rule.get("id"), "reason": "exclusive_group_already_used"})
            continue
        kind = rule.get("discount_type")
        value = rule.get("value", 0)
        if kind == "percentage":
            discount = percentage_of(current, value)
        elif kind == "fixed":
            discount = min(rupees_to_paise(value), current)
        else:
            raise ValueError(f"Unsupported discount type: {kind}")
        discount = min(discount, current)
        current -= discount
        if discount > 0:
            applied.append({
                "id": rule.get("id"),
                "name": rule.get("name", rule.get("id")),
                "discount_paise": discount,
                "discount_rupees": f"{discount / 100:.2f}",
                "priority": int(rule.get("priority", 100))
            })
            if group:
                used_exclusive_groups.add(group)
    return current, applied, skipped
