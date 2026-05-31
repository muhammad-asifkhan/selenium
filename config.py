from pathlib import Path

JIRA_URL = "https://muhammadasifkhan.atlassian.net"
EMAIL = "asifcalm53@gmail.com"
PROJECT_KEY = "RMR"

API_TOKEN = Path(__file__).with_name("api-key.txt").read_text().strip()
