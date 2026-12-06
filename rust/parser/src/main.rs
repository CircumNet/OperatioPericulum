use anyhow::{anyhow, Result};
use regex::Regex;
use serde_json::{json, Value};
use std::io::{self, Read};

fn extract_iocs(text: &str) -> Value {
    let re_ip = Regex::new(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b").unwrap();
    let re_domain = Regex::new(r"\b(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b").unwrap();
    let re_hash = Regex::new(r"\b[a-fA-F0-9]{64}\b").unwrap();

    let mut ips: Vec<String> = re_ip.find_iter(text).map(|m| m.as_str().to_string()).collect();
    let mut domains: Vec<String> = re_domain.find_iter(text).map(|m| m.as_str().to_string()).collect();
    let mut hashes: Vec<String> = re_hash.find_iter(text).map(|m| m.as_str().to_string()).collect();

    ips.sort(); ips.dedup();
    domains.sort(); domains.dedup();
    hashes.sort(); hashes.dedup();

    json!({ "ips": ips, "domains": domains, "hashes": hashes })
}

fn hunt_impacket(logs: &Value) -> Vec<Value> {
    let mut findings = Vec::new();
    let re_wmiexec = Regex::new(r"(?i)WmiPrvSE\.exe.*cmd\.exe.*ADMIN\$").unwrap();
    let re_psexec = Regex::new(r"(?i)PSEXESVC\.exe").unwrap();
    let re_secretsdump = Regex::new(r"(?i)svchost\.exe.*System32.*[A-Za-z0-9]{8}\.tmp").unwrap();

    if let Some(events) = logs.as_array() {
        for event in events {
            let cmdline = event.get("CommandLine").and_then(|v| v.as_str()).unwrap_or("");
            let image = event.get("Image").and_then(|v| v.as_str()).unwrap_or("");
            let user = event.get("User").and_then(|v| v.as_str()).unwrap_or("Unknown");
            let host = event.get("Computer").and_then(|v| v.as_str()).unwrap_or("Unknown");
            let full_text = format!("{} {}", image, cmdline);

            if re_wmiexec.is_match(&full_text) {
                findings.push(json!({"rule": "IMPACKET_WMIEXEC", "severity": "critical", "description": format!("Impacket wmiexec on {} by {}", host, user), "evidence": full_text}));
            } else if re_psexec.is_match(&full_text) {
                findings.push(json!({"rule": "IMPACKET_PSEXEC", "severity": "critical", "description": format!("Impacket psexec on {} by {}", host, user), "evidence": full_text}));
            } else if re_secretsdump.is_match(&full_text) {
                findings.push(json!({"rule": "IMPACKET_SECRETSDUMP", "severity": "critical", "description": format!("Impacket secretsdump on {} by {}", host, user), "evidence": full_text}));
            }
        }
    }
    findings
}

fn main() -> Result<()> {
    let mut buf = String::new();
    io::stdin().read_to_string(&mut buf)?;
    if buf.trim().is_empty() { return Err(anyhow!("no input on stdin")); }

    if let Ok(v) = serde_json::from_str::<Value>(&buf) {
        if v.is_array() && buf.contains("CommandLine") {
            let findings = hunt_impacket(&v);
            println!("{}", json!({"ok": true, "mode": "ad-logs", "findings": findings, "bytes": buf.len()}));
        } else {
            println!("{}", json!({"ok": true, "mode": "json", "kind": "object", "bytes": buf.len()}));
        }
    } else {
        let iocs = extract_iocs(&buf);
        println!("{}", json!({"ok": true, "mode": "text", "kind": "IOC Extraction", "iocs": iocs, "bytes": buf.len()}));
    }
    Ok(())
}
