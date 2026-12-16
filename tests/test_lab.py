import importlib.util
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from scripts.generate import generate
from scripts.investigate import investigate, load_events, detect
from app.data import dashboard
from contextlib import closing

class InvestigationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.log=self.root/"events.jsonl"
        self.db=self.root/"incident.db"
        self.out=self.root/"findings.json"
        self.rows=generate()
        self.write()
    def write(self):
        self.log.write_text("".join(json.dumps(r)+"\n" for r in self.rows))
    def run_lab(self):
        return investigate(self.log,self.db,self.out)
    def test_expected_findings(self):
        r=self.run_lab()
        self.assertEqual(r["event_count"],15)
        self.assertEqual([f["rule"] for f in r["findings"]],["AUTH_BURST","SUCCESS_AFTER_BURST","INPUT_REJECTED"])
        self.assertEqual(r["findings"][0]["evidence_ids"],["E004","E005","E006","E007","E008"])
        self.assertIn("E012",r["findings"][1]["evidence_ids"])
        self.assertTrue(all(f["source_ip"]=="198.51.100.23" for f in r["findings"]))
    def test_rerun_idempotent(self):
        first=self.run_lab()
        self.assertEqual(first,self.run_lab())
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone()[0],15)
    def test_unsorted_input(self):
        first=detect(load_events(self.log))
        self.rows.reverse(); self.write()
        self.assertEqual(first,detect(load_events(self.log)))
    def test_duplicate_rejected(self):
        self.rows.append(self.rows[0]); self.write()
        with self.assertRaises(ValueError): self.run_lab()
    def test_nonfictional_source_rejected(self):
        self.rows[0]["source_ip"]="127.0.0.1"; self.write()
        with self.assertRaises(ValueError): self.run_lab()
    def test_malformed_json_rejected(self):
        self.log.write_text("not json")
        with self.assertRaises(ValueError): self.run_lab()
    def test_invalid_timestamp(self):
        self.rows[0]["timestamp"]="2026-01-01"; self.write()
        with self.assertRaises(ValueError): self.run_lab()
    def test_expired_burst(self):
        rows=load_events(self.log)
        failures=[r for r in rows if r["event_id"] in ("E004","E005","E006","E007","E008")]
        failures[-1]["epoch"]+=301
        self.assertEqual(detect(failures),[])
    def test_inclusive_window(self):
        rows=load_events(self.log)
        failures=[r for r in rows if r["event_id"] in ("E004","E005","E006","E007","E008")]
        failures[-1]["epoch"]=failures[0]["epoch"]+300
        self.assertEqual(len(detect(failures)),1)
    def test_followup_expires(self):
        rows=load_events(self.log)
        failures=[r for r in rows if r["event_id"] in ("E004","E005","E006","E007","E008","E012")]
        failures[-1]["epoch"]=failures[-2]["epoch"]+601
        self.assertEqual([f["rule"] for f in detect(failures)],["AUTH_BURST"])
    def test_dashboard_filter(self):
        self.run_lab()
        d=dashboard(self.db,"198.51.100.23")
        self.assertEqual(len(d["events"]),10)
        self.assertEqual(d["total"],15)
        self.assertEqual(d["high"],1)
    def test_invalid_filter_rejected(self):
        self.run_lab()
        with self.assertRaises(ValueError): dashboard(self.db,"not-an-ip")
        self.assertEqual(dashboard(self.db)["total"],15)
    def test_database_missing_not_created(self):
        with self.assertRaises(sqlite3.OperationalError): dashboard(self.db)
        self.assertFalse(self.db.exists())

@unittest.skipUnless(importlib.util.find_spec("flask"),"Flask dependency unavailable")
class FlaskTests(unittest.TestCase):
    def setUp(self):
        from app.web import create_app
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        log=root/"logs.jsonl"
        log.write_text("".join(json.dumps(r)+"\n" for r in generate()))
        db=root/"db.sqlite"
        investigate(log,db,root/"f.json")
        self.app=create_app(db)
        self.client=self.app.test_client()
    def test_page(self):
        r=self.client.get("/")
        self.assertEqual(r.status_code,200)
        self.assertIn(b"SUCCESS_AFTER_BURST",r.data)
        self.assertIn(b"TRAINING LAB",r.data)
    def test_filter(self):
        r=self.client.get("/?source=198.51.100.23")
        self.assertIn(b"10 displayed events",r.data)
        self.assertNotIn(b"192.0.2.10",r.data)
    def test_input_validation(self):
        self.assertEqual(self.client.get("/",query_string={"source":"not-an-ip"}).status_code,400)
    def test_headers(self):
        r=self.client.get("/")
        self.assertEqual(r.headers["X-Content-Type-Options"],"nosniff")
        self.assertIn("frame-ancestors 'none'",r.headers["Content-Security-Policy"])
        self.assertEqual(r.headers["Cache-Control"],"no-store")
    def test_health_and_no_writes(self):
        self.assertEqual(self.client.get("/health").json,{"status":"ok"})
        self.assertEqual(self.client.post("/").status_code,405)
    def test_missing_db(self):
        self.app.config["DATABASE"]=Path(self.tmp.name)/"missing.db"
        self.assertEqual(self.client.get("/health").status_code,503)
        self.assertEqual(self.client.get("/").status_code,503)

if __name__=="__main__":
    unittest.main()
