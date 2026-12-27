"""Retention service. Purging should be run only by an authorized scheduled job."""
from .database import purge_eligible_records

def purge_expired_records(db_path=None, now=None):
    return purge_eligible_records(db_path=db_path, now=now)
