import requests
import base64

JIRA_URL = "https://yourcompany.atlassian.net"
EMAIL = "your@email.com"
API_TOKEN = "your_api_token"
PROJECT_KEY = "QA"

# Base64 encode credentials
credentials = base64.b64encode(f"{EMAIL}:{API_TOKEN}".encode()).decode()

headers = {
    "Authorization": f"Basic {credentials}",
    "Content-Type": "application/json"
}

def update_zephyr_result(test_issue_key, status):
    """
    status: 'Pass', 'Fail', 'In Progress'
    test_issue_key: Jira issue key like 'QA-101'
    """
    # Step 1: Get cycle ID (create or fetch existing)
    cycle_url = f"{JIRA_URL}/rest/zapi/latest/cycle"
    
    cycle_payload = {
        "clonedCycleId": "",
        "name": "Selenium Automation Run",
        "projectId": "YOUR_PROJECT_ID",  # numeric ID
        "versionId": "-1"  # -1 = unscheduled
    }
    cycle_resp = requests.post(cycle_url, json=cycle_payload, headers=headers)
    cycle_id = cycle_resp.json()["id"]

    # Step 2: Add test to cycle
    add_test_url = f"{JIRA_URL}/rest/zapi/latest/execution"
    add_payload = {
        "issueId": test_issue_key,
        "cycleId": cycle_id,
        "projectId": "YOUR_PROJECT_ID",
        "versionId": "-1"
    }
    exec_resp = requests.post(add_test_url, json=add_payload, headers=headers)
    execution_id = list(exec_resp.json().keys())[0]

    # Step 3: Update execution status
    status_map = {"Pass": 1, "Fail": 2, "In Progress": 3}
    update_url = f"{JIRA_URL}/rest/zapi/latest/execution/{execution_id}/execute"
    update_payload = {"status": status_map[status]}
    requests.put(update_url, json=update_payload, headers=headers)
    print(f"Updated {test_issue_key} → {status}")