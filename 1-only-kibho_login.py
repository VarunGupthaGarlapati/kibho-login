import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Load accounts from CSV
csv_file = "2963-acc-Google Passwords.csv"
accounts = []
with open(csv_file, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        accounts.append({
            "username": row["username"],
            "password": row["password"],
            "kgin": row.get("kgin", "")
        })

# Setup Chrome options
options = Options()
options.add_experimental_option("detach", True)  # Keeps browser open after script ends
options.add_argument("--disable-popup-blocking")

# Launch browser once
driver = webdriver.Chrome(options=options)

def save_accounts():
    with open(csv_file, "w", newline="", encoding="utf-8") as file:
        fieldnames = ["username", "password", "kgin"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in accounts:
            writer.writerow(row)

def save_kgin_only():
    kgin_file = "kgin-only.csv"
    with open(kgin_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["kgin"])  # Header
        for row in accounts:
            if row.get("kgin", "").strip():  # Only write non-empty KGIN values
                writer.writerow([row["kgin"]])

# For each account, open a new tab, switch to it, and login
for index, creds in enumerate(accounts):
    driver.execute_script("window.open('');")
    driver.switch_to.window(driver.window_handles[-1])

    print(f"\n🔄 Attempting login for {creds['username']}...\n")
    try:
        driver.get("https://kibho.in/Default/Login")

        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "txtUsername")))
        driver.find_element(By.ID, "txtUsername").send_keys(creds["username"])
        driver.find_element(By.ID, "txtPassword").send_keys(creds["password"])
        driver.find_element(By.XPATH, "//button[contains(text(), 'LOG IN')]").click()

        # Optional wait for redirection or error
        WebDriverWait(driver, 10).until(
            lambda d: d.current_url != "https://kibho.in/Default/Login"
        )

        if "Home" in driver.current_url:
            print(f"✅ Logged in: {creds['username']}")
            
            # Close the bank details popup if it appears
            try:
                close_button = WebDriverWait(driver, 1).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[@data-dismiss='modal']"))
                )
                close_button.click()
                print(f"✅ Closed bank details popup for {creds['username']}")
                time.sleep(0.3)
            except:
                pass

            # Scrape KGIN from dashboard element after login
            try:
                account_elem = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.ID, "lbAccountNumber"))
                )
                account_text = account_elem.text.strip()
                if "KGIN:" in account_text:
                    creds["kgin"] = account_text.split("KGIN:", 1)[1].strip()
                else:
                    creds["kgin"] = account_text.strip()
                print(f"📌 Captured KGIN for {creds['username']}: {creds['kgin']}")
            except Exception:
                creds["kgin"] = ""
                print(f"⚠️ KGIN not found for {creds['username']}")
        else:
            message = driver.find_element(By.ID, "lbMessage").text.strip()
            print(f"⚠️ Login failed for {creds['username']}: {message}")

        # Save updated status to CSV after each account login attempt
        save_accounts()
        save_kgin_only()

    except Exception as e:
        print(f"❌ Exception for {creds['username']}: {str(e)}")
        try:
            with open(f"{creds['username']}_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
                print("📂 Saved page source for inspection.")
        except:
            pass

        # Save account status even on exception
        save_accounts()
        save_kgin_only()

# Keeps browser and all tabs open for manual interaction
print("\n✅ All login attempts done. Browser remains open.")
