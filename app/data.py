"""Read-only, parameterized repository for the dashboard."""
from contextlib import closing
from pathlib import Path
import sqlite3
import ipaddress

def valid_source(source):
    if not source:
        return True
    try:
        return str(ipaddress.ip_address(source))==source
    except ValueError:
        return False

def dashboard(db_path,source=""):
    if not valid_source(source):
        raise ValueError("Enter a valid IP address")
    with closing(sqlite3.connect(Path(db_path).resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory=sqlite3.Row
        total=db.execute("SELECT count(*) FROM events").fetchone()[0]
        high=db.execute("SELECT count(*) FROM findings WHERE severity='high'").fetchone()[0]
        findings=[dict(r) for r in db.execute("SELECT * FROM findings ORDER BY finding_id")]
        events=[dict(r) for r in db.execute("SELECT event_id,timestamp,source_ip,user,event_type,outcome FROM events WHERE (?='' OR source_ip=?) ORDER BY epoch,event_id LIMIT 200",(source,source))]
    return dict(total=total,high=high,findings=findings,events=events)
