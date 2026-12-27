from pathlib import Path
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .pricing_engine import calculate_price
from .rule_manager import load_config, save_config
from .database import init_db, create_record, soft_delete, restore_record, get_record

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "pricing_rules.json"
app = FastAPI(title="Real Estate Config-Driven Pricing Engine", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "frontend"), name="static")

@app.on_event("startup")
def startup():
    init_db()

class CalculateRequest(BaseModel):
    property_name: str = Field(min_length=1, max_length=120)
    property_price: str = Field(description="INR amount, e.g. 5000000.00")
    category: str
    coupon_code: str | None = None

class RuleRequest(BaseModel):
    id: str
    name: str
    type: str = "discount"
    priority: int = 100
    enabled: bool = True
    discount_type: str
    value: float = Field(ge=0)
    exclusive_group: str | None = None

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "frontend" / "index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/calculate")
def calculate(request: CalculateRequest):
    try:
        config = load_config(CONFIG_PATH)
        result = calculate_price(request.property_price, request.category, request.coupon_code, config)
        record_id = create_record(request.property_name, request.property_price, json.dumps(result))
        result["record_id"] = record_id
        return result
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/rules")
def get_rules():
    return load_config(CONFIG_PATH)["rules"]

@app.post("/rules")
def add_rule(rule: RuleRequest):
    config = load_config(CONFIG_PATH)
    if any(r["id"] == rule.id for r in config["rules"]):
        raise HTTPException(status_code=409, detail="Rule ID already exists.")
    config["rules"].append(rule.model_dump())
    try:
        save_config(config, CONFIG_PATH)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"message": "Rule added", "rule": rule.model_dump()}

@app.get("/coupons")
def get_coupons():
    return load_config(CONFIG_PATH)["coupons"]

@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    if not soft_delete(record_id):
        raise HTTPException(status_code=404, detail="Record not found or already deleted.")
    return {"message": "Record soft-deleted. It remains retained for seven years."}

@app.post("/restore/{record_id}")
def restore(record_id: int):
    if not restore_record(record_id):
        raise HTTPException(status_code=404, detail="Deleted record not found.")
    return {"message": "Record restored successfully."}

@app.get("/records/{record_id}")
def read_record(record_id: int, include_deleted: bool = False):
    record = get_record(record_id, include_deleted=include_deleted)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found.")
    return record
