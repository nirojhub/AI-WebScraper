from selenium import webdriver
from selenium.webdriver import Remote, ChromeOptions
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chromium.remote_connection import ChromiumRemoteConnection
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import os

load_dotenv()

SBR_WEBDRIVER = os.getenv("SBR_WEBDRIVER")
LOCAL_CHROMEDRIVER = os.getenv("LOCAL_CHROMEDRIVER", "chromedriver")


def scrape_website(website):
    print("Connecting to Scraping Browser...")

    if SBR_WEBDRIVER:
        sbr_connection = ChromiumRemoteConnection(SBR_WEBDRIVER, "goog", "chrome")
        driver = Remote(sbr_connection, options=ChromeOptions())
    else:
        chromedriver_path = LOCAL_CHROMEDRIVER
        if not os.path.exists(chromedriver_path) and not os.path.exists(f"{chromedriver_path}.exe"):
            raise RuntimeError(
                "SBR_WEBDRIVER is not configured and a local chromedriver executable was not found. "
                "Set SBR_WEBDRIVER in your environment or add a local chromedriver binary to the workspace."
            )
        service = Service(executable_path=chromedriver_path)
        driver = webdriver.Chrome(service=service, options=ChromeOptions())

    with driver as driver:
        driver.get(website)
        print("Waiting captcha to solve...")
        solve_res = driver.execute(
            "executeCdpCommand",
            {
                "cmd": "Captcha.waitForSolve",
                "params": {"detectTimeout": 10000},
            },
        )
        print("Captcha solve status:", solve_res["value"]["status"])
        print("Navigated! Scraping page content...")
        html = driver.page_source
        return html


def extract_body_content(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    body_content = soup.body
    if body_content:
        return str(body_content)
    return ""


def clean_body_content(body_content):
    soup = BeautifulSoup(body_content, "html.parser")

    for script_or_style in soup(["script", "style"]):
        script_or_style.extract()

    # Get text or further process the content
    cleaned_content = soup.get_text(separator="\n")
    cleaned_content = "\n".join(
        line.strip() for line in cleaned_content.splitlines() if line.strip()
    )

    return cleaned_content


def split_dom_content(dom_content, max_length=6000):
    return [
        dom_content[i : i + max_length] for i in range(0, len(dom_content), max_length)
    ]
