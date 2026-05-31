import base64
import requests
from config import JIRA_URL, EMAIL, API_TOKEN

creds = base64.b64encode(f"{EMAIL}:{API_TOKEN}".encode()).decode()
h = {"Authorization": f"Basic {creds}", "Accept": "application/json"}

print(f"Probing {JIRA_URL}\n")

# 1. Zephyr Squad uses /rest/zapi/latest on the Jira host.
print("=== Zephyr Squad probe ===")
for path in ["/rest/zapi/latest/systemInfo", "/rest/zapi/cloud/api/systemInfo"]:
    try:
        r = requests.get(f"{JIRA_URL}{path}", headers=h, timeout=15)
        print(f"  GET {path:45} -> {r.status_code}   body[:120]={r.text[:120]!r}")
    except Exception as e:
        print(f"  GET {path:45} -> ERROR {e}")

# 2. Zephyr Scale Cloud has two faces:
#    a) Same Jira host with /rest/atm/1.0 (legacy "TM4J" path, still served for Cloud)
#    b) Dedicated api.zephyrscale.smartbear.com (needs JWT)
print("\n=== Zephyr Scale probe ===")
for path in ["/rest/atm/1.0/testcase/search?query=projectKey%20=%20RMR",
             "/rest/tests/1.0/project"]:
    try:
        r = requests.get(f"{JIRA_URL}{path}", headers=h, timeout=15)
        print(f"  GET {path:60} -> {r.status_code}   body[:120]={r.text[:120]!r}")
    except Exception as e:
        print(f"  GET {path:60} -> ERROR {e}")

# 3. List installed apps/addons on the Jira instance
print("\n=== Installed Atlassian apps ===")
r = requests.get(f"{JIRA_URL}/rest/plugins/1.0/", headers=h, timeout=15)
print(f"  /rest/plugins/1.0/ -> {r.status_code}")
if r.ok:
    plugins = r.json().get("plugins", [])
    for p in plugins:
        name = p.get("name", "")
        if any(k in name.lower() for k in ["zephyr", "scale", "squad", "tm4j", "test"]):
            print(f"    {p.get('key', '?'):45}  {name}")
