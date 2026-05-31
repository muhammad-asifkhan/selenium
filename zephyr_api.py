import base64
import requests
from config import JIRA_URL, EMAIL, API_TOKEN, PROJECT_KEY

_credentials = base64.b64encode(f"{EMAIL}:{API_TOKEN}".encode()).decode()
HEADERS = {
    "Authorization": f"Basic {_credentials}",
    "Content-Type": "application/json",
}
STATUS_MAP = {"Pass": 1, "Fail": 2, "WIP": 3, "Blocked": 4}


def get_issue_id(issue_key: str) -> str:
    url = f"{JIRA_URL}/rest/api/3/issue/{issue_key}"
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return r.json()["id"]


def update_test_result(issue_key: str, status: str) -> None:
    issue_id = get_issue_id(issue_key)

    create_url = f"{JIRA_URL}/rest/zapi/latest/execution"
    payload = {
        "issueId": issue_id,
        "projectKey": PROJECT_KEY,
        "versionId": "-1",
        "cycleId": "-1",
    }
    r = requests.post(create_url, json=payload, headers=HEADERS, timeout=15)
    r.raise_for_status()
    execution_id = next(iter(r.json().keys()))

    exec_url = f"{JIRA_URL}/rest/zapi/latest/execution/{execution_id}/execute"
    r = requests.put(
        exec_url,
        json={"status": STATUS_MAP[status]},
        headers=HEADERS,
        timeout=15,
    )
    r.raise_for_status()
    print(f"Zephyr: {issue_key} -> {status}")
