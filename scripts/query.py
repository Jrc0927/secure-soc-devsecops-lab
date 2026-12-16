"""Execute the included trusted SQL investigation statements read-only."""
from pathlib import Path
from contextlib import closing
import sqlite3
ROOT=Path(__file__).resolve().parents[1]

def run(db_path=None):
    path=(db_path or ROOT/"evidence/incident.db").resolve()
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        script=(ROOT/"sql/investigate.sql").read_text()
        query=""
        for line in script.splitlines(keepends=True):
            query+=line
            if not sqlite3.complete_statement(query): continue
            cursor=db.execute(query)
            query=""
            print("\n"+" | ".join(c[0] for c in cursor.description))
            for r in cursor: print(" | ".join(str(x) for x in r))

if __name__=="__main__":
    run()
