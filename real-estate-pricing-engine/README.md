# Config-Driven Pricing Engine — Real Estate

A Python/FastAPI demo that calculates property prices using JSON-configured stacked discounts, coupons and GST slabs. Money is represented internally as integer paise to avoid floating-point errors.

## Requirements
- Python 3.10+
- pip

## Setup (Windows)
```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run
From the project root:
```bat
uvicorn app.main:app --reload
```
Open http://127.0.0.dir
1:8000 for the calculator and http://127.0.0.1:8000/docs for interactive API documentation.

## Test
```bat
pytest -v
```

## Configure pricing
Edit `config/pricing_rules.json`. Add or change `rules`, `coupons`, and `gst_slabs`. Restart the server (or call the calculation endpoint again; configuration is loaded per request).

Example categories are demo values only. Verify all real-estate tax treatment and rates before production use.

## API
- `GET /health` — health check
- `POST /calculate` — calculate and save a pricing record
- `GET /rules` — list configured discount rules
- `POST /rules` — add a discount rule
- `GET /coupons` — list coupons
- `GET /records/{id}` — read an active record
- `GET /records/{id}?include_deleted=true` — read a soft-deleted record
- `DELETE /records/{id}` — soft-delete a record
- `POST /restore/{id}` — restore a soft-deleted record

Example calculation request:
```json
{
  "property_name": "Sunrise Apartment",
  "property_price": "5000000.00",
  "category": "category_1",
  "coupon_code": "WELCOME10"
}
```

## Data retention
Records are soft-deleted and retained for at least seven years. The purge helper is not exposed as a public API. Production purging must be a protected scheduled operation with backups and audit controls.

## Project structure
- `app/` — pricing logic, API, database and retention
- `config/` — editable pricing rules
- `frontend/` — calculator interface
- `tests/` — automated tests
- `docs/design.md` — design note

## Disclaimer
This is an educational starter implementation. Sample GST rates are illustrative and are not a determination of tax liability.
