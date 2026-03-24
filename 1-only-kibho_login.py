import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Load accounts from CSV
accounts = []
with open("2963-acc-Google Passwords.csv", "r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        accounts.append({
            "username": row["username"],
            "password": row["password"]
        })

# Setup Chrome options
options = Options()
options.add_experimental_option("detach", True)  # Keeps browser open after script ends
options.add_argument("--disable-popup-blocking")

# Launch browser once
driver = webdriver.Chrome(options=options)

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
        else:
            message = driver.find_element(By.ID, "lbMessage").text.strip()
            print(f"⚠️ Login failed for {creds['username']}: {message}")

    except Exception as e:
        print(f"❌ Exception for {creds['username']}: {str(e)}")
        try:
            with open(f"{creds['username']}_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
                print("📂 Saved page source for inspection.")
        except:
            pass

# Keeps browser and all tabs open for manual interaction
print("\n✅ All login attempts done. Browser remains open.")
