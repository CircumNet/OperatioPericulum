import json
from pathlib import Path
def run_stage2():
    stage1_log = Path("/tmp/kali365_sim_log.jsonl")
    stage2_out = Path("/tmp/kali365_ual_export.json")
    if not stage1_log.exists(): print("[-] Stage 1 log not found."); return
    ual_logs = []
    with open(stage1_log, "r") as f:
        for line in f:
            event = json.loads(line)
            if event["event"] == "token_captured_simulation":
                ual_logs.append({"event": "UserLoggedIn", "userPrincipalName": "victim@corp.com", "authenticationProtocol": "deviceCode"})
                ual_logs.append({"event": "TokenIssued", "userAgent": "kali365-live/1.0.0"})
                ual_logs.append({"operation": "New-InboxRule", "userId": "victim@corp.com", "parameters": "DeleteMessage: True"})
    stage2_out.write_text(json.dumps(ual_logs, indent=2))
    print(f"[+] Exported to {stage2_out}")
