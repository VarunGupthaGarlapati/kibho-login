import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

# ---------- CONFIG ----------
mother_username = "kb79103708"  # hardcoded mother account username
mother_password = "Paj@9630"  # hardcoded mother account password
kgin_csv_file = "kgin-only-input.csv"  # input CSV with column 'kgin'


# Read KGIN values from CSV
kgins = []
with open(kgin_csv_file, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    if "kgin" not in reader.fieldnames:
        raise SystemExit("CSV must contain a 'kgin' header column")
    for row in reader:
        value = row.get("kgin", "").strip()
        if value:
            kgins.append(value)

print(f"Loaded {len(kgins)} KGIN(s) from {kgin_csv_file}")

# Setup Chrome options
options = Options()
options.add_experimental_option("detach", True)
options.add_argument("--disable-popup-blocking")

# Launch browser
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

# Login
print("\n➡️ Logging in mother account...")
driver.get("https://kibho.in/Default/Login")
wait.until(EC.presence_of_element_located((By.ID, "txtUsername"))).send_keys(mother_username)
wait.until(EC.presence_of_element_located((By.ID, "txtPassword"))).send_keys(mother_password)
wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'LOG IN')]"))).click()

# Wait for dashboard page
wait.until(lambda d: d.current_url != "https://kibho.in/Default/Login")
print("✅ Mother account login completed")

# Close popup if present
try:
    close_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, "//button[@data-dismiss='modal' or contains(normalize-space(text()), 'Close') or contains(normalize-space(text()), 'CLOSE')]") )
    )
    close_button.click()
    print("✅ Popup closed")
except Exception:
    print("⚠️ Popup not found or already closed")

# Function to navigate to Transfer Coupons/Access Codes entry area
def open_transfer_coupons():
    try:
        transfer_link = wait.until(
            EC.presence_of_element_located((By.XPATH, "//a[.//span[contains(normalize-space(text()), 'Transfer Coupons/Access Codes')]]"))
        )
        # Try direct JS click (no scroll) to avoid intercept problems
        driver.execute_script("arguments[0].click();", transfer_link)
        print("✅ Transfer Coupons/Access Codes section opened via JS click")
        return
    except Exception as first_error:
        print(f"⚠️ Direct JS click failed: {first_error}")

    # Fallback: direct URL navigation
    try:
        driver.get("https://kibho.in/Associate/ProductsCoupons-Transfer")
        print("✅ Transfer Coupons/Access Codes section opened via direct URL")
    except Exception as fallback_error:
        raise SystemExit(f"Unable to open transfer coupons section: {first_error} / {fallback_error}")

# Fill and submit each KGIN
for kgin in kgins:
    open_transfer_coupons()
    time.sleep(1)

    # Enter KGIN
    kgin_input = wait.until(EC.presence_of_element_located((By.NAME, "KGIN")))
    kgin_input.clear()
    kgin_input.send_keys(kgin)

    # Wait for fields to become interactable after KGIN entry
    time.sleep(1)

    # Select a product option (first non-empty option)
    product_select = None
    try:
        product_select = wait.until(EC.element_to_be_clickable((By.NAME, "Product")))
        select_widget = Select(product_select)
        if len(select_widget.options) > 1:
            select_widget.select_by_index(1)
        else:
            select_widget.select_by_index(0)
        print("✅ Product selected")
    except Exception:
        print("⚠️ Product select not clickable or not found, trying alternate logic")
        all_select = driver.find_elements(By.TAG_NAME, "select")
        if all_select:
            sel = Select(all_select[0])
            if len(sel.options) > 1:
                sel.select_by_index(1)
                print("✅ Product selected from first select fallback")

    # Enter count = 1 (replace 0); ensure it's visible/clickable
    try:
        count_input = wait.until(EC.element_to_be_clickable((By.NAME, "Count")))
        count_input.clear()
        count_input.send_keys("1")
        print("✅ Count set to 1")
    except Exception:
        try:
            count_input = wait.until(EC.presence_of_element_located((By.NAME, "Count")))
            driver.execute_script("arguments[0].removeAttribute('readonly'); arguments[0].value = '1';", count_input)
            print("✅ Count set to 1 via JS fallback")
        except Exception as e:
            raise SystemExit(f"Unable to set count to 1: {e}")

    # Click submit
    submit_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(normalize-space(text()), 'SUBMIT') or contains(normalize-space(text()), 'Submit')]")))
    submit_button.click()
    print(f"✅ Submitted transfer for KGIN {kgin}")

    # Wait briefly for action to complete
    time.sleep(2)

print("\n✅ All operations done. Browser remains open.")
