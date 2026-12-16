"""Generate deterministic, fictional telemetry; never contacts any network."""
import argparse
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

ROOT = Path(__file__).resolve().parents[1]
BASE = datetime(2026, 12, 1, 18, 0, tzinfo=timezone.utc)

def generate():
    rows = []
    def add(seconds, source, user, kind, outcome):
        rows.append(dict(event_id=f"E{len(rows)+1:03}", timestamp=(BASE+timedelta(seconds=seconds)).isoformat(timespec="seconds").replace("+00:00","Z"), lab="soc-devsecops", synthetic=True, source_ip=source, user=user, event_type=kind, outcome=outcome))
    add(0,"192.0.2.10","learner","login","success")
    add(30,"192.0.2.10","learner","login","failure")
    add(45,"192.0.2.10","learner","login","success")
    for i in range(7):
        add(60+i*30,"198.51.100.23","demo-admin","login","failure")
    add(250,"203.0.113.8","reader","login","failure")
    add(270,"198.51.100.23","demo-admin","login","success")
    add(280,"198.51.100.23","demo-admin","input_validation","rejected")
    add(300,"203.0.113.8","reader","login","success")
    add(720,"198.51.100.23","demo-admin","login","failure")
    return sorted(rows, key=lambda r:(r["timestamp"],r["event_id"]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=ROOT/"logs/synthetic.jsonl")
    args=p.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in generate()),encoding="utf-8")
    print(f"Generated {len(generate())} synthetic events: {args.output}")

if __name__=="__main__":
    main()
