from datetime import datetime, timezone, timedelta
import json
from app.database import init_db, create_record, get_record, soft_delete, restore_record, purge_eligible_records

def setup_db(tmp_path):
    path = tmp_path / "test.db"
    init_db(path)
    return path

def test_soft_delete(tmp_path):
    db = setup_db(tmp_path)
    rid = create_record("Flat", "1000", "{}", db)
    assert soft_delete(rid, db)
    assert get_record(rid, db_path=db) is None
    assert get_record(rid, include_deleted=True, db_path=db)["deleted_at"] is not None

def test_restore_record(tmp_path):
    db = setup_db(tmp_path)
    rid = create_record("Flat", "1000", "{}", db)
    assert soft_delete(rid, db)
    assert restore_record(rid, db)
    assert get_record(rid, db_path=db)["deleted_at"] is None

def test_record_retained_before_seven_years(tmp_path):
    db = setup_db(tmp_path)
    now = datetime(2020, 1, 1, tzinfo=timezone.utc)
    rid = create_record("Flat", "1000", "{}", db, now)
    deleted_at = now + timedelta(days=10)
    soft_delete(rid, db, deleted_at)
    assert purge_eligible_records(db, now + timedelta(days=365 * 6)) == []
    assert get_record(rid, include_deleted=True, db_path=db) is not None

def test_purge_after_retention_period(tmp_path):
    db = setup_db(tmp_path)
    now = datetime(2010, 1, 1, tzinfo=timezone.utc)
    rid = create_record("Flat", "1000", "{}", db, now)
    assert purge_eligible_records(db, now + timedelta(days=365 * 8)) == [rid]
    assert get_record(rid, include_deleted=True, db_path=db) is None
