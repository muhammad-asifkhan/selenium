import base64
from pathlib import Path
import requests
from config import EMAIL, API_TOKEN

zephyr_token = Path(__file__).with_name("zephyr-key.txt").read_text().strip()
base = "https://api.zephyrscale.smartbear.com/v2"

print("=" * 60)
print("Attempt 1: Bearer auth with zephyr-key.txt")
print("=" * 60)
h_bearer = {"Authorization": f"Bearer {zephyr_token}", "Accept": "application/json"}
r = requests.get(f"{base}/healthcheck", headers=h_bearer, timeout=15)
print(f"  /healthcheck -> {r.status_code}")
r = requests.get(f"{base}/testcases", headers=h_bearer, params={"projectKey": "RMR", "maxResults": 20}, timeout=15)
print(f"  /testcases?projectKey=RMR -> {r.status_code}")
if r.ok:
    for tc in r.json().get("values", []):
        print(f"    {tc.get('key'):10} {tc.get('name')}")
else:
    print(f"    body: {r.text[:300]}")

print()
print("=" * 60)
print("Attempt 2: Basic auth with email + Jira token (api-key.txt)")
print("=" * 60)
creds = base64.b64encode(f"{EMAIL}:{API_TOKEN}".encode()).decode()
h_basic = {"Authorization": f"Basic {creds}", "Accept": "application/json"}
r = requests.get(f"{base}/testcases", headers=h_basic, params={"projectKey": "RMR", "maxResults": 20}, timeout=15)
print(f"  /testcases?projectKey=RMR -> {r.status_code}")
if r.ok:
    for tc in r.json().get("values", []):
        print(f"    {tc.get('key'):10} {tc.get('name')}")
else:
    print(f"    body: {r.text[:300]}")
