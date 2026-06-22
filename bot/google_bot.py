import random
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def run_google_bot(form_url, total):

    chrome_options = Options()

    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")

    chrome_options.binary_location = "/usr/bin/chromium"

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=chrome_options
    )

    wait = WebDriverWait(driver, 20)

    for i in range(int(total)):

        try:

            print(f"Submitting {i+1}/{total}")

            driver.get(form_url)

            time.sleep(3)

            radio_groups = driver.find_elements(
                By.CSS_SELECTOR,
                "div[role='radiogroup']"
            )

            for group in radio_groups:

                options = group.find_elements(
                    By.CSS_SELECTOR,
                    "div[role='radio']"
                )

                if options:
                    random.choice(options).click()
                    time.sleep(1)

            submit_button = wait.until(
                EC.element_to_be_clickable(
                    (
                        By.XPATH,
                        "//span[contains(text(),'Submit')]"
                    )
                )
            )

            submit_button.click()

            print("Submitted Successfully")

            time.sleep(random.randint(3, 5))

        except Exception as e:

            print("Error:", e)

    driver.quit()
