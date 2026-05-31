import base64
import requests
from config import JIRA_URL, EMAIL, API_TOKEN

creds = base64.b64encode(f"{EMAIL}:{API_TOKEN}".encode()).decode()
h = {"Authorization": f"Basic {creds}", "Accept": "application/json"}

print(f"Probing {JIRA_URL}\n")

# Xray probe (the OTHER popular Jira test management add-on)
print("=== Xray probe ===")
for path in ["/rest/raven/1.0/api/test", "/rest/raven/2.0/api/test"]:
    r = requests.get(f"{JIRA_URL}{path}", headers=h, timeout=15)
    print(f"  GET {path:40} -> {r.status_code}")

# Issue types defined in your project
print("\n=== Issue types in RMR project ===")
r = requests.get(f"{JIRA_URL}/rest/api/3/project/RMR", headers=h, timeout=15)
if r.ok:
    for it in r.json().get("issueTypes", []):
        print(f"  {it['name']:25}  {it.get('description','')[:60]}")
else:
    print(f"  status: {r.status_code}")

# All issues in RMR — let's see what's actually there
print("\n=== All issues in RMR (first 30) ===")
url = f"{JIRA_URL}/rest/api/3/search/jql"
r = requests.get(url, params={"jql": "project = RMR", "fields": "summary,issuetype", "maxResults": 30}, headers=h, timeout=15)
print(f"  status: {r.status_code}")
if r.ok:
    issues = r.json().get("issues", [])
    print(f"  total found: {len(issues)}")
    for i in issues:
        it = i["fields"]["issuetype"]["name"]
        print(f"  {i['key']:10} [{it:12}] {i['fields']['summary']}")
