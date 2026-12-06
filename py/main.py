#!/usr/bin/env python3
import argparse, json, subprocess, sys, datetime, hashlib, requests
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
GO_BIN = ROOT / "go/scanner/scanner"
RUST_BIN = ROOT / "rust/parser/parser"
DB_DIR = ROOT / "data/db"
EXPORT_DIR = ROOT / "data/exports"
DB_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "py"))
sys.path.insert(0, str(ROOT / "py/signum"))
from auditor import audit_wallet
from stage1 import run_stage1
from stage2 import run_stage2

import sqlite3
DB_FILE = DB_DIR / "knowledge.sqlite"

def get_db():
    con = sqlite3.connect(DB_FILE)
    con.execute("CREATE TABLE IF NOT EXISTS findings (id TEXT PRIMARY KEY, type TEXT, title TEXT, description TEXT, severity TEXT, evidence TEXT, timestamp TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS docs (id TEXT PRIMARY KEY, title TEXT, content TEXT, timestamp TEXT)")
    return con

def save_finding(f_type, title, desc, severity, evidence):
    f_id = str(hashlib.sha1(title.encode()).hexdigest())[:8]
    now = datetime.datetime.now().isoformat()
    with get_db() as con:
        con.execute("INSERT OR REPLACE INTO findings VALUES (?,?,?,?,?,?,?)", (f_id, f_type, title, desc, severity, json.dumps(evidence), now))
    print(f"[+] Stored finding: {title} ({f_id})")

def cmd_scan(args):
    if not GO_BIN.exists(): sys.exit("Missing Go binary.")
    start, _, end = args.ports.partition("-"); start = int(start); end = int(end) if end else start
    out = subprocess.run([str(GO_BIN), "-host", args.host, "-start", str(start), "-end", str(end), "-format", "json"], capture_output=True, text=True)
    data = json.loads(out.stdout)
    for r in data.get("open", []):
        save_finding("offensive", f"Open port {r['port']} on {args.host}", f"Service: {r.get('service','')}", "medium", r)
    print(f"[+] Scan complete. {len(data.get('open',[]))} ports.")

def cmd_parse(args):
    if not RUST_BIN.exists(): sys.exit("Missing Rust binary.")
    payload = Path(args.file).read_bytes()
    out = subprocess.run([str(RUST_BIN)], input=payload, capture_output=True)
    result = json.loads(out.stdout)
    
    if result.get("mode") == "json":
        save_finding("defensive", f"Parsed {args.file}", result.get("kind", ""), "info", result)
    elif result.get("mode") == "text":
        iocs = result.get("iocs", {})
        save_finding("defensive", f"Threat Intel from {args.file}", f"{len(iocs.get('ips',[]))} IPs, {len(iocs.get('domains',[]))} Domains", "high", iocs)
        print(json.dumps(iocs, indent=2))
    elif result.get("mode") == "ad-logs":
        for f in result.get("findings", []):
            print(f"  -> [{f['severity'].upper()}] {f['description']}")
            save_finding("defensive", f["description"], f"Rule: {f['rule']}", f["severity"], f["evidence"])

def cmd_wallet_audit(args):
    findings = audit_wallet(args.address)
    for f in findings:
        save_finding("offensive", f["description"], f"Type: {f['type']}", f["risk"].lower(), f)

def cmd_plugin(args):
    node_script = ROOT / "js/plugin.js"
    cmd = ["node", str(node_script)] + args.plugin_args
    stdin_data = None
    if args.file:
        stdin_data = Path(args.file).read_text()
        cmd.append("--file")
    out = subprocess.run(cmd, input=stdin_data, capture_output=True, text=True)
    print(out.stdout)
    try:
        res = json.loads(out.stdout)
        if res.get("status") == "alert":
            for f in res.get("findings", []):
                save_finding("defensive", f["description"], f"Rule: {f['rule']}", f["severity"], f)
    except: pass

def cmd_signum(args):
    if args.stage == 1: run_stage1()
    elif args.stage == 2: run_stage2()

def cmd_report(args):
    out_file = Path(args.out)
    with get_db() as con:
        rows = con.execute("SELECT id, type, title, severity, timestamp FROM findings ORDER BY timestamp DESC").fetchall()
    rows_html = "".join(f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td></tr>" for r in rows)
    out_file.write_text(f"<html><body><h1>Report</h1><table border='1'><tr><th>ID</th><th>Type</th><th>Title</th><th>Severity</th><th>Time</th></tr>{rows_html}</table></body></html>")
    print(f"[+] Report saved to {out_file}")

def cmd_doc(args):
    if args.doc_cmd == "add":
        doc_id = str(hashlib.sha1(args.title.encode()).hexdigest())[:8]
        with get_db() as con:
            con.execute("INSERT OR REPLACE INTO docs VALUES (?,?,?,?)", (doc_id, args.title, Path(args.content_file).read_text(), datetime.datetime.now().isoformat()))
        print(f"[+] Saved doc {doc_id}")
    elif args.doc_cmd == "list":
        with get_db() as con:
            for r in con.execute("SELECT id, title FROM docs").fetchall(): print(f"{r[0]}  {r[1]}")

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    
    p_scan = sub.add_parser("scan"); p_scan.add_argument("host"); p_scan.add_argument("--ports", default="1-1024"); p_scan.set_defaults(func=cmd_scan)
    p_parse = sub.add_parser("parse"); p_parse.add_argument("file"); p_parse.set_defaults(func=cmd_parse)
    p_wallet = sub.add_parser("wallet-audit"); p_wallet.add_argument("address"); p_wallet.set_defaults(func=cmd_wallet_audit)
    p_plugin = sub.add_parser("plugin"); p_plugin.add_argument("plugin_args", nargs="+"); p_plugin.add_argument("--file"); p_plugin.set_defaults(func=cmd_plugin)
    p_signum = sub.add_parser("signum"); p_signum.add_argument("--stage", type=int, default=1); p_signum.set_defaults(func=cmd_signum)
    p_report = sub.add_parser("report"); p_report.add_argument("--out", default=str(EXPORT_DIR / "report.html")); p_report.set_defaults(func=cmd_report)
    
    p_doc = sub.add_parser("doc"); doc_sub = p_doc.add_subparsers(dest="doc_cmd", required=True)
    d_add = doc_sub.add_parser("add"); d_add.add_argument("title"); d_add.add_argument("content_file")
    d_list = doc_sub.add_parser("list")
    p_doc.set_defaults(func=cmd_doc)
    
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
