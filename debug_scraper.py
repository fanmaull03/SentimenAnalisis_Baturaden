import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

chrome_options = Options()
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--lang=id")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])

driver = webdriver.Chrome(options=chrome_options)
driver.maximize_window()
driver.get("https://maps.app.goo.gl/24uin2xATTTjS52t9")
time.sleep(10)

buttons = driver.find_elements(By.TAG_NAME, "button")
for btn in buttons:
    aria = btn.get_attribute("aria-label")
    if aria and 'ulasan' in aria.lower():
        print("FOUND BUTTON ARIA:", aria)

driver.quit()
