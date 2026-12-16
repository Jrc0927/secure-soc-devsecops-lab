"""Validate synthetic JSONL, correlate events, atomically publish SQLite and evidence."""
import argparse
from collections import defaultdict, deque
from datetime import datetime, timezone
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import sqlite3
import tempfile

ROOT=Path(__file__).resolve().parents[1]
NETWORKS=tuple(ipaddress.ip_network(n) for n in ("192.0.2.0/24","198.51.100.0/24","203.0.113.0/24"))
WINDOW=300
THRESHOLD=5
FOLLOWUP=600

def load_events(path):
    rows=[]
    seen=set()
    for i,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        try:
            r=json.loads(line)
            if r["lab"]!="soc-devsecops" or r["synthetic"] is not True:
                raise ValueError("not lab telemetry")
            eid=r["event_id"]
            if not re.fullmatch(r"E[0-9]{3,8}",eid) or eid in seen:
                raise ValueError("invalid or duplicate event ID")
            ip=ipaddress.ip_address(r["source_ip"])
            if not any(ip in n for n in NETWORKS):
                raise ValueError("source must be a documentation IP")
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}",r["user"]):
                raise ValueError("invalid synthetic user")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",r["timestamp"]):
                raise ValueError("expected UTC seconds")
            ts=datetime.strptime(r["timestamp"],"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if (r["event_type"],r["outcome"]) not in {("login","failure"),("login","success"),("input_validation","rejected")}:
                raise ValueError("unknown event/outcome combination")
            seen.add(eid)
            rows.append({k:r[k] for k in ("event_id","timestamp","source_ip","user","event_type","outcome")} | {"epoch":int(ts.timestamp())})
        except (ValueError,KeyError,TypeError,AttributeError) as exc:
            raise ValueError(f"Invalid event on line {i}: {exc}") from exc
    if not rows:
        raise ValueError("No events found")
    return sorted(rows,key=lambda r:(r["epoch"],r["event_id"]))

def detect(rows):
    windows=defaultdict(deque)
    last_burst={}
    last_alert={}
    findings=[]
    def emit(rule,severity,row,ids,description):
        findings.append(dict(finding_id=f"F{len(findings)+1:03}",rule=rule,severity=severity,timestamp=row["timestamp"],source_ip=row["source_ip"],evidence_ids=ids,description=description))
    for row in rows:
        ip,t=row["source_ip"],row["epoch"]
        q=windows[ip]
        while q and q[0]["epoch"]<t-WINDOW:
            q.popleft()
        if (row["event_type"],row["outcome"])==("login","failure"):
            q.append(row)
            if len(q)>=THRESHOLD:
                # Suppress duplicate burst alerts for 5 minutes, but retain latest threshold evidence.
                ids=[e["event_id"] for e in q]
                last_burst[ip]=(t,ids)
                if ip not in last_alert or t-last_alert[ip]>WINDOW:
                    emit("AUTH_BURST","medium",row,ids,"Five or more failures from one source in five minutes.")
                    last_alert[ip]=t
        elif (row["event_type"],row["outcome"])==("login","success") and ip in last_burst:
            when,ids=last_burst[ip]
            if t-when<=FOLLOWUP:
                emit("SUCCESS_AFTER_BURST","high",row,ids+[row["event_id"]],"Success following repeated failures; investigate, do not assume compromise.")
                del last_burst[ip]
        elif row["event_type"]=="input_validation":
            emit("INPUT_REJECTED","medium",row,[row["event_id"]],"Synthetic rejected input; no injection or exploitation demonstrated.")
    return findings

def write_database(rows,findings,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        temp=Path(tmp.name)
    try:
        with sqlite3.connect(temp) as db:
            db.executescript((ROOT/"sql/schema.sql").read_text())
            db.executemany("INSERT INTO events VALUES (:event_id,:timestamp,:epoch,:source_ip,:user,:event_type,:outcome)",rows)
            db.executemany("INSERT INTO findings VALUES (:finding_id,:rule,:severity,:timestamp,:source_ip,:evidence_ids,:description)",[f|{"evidence_ids":json.dumps(f["evidence_ids"])} for f in findings])
        db.close()
        temp.replace(path)
        # Synthetic-only database; readable by unprivileged container user.
        path.chmod(0o644)
    finally:
        temp.unlink(missing_ok=True)

def investigate(source, db, out):
    rows=load_events(source)
    findings=detect(rows)
    write_database(rows,findings,db)
    out.parent.mkdir(parents=True,exist_ok=True)
    report={"synthetic":True,"input_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"event_count":len(rows),"findings":findings}
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"logs/synthetic.jsonl")
    p.add_argument("--db",type=Path,default=ROOT/"evidence/incident.db")
    p.add_argument("--output",type=Path,default=ROOT/"evidence/findings.json")
    args=p.parse_args()
    r=investigate(args.input,args.db,args.output)
    print(f"{r['event_count']} events; {len(r['findings'])} findings")
    for f in r["findings"]:
        print(f"{f['finding_id']} {f['severity'].upper()} {f['rule']} {f['source_ip']}: {', '.join(f['evidence_ids'])}")

if __name__=="__main__":
    main()
