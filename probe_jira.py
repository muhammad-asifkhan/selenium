import base64
import requests
from config import JIRA_URL, EMAIL, API_TOKEN

creds = base64.b64encode(f"{EMAIL}:{API_TOKEN}".encode()).decode()
headers = {"Authorization": f"Basic {creds}", "Accept": "application/json"}

print(f"JIRA_URL = {JIRA_URL}")
print(f"EMAIL    = {EMAIL}")
print()

r = requests.get(f"{JIRA_URL}/rest/api/3/myself", headers=headers, timeout=15)
print(f"Auth check: {r.status_code}")
if r.ok:
    me = r.json()
    print(f"  Logged in as: {me.get('displayName')} ({me.get('emailAddress')})")
print()

r = requests.get(f"{JIRA_URL}/rest/api/3/project/search", headers=headers, timeout=15)
print(f"Projects: {r.status_code}")
if r.ok:
    for p in r.json().get("values", []):
        print(f"  {p['key']:10} {p['name']}")
