# Design Note — Config-Driven Pricing Engine

## 1. Goal
Provide a real-estate pricing calculator whose discount, coupon and GST rules are loaded from JSON configuration rather than hard-coded into calculation logic.

## 2. Data model
- **Pricing rule:** id, name, type, priority, enabled, discount_type, value, exclusive_group.
- **Coupon:** code, type, value, enabled, optional expires_on and minimum_purchase.
- **GST slab:** category and rate.
- **Pricing record:** id, property_name, property_price, result_json, created_at, deleted_at, purge_after.
- **Audit log:** record_id, action and action_at.

## 3. Calculation algorithm
1. Convert the input INR amount to integer paise.
2. Load and validate the configuration.
3. Sort enabled discounts by ascending priority, then rule ID for deterministic tie-breaking.
4. Apply each discount to the remaining amount. Fixed discounts are capped at the remaining amount.
5. For exclusive groups, the first applicable rule in priority order wins.
6. Validate and apply an optional coupon after configured discounts.
7. Look up the GST slab by category and calculate GST on the remaining taxable amount.
8. Return a detailed breakdown and final amount.

## 4. Money precision
All internal monetary values are integer paise. Percentages use Decimal and ROUND_HALF_UP. Floating-point arithmetic is not used for money calculations.

## 5. Edge cases
- Reject invalid, negative, non-finite, or zero property prices.
- Reject unknown GST categories and invalid coupons.
- Disabled rules/coupons are ignored or rejected respectively.
- Cap discounts at the remaining amount so totals cannot become negative.
- Validate duplicate IDs/coupon codes and percentage/GST ranges.
- Define coupon stacking as enabled in this version: coupon is applied after configured discounts.

## 6. Retention and deletion
Records are soft-deleted by setting deleted_at. A record remains in SQLite and can be restored. purge_after is set to at least seven years after creation (365 days × 7 plus two leap-day allowance days). The purge service only removes records after purge_after. Production deployments should use a controlled scheduled job, backups, access controls, and legal review.

## 7. Rule priority and exclusivity
Lower numeric priority executes first. Rules sharing a non-empty exclusive_group cannot both apply; the first rule that produces a discount claims the group. Rules with no group can stack.

## 8. Testing
Pytest covers money precision, price calculation, discount stacking and exclusivity, GST, coupons, and seven-year retention / restore behavior.

## 9. Assumptions and production notes
The sample GST rates/categories are illustrative configuration data, not legal tax guidance. Production rules need agency/legal approval. Coupon usage limits, authentication, authorization, concurrent updates, and full audit-log retention should be added before deployment.
