from app.discount_engine import apply_discounts

def test_lower_number_priority_first():
    rules = [{"id":"later","priority":2,"discount_type":"fixed","value":10},
             {"id":"first","priority":1,"discount_type":"fixed","value":20}]
    _, applied, _ = apply_discounts(1000000, rules)
    assert [x["id"] for x in applied] == ["first", "later"]

def test_disabled_rule_not_applied():
    remaining, applied, _ = apply_discounts(10000, [{"id":"x","priority":1,"enabled":False,"discount_type":"fixed","value":10}])
    assert remaining == 10000 and not applied

def test_exclusive_group_winner():
    rules = [{"id":"first","priority":1,"discount_type":"fixed","value":100,"exclusive_group":"tier"},
             {"id":"second","priority":2,"discount_type":"fixed","value":200,"exclusive_group":"tier"}]
    remaining, applied, skipped = apply_discounts(1000000, rules)
    assert remaining == 990000 and [x["id"] for x in applied] == ["first"]
    assert skipped[0]["id"] == "second"

def test_unrelated_rules_stack():
    rules = [{"id":"a","priority":1,"discount_type":"fixed","value":100},
             {"id":"b","priority":2,"discount_type":"fixed","value":200}]
    remaining, applied, _ = apply_discounts(1000000, rules)
    assert remaining == 970000 and len(applied) == 2
