"""
Coletor sanitizado: Microsoft Graph API -> JSON para ingestão no Wazuh SIEM 4.9.0.
Monitora cotas/uso de armazenamento (OneDrive / M365) via Reports.Read.All.
"""

import csv
import io
import json
import os
from datetime import datetime, timezone
import requests

TENANT_ID = os.getenv("M365_TENANT_ID", "")
CLIENT_ID = os.getenv("M365_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("M365_CLIENT_SECRET", "")
OUTPUT_FILE = os.getenv("WAZUH_OUTPUT_FILE", "/var/ossec/logs/m365_usage.json")
ALERT_THRESHOLD_PCT = float(os.getenv("USAGE_THRESHOLD_PCT", "80.0"))


def get_access_token() -> str:
    url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
    payload = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "https://graph.microsoft.com/.default",
    }
    resp = requests.post(url, data=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()["access_token"]


def fetch_usage_report(token: str) -> list[dict]:
    url = "https://graph.microsoft.com/v1.0/reports/getOneDriveUsageAccountDetail(period='D7')"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()

    reader = csv.DictReader(io.StringIO(resp.text))
    events = []
    timestamp = datetime.now(timezone.utc).isoformat()

    for row in reader:
        used_bytes = float(row.get("Storage Used (Byte)") or 0)
        allocated_bytes = float(row.get("Storage Allocated (Byte)") or 0)
        usage_pct = round((used_bytes / allocated_bytes) * 100, 2) if allocated_bytes > 0 else 0.0

        events.append({
            "timestamp": timestamp,
            "source": "m365_graph_api",
            "m365": {
                "user": row.get("Owner Principal Name", "unknown"),
                "used_gb": round(used_bytes / (1024 ** 3), 2),
                "allocated_gb": round(allocated_bytes / (1024 ** 3), 2),
                "usage_pct": usage_pct,
                "above_threshold": usage_pct >= ALERT_THRESHOLD_PCT,
            },
        })

    return events


def main() -> None:
    if not all([TENANT_ID, CLIENT_ID, CLIENT_SECRET]):
        raise SystemExit("Defina M365_TENANT_ID, M365_CLIENT_ID e M365_CLIENT_SECRET.")

    token = get_access_token()
    events = fetch_usage_report(token)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as fh:
        for event in events:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")

    print(f"Exportados {len(events)} registros para {OUTPUT_FILE}.")


if __name__ == "__main__":
    main()
