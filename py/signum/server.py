from flask import Flask, jsonify, render_template_string, request
import uuid, time, datetime, json
from pathlib import Path
app = Flask(__name__)
sessions = {}
LOG_FILE = Path("/tmp/kali365_sim_log.jsonl")

def log_event(event_type, data):
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps({"timestamp": datetime.datetime.now().isoformat(), "event": event_type, "data": data}) + "\n")

@app.route("/preview/<token>")
def preview(token):
    log_event("preview_clicked", {"token": token, "ip": request.remote_addr})
    return f'<html><body><h2>Secure Document Viewer</h2><a href="/verify/{token}">Open Document</a></body></html>'

@app.route("/verify/<token>")
def verify(token):
    log_event("verification_passed", {"token": token})
    return f'<html><body><p>Checking browser...</p><script>setTimeout(function() {{ window.location.href = "/landing/{token}"; }}, 1500);</script></body></html>'

@app.route("/landing/<token>")
def landing(token):
    sid = str(uuid.uuid4())[:8]
    code = str(uuid.uuid4()).replace("-", "")[:9].upper()
    sessions[sid] = {"code": code, "status": "pending", "created": time.time()}
    log_event("landing_page_loaded", {"session_id": sid, "code": code})
    return render_template_string("""
    <html><body style="font-family:Arial; text-align:center;">
      <h2>Microsoft Secure Document</h2>
      <div style="background:#f3f3f3; padding:20px;"><h1>{{ code }}</h1></div>
      <a href="/mock-microsoft?session={{ sid }}" target="_blank">Open Microsoft Sign-in</a>
      <p id="status" style="color:orange;">Waiting...</p>
      <script>
      navigator.clipboard.writeText("{{ code }}");
      setInterval(async () => {
          const res = await fetch("/api/status/{{ sid }}");
          const data = await res.json();
          if (data.status === "captured") { document.getElementById("status").innerText = "Captured!"; }
      }, 3000);
      </script>
    </body></html>""", code=code, sid=sid)

@app.route("/api/status/<sid>")
def status(sid):
    return jsonify(sessions.get(sid, {"status": "unknown"}))

@app.route("/mock-microsoft")
def mock_microsoft():
    sid = request.args.get("session")
    if sid in sessions:
        sessions[sid]["status"] = "captured"
        log_event("token_captured_simulation", {"session_id": sid})
        return '<h2 style="color:red; text-align:center;">SIMULATION ONLY - TOKEN CAPTURED</h2>'
    return "<h2>Invalid session.</h2>"

def start_server(): app.run(host="127.0.0.1", port=8080, debug=False, use_reloader=False)

