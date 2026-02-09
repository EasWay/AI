import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

POST_URL = "https://www.facebook.com/share/16sGy6iWpu/"
SAVE_DIR = "facebook_images"

os.makedirs(SAVE_DIR, exist_ok=True)

options = Options()
options.add_argument("--disable-notifications")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
driver.get("https://www.facebook.com")

input("Log into Facebook manually, then press ENTER...")

driver.get(POST_URL)

# Scroll to load all images
last_height = driver.execute_script("return document.body.scrollHeight")
while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height

images = driver.find_elements(By.TAG_NAME, "img")
image_urls = set(img.get_attribute("src") for img in images if "scontent" in img.get_attribute("src"))

print(f"Found {len(image_urls)} images")

for i, url in enumerate(image_urls, start=1):
    try:
        r = requests.get(url, timeout=10)
        with open(f"{SAVE_DIR}/image_{i}.jpg", "wb") as f:
            f.write(r.content)
    except Exception as e:
        print(f"Failed to download image {i}: {e}")

driver.quit()
print("Download complete.")
