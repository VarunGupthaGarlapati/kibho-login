import time
import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

WALLET_ADDRESS = "0xf30885Fb2be252cd329E0CB5317CC2BB03f407e9"
CREDENTIALS_FILE = "credentials.csv"

def read_credentials(file_path):
    accounts = []
    with open(file_path, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row["url"].strip() == "https://kibho.in/":
                accounts.append({
                    "username": row["username"].strip(),
                    "password": row["password"].strip()
                })
    return accounts

def try_dismiss_alert(driver):
    try:
        alert = driver.switch_to.alert
        print(f"⚠️ Popup detected: {alert.text}")
        alert.accept()
        print("✅ Alert accepted.")
    except:
        print("ℹ️ No JS alert popup detected.")

def login_and_enter_wallet(driver, account):
    print(f"\n🔐 Logging in as {account['username']}...")
    driver.get("https://kibho.in/Default/Login")

    try:
        driver.find_element(By.ID, "txtUsername").send_keys(account["username"])
        driver.find_element(By.ID, "txtPassword").send_keys(account["password"])
        driver.find_element(By.XPATH, "//button[contains(text(), 'LOG IN')]").click()

        time.sleep(5)
        try_dismiss_alert(driver)

        if "Dashboard" not in driver.title:
            print(f"❌ Login may have failed for {account['username']}")
            return

        print("✅ Logged in and Dashboard loaded.")

        try:
            driver.find_element(By.LINK_TEXT, "BCT Wallet Address").click()
            time.sleep(2)  # More time for Kibho UI load

            WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.TAG_NAME, "textarea"))
            )

            textarea = driver.find_element(By.TAG_NAME, "textarea")
            driver.execute_script("arguments[0].scrollIntoView(true);", textarea)
            textarea.clear()
            textarea.send_keys(WALLET_ADDRESS)

            # Click SUBMIT
            submit_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'SUBMIT')]"))
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
            submit_button.click()
            print("🟡 Submit clicked, waiting for confirmation popup...")

            # Click CONFIRM in modal
            confirm_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[text()='confirm']"))
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", confirm_button)
            time.sleep(0.5)  # Let modal finish transition
            confirm_button.click()
            print(f"✅ Wallet confirmed and submitted for {account['username']}")

        except Exception as e:
            print(f"❌ Wallet update failed for {account['username']}: {e}")
            with open(f"debug_{account['username']}_wallet_update.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print(f"💾 Saved HTML snapshot: debug_{account['username']}_wallet_update.html")

    except Exception as e:
        print(f"❌ Error for {account['username']}: {e}")

# === MAIN SCRIPT ===

options = Options()
options.add_argument("--incognito")
options.add_argument("--disable-extensions")
options.add_argument("--disable-popup-blocking")
options.add_argument("--disable-features=AutofillServerCommunication,PasswordManagerEnableLeakDetection")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--start-maximized")
options.add_experimental_option("detach", True)
options.add_experimental_option("prefs", {
    "credentials_enable_service": False,
    "profile.password_manager_enabled": False
})

driver = webdriver.Chrome(options=options)

accounts = read_credentials(CREDENTIALS_FILE)
for acc in accounts:
    driver.execute_script("window.open('');")
    driver.switch_to.window(driver.window_handles[-1])
    login_and_enter_wallet(driver, acc)

print("\n🏁 Done. All tabs left open for manual inspection.")
