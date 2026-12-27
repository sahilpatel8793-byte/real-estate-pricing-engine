"""Small SQLite persistence layer with soft-delete and audit history."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone, timedelta

DATABASE_PATH = Path(__file__).resolve().parent.parent / "pricing.db"

def _connect(db_path=None):
    path = str(db_path or DATABASE_PATH)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=None):
    with _connect(db_path) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS pricing_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_name TEXT NOT NULL,
            property_price TEXT NOT NULL,
            result_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            deleted_at TEXT,
            purge_after TEXT NOT NULL
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            action_at TEXT NOT NULL,
            details TEXT
        )""")

def create_record(property_name, property_price, result_json, db_path=None, now=None):
    now = now or datetime.now(timezone.utc)
    created = now.isoformat()
    purge = (now + timedelta(days=365 * 7 + 2)).isoformat()
    with _connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO pricing_records(property_name, property_price, result_json, created_at, purge_after) VALUES(?,?,?,?,?)",
            (property_name, str(property_price), result_json, created, purge)
        )
        record_id = cur.lastrowid
        conn.execute("INSERT INTO audit_logs(record_id, action, action_at) VALUES(?,?,?)",
                     (record_id, "created", created))
        return record_id

def get_record(record_id, include_deleted=False, db_path=None):
    with _connect(db_path) as conn:
        query = "SELECT * FROM pricing_records WHERE id=?"
        row = conn.execute(query, (record_id,)).fetchone()
        if row is None or (row["deleted_at"] and not include_deleted):
            return None
        return dict(row)

def soft_delete(record_id, db_path=None, now=None):
    stamp = (now or datetime.now(timezone.utc)).isoformat()
    with _connect(db_path) as conn:
        cur = conn.execute(
            "UPDATE pricing_records SET deleted_at=? WHERE id=? AND deleted_at IS NULL",
            (stamp, record_id)
        )
        if cur.rowcount:
            conn.execute("INSERT INTO audit_logs(record_id, action, action_at) VALUES(?,?,?)",
                         (record_id, "soft_deleted", stamp))
        return cur.rowcount == 1

def restore_record(record_id, db_path=None, now=None):
    stamp = (now or datetime.now(timezone.utc)).isoformat()
    with _connect(db_path) as conn:
        cur = conn.execute(
            "UPDATE pricing_records SET deleted_at=NULL WHERE id=? AND deleted_at IS NOT NULL",
            (record_id,)
        )
        if cur.rowcount:
            conn.execute("INSERT INTO audit_logs(record_id, action, action_at) VALUES(?,?,?)",
                         (record_id, "restored", stamp))
        return cur.rowcount == 1

def purge_eligible_records(db_path=None, now=None):
    """Physically purge only records whose seven-year retention window has elapsed."""
    stamp = (now or datetime.now(timezone.utc)).isoformat()
    with _connect(db_path) as conn:
        ids = [r["id"] for r in conn.execute(
            "SELECT id FROM pricing_records WHERE purge_after <= ?", (stamp,)
        ).fetchall()]
        if ids:
            conn.executemany("DELETE FROM pricing_records WHERE id=?", [(i,) for i in ids])
            conn.executemany("DELETE FROM audit_logs WHERE record_id=?", [(i,) for i in ids])
        return ids

def list_audit_logs(record_id, db_path=None):
    with _connect(db_path) as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM audit_logs WHERE record_id=? ORDER BY id", (record_id,)
        ).fetchall()]
