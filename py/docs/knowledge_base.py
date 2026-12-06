import json, sqlite3, pathlib

DB = pathlib.Path(__file__).resolve().parents[2] / "data/db/knowledge.sqlite"

def _conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS findings (
        id TEXT PRIMARY KEY, type TEXT, title TEXT, description TEXT,
        severity TEXT, mitre TEXT, evidence TEXT, tags TEXT, timestamp TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS docs (
        id TEXT PRIMARY KEY, title TEXT, content TEXT, tags TEXT, timestamp TEXT)""")
    return con

def save_finding(f):
    d = f.to_dict()
    with _conn() as con:
        con.execute("INSERT OR REPLACE INTO findings VALUES (?,?,?,?,?,?,?,?,?)",
            (d["id"], d["type"], d["title"], d["description"], d["severity"],
             d["mitre"], json.dumps(d["evidence"]), json.dumps(d["tags"]), d["timestamp"]))

def list_findings():
    with _conn() as con:
        rows = con.execute("SELECT * FROM findings ORDER BY timestamp DESC").fetchall()
    cols = ["id","type","title","description","severity","mitre","evidence","tags","timestamp"]
    return [dict(zip(cols, r)) for r in rows]

def save_doc(doc_id, title, content, tags=None):
    import datetime
    with _conn() as con:
        con.execute("INSERT OR REPLACE INTO docs VALUES (?,?,?,?,?)",
            (doc_id, title, content, json.dumps(tags or []),
             datetime.datetime.utcnow().isoformat()))

def list_docs():
    with _conn() as con:
        rows = con.execute("SELECT * FROM docs").fetchall()
    return [dict(zip(["id","title","content","tags","timestamp"], r)) for r in rows]
