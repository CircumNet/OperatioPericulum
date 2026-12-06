import threading, time, json
from pathlib import Path
from server import start_server

def run_stage1(template="payment"):
    out = Path("/tmp/kali365_sim"); out.mkdir(parents=True, exist_ok=True)
    log_file = Path("/tmp/kali365_sim_log.jsonl")
    if log_file.exists(): log_file.unlink()
    (out / "lure.html").write_text(f"<html><body><h2>Payment Advice</h2><a href='http://127.0.0.1:8080/preview/demo123'>VIEW SECURE DOCUMENT</a></body></html>")
    print(f"[+] Lure saved to {out}/lure.html")
    print("[*] Starting Kali365 Server on http://127.0.0.1:8080 ...")
    threading.Thread(target=start_server, daemon=True).start()
    time.sleep(1)
    print("[*] Open the lure in your browser and click the link. Press Ctrl+C to stop.")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: print(f"\n[+] Logs saved to {log_file}")
