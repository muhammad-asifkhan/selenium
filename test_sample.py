"""
Selenium smoke test against Google.
Confirms the WebDriver + browser pipeline works before running real app tests.
"""
import os

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


@pytest.fixture
def driver():
    opts = Options()
    if os.environ.get("HEADLESS") == "1":
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1280,900")
    d = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
    d.implicitly_wait(5)
    yield d
    d.quit()


def test_google_title(driver):
    driver.get("https://www.google.com")
    assert "Google" in driver.title


def test_google_search_box(driver):
    driver.get("https://www.google.com")
    assert driver.find_element(By.NAME, "q") is not None
