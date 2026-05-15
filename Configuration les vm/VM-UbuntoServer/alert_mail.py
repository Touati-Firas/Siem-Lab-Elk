#!/usr/bin/env python3
"""
alert_mail.py — Elastic Security Alert Notifier
Sends email for every HIGH / CRITICAL alert created in the last N minutes.
Anti-spam : one email per source key per 30 minutes + dedup by alert ID.
"""

import json
import logging
import os
import smtplib
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText

import requests
import urllib3

urllib3.disable_warnings()

# ──────────────────────────────────────────────
#  CONFIGURATION
# ──────────────────────────────────────────────
ES_URL      = "https://atselasticstuck.net:9200/.alerts-security.alerts-*/_search"
ES_USER     = "elastic"
ES_PASS     = "firas123"

EMAIL       = "xxxxxxxx@gmail.com"
APP_PASS    = "XXXX XXXX XXXX XXXX"

BASE_DIR           = "/opt/alert_mail"
LAST_ALERT_FILE    = f"{BASE_DIR}/last_alert_id.txt"
CACHE_FILE         = f"{BASE_DIR}/alert_cache.json"
LOG_FILE           = f"{BASE_DIR}/alert_mail.log"

LOOKBACK_MINUTES   = 2
ALLOWED_SEVERITIES = {"high", "critical"}
SPAM_COOLDOWN_MIN  = 30
# ──────────────────────────────────────────────

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)


# ── Helpers ───────────────────────────────────

def load_json_file(path: str) -> dict:
    if os.path.exists(path):
        try:
            with open(path) as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_json_file(path: str, data: dict) -> None:
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def read_file(path: str) -> str:
    if os.path.exists(path):
        with open(path) as f:
            return f.read().strip()
    return ""

def write_file(path: str, content: str) -> None:
    with open(path, "w") as f:
        f.write(content)

def fmt_ts(raw: str) -> str:
    return raw.replace("T", " ").replace("Z", "") if raw else "N/A"

def get(d: dict, *keys, default="N/A"):
    """Safe nested get: get(alert, 'host', 'name')"""
    for k in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(k, {})
    return d if d not in ({}, None, "") else default


# ── Elasticsearch ─────────────────────────────

def fetch_alerts() -> list:
    since = (datetime.now(timezone.utc) - timedelta(minutes=LOOKBACK_MINUTES)).isoformat()
    query = {
        "size": 10,
        "sort": [{"@timestamp": {"order": "desc"}}],
        "query": {
            "bool": {
                "filter": [
                    {"range":  {"@timestamp":           {"gte": since}}},
                    {"terms":  {"kibana.alert.severity": list(ALLOWED_SEVERITIES)}},
                ]
            }
        },
    }
    try:
        resp = requests.get(ES_URL, auth=(ES_USER, ES_PASS),
                            verify=False, json=query, timeout=10)
        resp.raise_for_status()
        return resp.json().get("hits", {}).get("hits", [])
    except Exception as exc:
        log.error(f"Elasticsearch error: {exc}")
        return []

# ── Email builder — universal ─────────────────

def build_email(alert: dict, alert_id: str) -> tuple[str, str, str]:
    """
    Single universal builder — works for any alert type (suricata, endpoint, etc.).
    Only shows fields that are actually present in the document.a
    Returns (subject, body, cache_key).
    """
    rule_name = alert.get("kibana.alert.rule.name", "N/A")
    severity  = alert.get("kibana.alert.severity",  "N/A").upper()
    risk      = alert.get("kibana.alert.risk_score", "N/A")
    timestamp = fmt_ts(alert.get("@timestamp", ""))
    module    = get(alert, "event", "module", default="")

    icon = "🔴" if severity == "CRITICAL" else "🟠"

    # ── Optional context fields ──
    host      = get(alert, "host",        "name")
    user      = get(alert, "user",        "name")
    src_ip    = get(alert, "source",      "ip")
    dst_ip    = get(alert, "destination", "ip")
    dst_port  = get(alert, "destination", "port")
    protocol  = get(alert, "network",     "protocol")
    process   = get(alert, "process",     "name")
    command   = get(alert, "process",     "command_line")
    action    = get(alert, "event",       "action")
    signature = get(alert, "suricata", "eve", "alert", "signature", default="")
    category  = get(alert, "suricata", "eve", "alert", "category",  default="")
    url       = alert.get("kibana.alert.url", "")

    # cache key: prefer host > src_ip > alert_id
    cache_key = (host   if host   != "N/A"
                 else src_ip if src_ip != "N/A"
                 else alert_id)

    # ── Build body — only include lines with real values ──
    lines = [
        f"{icon} Elastic Security Alert",
        "─" * 50,
        f"Rule       : {rule_name}",
        f"Severity   : {severity}",
        f"Risk Score : {risk}",
        f"Module     : {module or 'N/A'}",
        "",
    ]

    for label, value in [
        ("Host      ", host),
        ("User      ", user),
        ("Source IP ", src_ip),
        ("Dest IP   ", dst_ip),
        ("Dest Port ", dst_port),
        ("Protocol  ", protocol),
        ("Process   ", process),
        ("Command   ", command),
        ("Action    ", action),
        ("Signature ", signature),
        ("Category  ", category),
    ]:
        if value and value != "N/A":
            lines.append(f"{label}: {value}")

    lines += [
        "",
        f"Time       : {timestamp}",
        f"Alert ID   : {alert_id}",
    ]
    if url:
        lines.append(f"Link       : {url}")

    subject = f"{icon} [{severity}] {signature or rule_name}"
    body    = "\n".join(lines)

    return subject, body, cache_key


# ── Email sender ──────────────────────────────

def send_email(subject: str, body: str) -> bool:
    msg            = MIMEText(body)
    msg["Subject"] = subject
    msg["From"]    = EMAIL
    msg["To"]      = EMAIL
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as smtp:
            smtp.starttls()
            smtp.login(EMAIL, APP_PASS)
            smtp.send_message(msg)
        return True
    except Exception as exc:
        log.error(f"SMTP error: {exc}")
        return False

# ── Main ──────────────────────────────────────

def main() -> None:
    hits = fetch_alerts()

    if not hits:
        log.info(f"No new HIGH/CRITICAL alerts in the last {LOOKBACK_MINUTES} min.")
        return

    sent_ids    = set(read_file(LAST_ALERT_FILE).splitlines())
    cache       = load_json_file(CACHE_FILE)
    now         = datetime.utcnow()
    new_sent    = list(sent_ids)
    cache_dirty = False

    for hit in hits:
        alert_id = hit["_id"]
        alert    = hit["_source"]

        # 1. Dedup by alert ID
        if alert_id in sent_ids:
            log.info(f"Skip (already sent): {alert_id}")
            continue

        subject, body, cache_key = build_email(alert, alert_id)

        # 2. Anti-spam by source key
        if cache_key in cache:
            last_sent = datetime.fromisoformat(cache[cache_key])
            if now - last_sent < timedelta(minutes=SPAM_COOLDOWN_MIN):
                log.info(f"Skip (spam cooldown): key={cache_key}")
                continue

        # 3. Send
        if send_email(subject, body):
            log.info(f"Sent: {alert_id} | {subject}")
            new_sent.append(alert_id)
            cache[cache_key] = now.isoformat()
            cache_dirty = True

    # Persist — keep last 200 IDs only
    write_file(LAST_ALERT_FILE, "\n".join(new_sent[-200:]))
    if cache_dirty:
        save_json_file(CACHE_FILE, cache)


if __name__ == "__main__":
    main()