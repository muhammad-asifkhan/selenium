"""
Selenium tests against the RoastMyResume frontend.

Prereqs (run separately, in two terminals):
    cd D:\\Projects\\RostMyResume\\backend  &&  python -m uvicorn main:app --reload --port 8000
    cd D:\\Projects\\RostMyResume\\frontend &&  npm run dev

App should be reachable at http://localhost:5173 before running these tests.
Flip BASE_URL to https://roastmyresume.vercel.app to hit the live demo instead.
"""
import os
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = os.environ.get("RMR_BASE_URL", "http://localhost:5173")
FIXTURE_PDF = Path(__file__).with_name("fixtures") / "sample_resume.pdf"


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


def test_landing_page_loads(driver):
    """RMR-TX: landing page renders with the RoastMyResume title."""
    driver.get(BASE_URL)
    WebDriverWait(driver, 15).until(EC.title_contains("RoastMyResume"))
    assert "RoastMyResume" in driver.title


def test_upload_zone_is_present(driver):
    """RMR-TX: upload dropzone is visible and accessible on landing page."""
    driver.get(BASE_URL)
    dropzone = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '[aria-label*="Upload your PDF resume"]'))
    )
    assert dropzone.is_displayed()


def test_faq_section_expands(driver):
    """RMR-TX: clicking a FAQ question reveals the answer."""
    driver.get(BASE_URL)
    WebDriverWait(driver, 15).until(EC.title_contains("RoastMyResume"))
    # FAQs use a button per question — find the first one and click it
    questions = driver.find_elements(By.XPATH, "//button[contains(., 'Is my resume stored')]")
    assert questions, "Expected at least one FAQ question button on the landing page"
    questions[0].click()
    # Answer should mention 'memory' (matches the privacy answer in LandingPage.jsx)
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'memory')]"))
    )


@pytest.mark.skipif(not FIXTURE_PDF.exists(), reason="No sample PDF fixture yet — see fixtures/README.md")
def test_pdf_upload_starts_analysis(driver):
    """RMR-TX: uploading a PDF triggers the analyze flow (loader appears)."""
    driver.get(BASE_URL)
    WebDriverWait(driver, 15).until(EC.title_contains("RoastMyResume"))
    file_input = driver.find_element(By.CSS_SELECTOR, 'input[type="file"]')
    file_input.send_keys(str(FIXTURE_PDF.resolve()))
    # AnalyzingLoader component should appear once upload kicks off
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Analyzing') or contains(text(), 'analyzing')]"))
    )
