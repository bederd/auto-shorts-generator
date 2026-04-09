"""
dropdown_debug.py — Isolated script to diagnose why the Dışa aktar dropdown won't open.
Run: python dropdown_debug.py
"""
import sys, os, time
sys.path.insert(0, os.getcwd())

from app.config import load_config
from ingestion.trends.selenium_driver_manager import SeleniumDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

base_dir = os.getcwd()
config = load_config(
    base_path=os.path.join(base_dir, "configs", "base.yaml"),
    local_path=os.path.join(base_dir, "configs", "local.yaml")
)
config.selenium.headless = False  # Non-headless for visibility

mgr = SeleniumDriverManager(config.selenium)
driver = mgr.create_driver()

try:
    url = config.selenium.trends_url
    print(f"Opening: {url}")
    driver.get(url)
    time.sleep(5)

    print("\n--- All buttons on page ---")
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for i, b in enumerate(buttons):
        txt = b.text.strip()[:60]
        al = b.get_attribute("aria-label") or ""
        ae = b.get_attribute("aria-expanded") or ""
        hm = b.get_attribute("aria-haspopup") or ""
        rect = driver.execute_script(
            "var r=arguments[0].getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};", b
        )
        vis = b.is_displayed()
        print(f"  [{i}] txt={txt!r} label={al!r} expanded={ae!r} haspopup={hm!r} vis={vis} rect={rect}")

    print("\n--- Finding export button with XPath ---")
    cands = driver.find_elements(By.XPATH, "//button[contains(., 'aktar')]")
    print(f"  Found {len(cands)} buttons containing 'aktar'")
    for i, b in enumerate(cands):
        rect = driver.execute_script(
            "var r=arguments[0].getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};", b
        )
        print(f"  [{i}] rect={rect} aria-expanded={b.get_attribute('aria-expanded')}")

    if cands:
        btn = cands[0]
        print(f"\n--- Clicking button [0] ---")
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
        time.sleep(1)
        
        # Try ActionChains with offset to hit center
        rect = driver.execute_script(
            "var r=arguments[0].getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height};", btn
        )
        print(f"  Rect before click: {rect}")
        
        ActionChains(driver).move_to_element(btn).click().perform()
        time.sleep(2)
        
        ae_after = btn.get_attribute("aria-expanded")
        print(f"  aria-expanded after click: {ae_after}")
        
        # Check what appeared
        menu_items = driver.find_elements(By.CSS_SELECTOR, "[role='menuitem'],[role='option']")
        print(f"  Menu items found: {len(menu_items)}")
        for m in menu_items:
            print(f"    - {m.text!r} vis={m.is_displayed()}")
        
        # Check for CSV in full page text
        body_text = driver.find_element(By.TAG_NAME, "body").text
        csv_in_body = "CSV" in body_text
        print(f"\n  'CSV' in body text: {csv_in_body}")
        if csv_in_body:
            idx = body_text.index("CSV")
            print(f"  Context: ...{body_text[max(0,idx-50):idx+100]}...")

finally:
    input("\nPress ENTER to close the browser...")
    driver.quit()
