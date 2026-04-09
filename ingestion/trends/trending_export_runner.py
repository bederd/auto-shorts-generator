import time
from typing import List, Dict, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from ingestion.trends.selectors import GoogleTrendsSelectors as S
from ingestion.trends.csv_parser import parse_csv_file
from core.utils.logger import get_logger

logger = get_logger(__name__)


# JavaScript that dispatches a real-looking pointer/mouse event chain.
# This fires Angular/Polymer jsaction handlers in headless mode.
_DISPATCH_CLICK_JS = """
(function(el) {
    var rect = el.getBoundingClientRect();
    var cx = rect.left + rect.width / 2;
    var cy = rect.top  + rect.height / 2;
    function fire(type) {
        el.dispatchEvent(new MouseEvent(type, {
            bubbles: true, cancelable: true, view: window,
            clientX: cx, clientY: cy,
            screenX: window.screenX + cx, screenY: window.screenY + cy
        }));
    }
    fire('pointerover'); fire('mouseover');
    fire('pointerenter'); fire('mouseenter');
    fire('pointermove'); fire('mousemove');
    fire('pointerdown'); fire('mousedown');
    fire('pointerup');   fire('mouseup');
    fire('click');
})(arguments[0]);
"""


class TrendingExportRunner:
    """
    Handles the 2-click CSV export flow for /trending.
    Acquisition is GENERAL — no football/sport filters applied at this stage.

    CRITICAL LESSON (2026-03-21):
      Google Trends uses Angular/Polymer jsaction handlers.
      Neither raw JS click nor ActionChains in headless reliably fires them.
      We dispatch a full MouseEvent sequence (pointerdown → mousedown → click)
      via JavaScript so all browser-level handlers fire correctly.
    """

    def __init__(self, driver, driver_manager, config):
        self.driver = driver
        self.manager = driver_manager
        self.config = config

    def run(self) -> List[Dict[str, Any]]:
        url = self.config.selenium.trends_url
        logger.info(f"[trending_runner] Opening {url}")
        self.driver.get(url)

        self._wait_for_load()
        self._dismiss_overlays()

        snapshot = self.manager.get_download_snapshot()

        self._click_dropdown()
        self._click_csv_item()

        csv_path = self.manager.wait_for_download(
            snapshot, timeout_sec=self.config.selenium.download_timeout_sec
        )
        if not csv_path:
            raise RuntimeError("Trending CSV download failed or timed out.")

        rows = parse_csv_file(csv_path, country=self.config.app.country, source="trending")
        logger.info(f"[trending_runner] Parsed {len(rows)} rows.")
        return rows

    # ── Page Lifecycle ────────────────────────────────────────────────────────

    def _wait_for_load(self):
        for signal in [S.PAGE_LOADED_SIGNAL_CSS, S.PAGE_LOADED_SIGNAL_V2, S.PAGE_LOADED_SIGNAL_ALT]:
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, signal))
                )
                logger.info(f"[trending_runner] Page loaded (signal={signal!r}).")
                break
            except TimeoutException:
                continue
        else:
            logger.warning("[trending_runner] No page load signal found, proceeding anyway.")
        time.sleep(2)

    def _dismiss_overlays(self):
        """Dismiss cookie/consent banners so they don't intercept pointer events."""
        dismiss_xpaths = [
            "//button[contains(., 'Kabul et')]",
            "//button[contains(., 'Accept all')]",
            "//button[contains(., 'Agree')]",
            "//button[@aria-label='Agree to the use of cookies']",
            "//button[@aria-label='Accept all']",
        ]
        for xpath in dismiss_xpaths:
            try:
                btn = WebDriverWait(self.driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
                self._dispatch_click(btn)
                logger.info(f"[trending_runner] Dismissed overlay: {xpath}")
                time.sleep(1.5)
                break
            except:
                continue

    # ── Event Dispatching ─────────────────────────────────────────────────────

    def _dispatch_click(self, element):
        """
        Fire a full pointer/mouse event chain via JS dispatchEvent.
        This is the ONLY reliable method for Angular jsaction handlers in headless.
        """
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
        time.sleep(0.4)
        self.driver.execute_script(_DISPATCH_CLICK_JS, element)

    def _find_element_wait(self, css_list, xpath_list, wait_sec=8):
        for sel in css_list:
            try:
                el = WebDriverWait(self.driver, wait_sec).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                )
                if el:
                    return el
            except:
                continue
        for xpath in xpath_list:
            try:
                el = WebDriverWait(self.driver, max(2, wait_sec // 2)).until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )
                if el:
                    return el
            except:
                continue
        return None

    # ── Two-Click Export Flow ─────────────────────────────────────────────────

    def _click_dropdown(self):
        logger.info("[trending_runner] Finding export dropdown button...")
        btn = self._find_element_wait(
            S.EXPORT_BUTTON_CSS_CANDIDATES,
            S.EXPORT_BUTTON_XPATH_CANDIDATES,
            wait_sec=12
        )
        if not btn:
            raise RuntimeError("Trending export dropdown button not found.")

        aria_expanded = btn.get_attribute("aria-expanded")
        logger.info(f"[trending_runner] Found export btn (aria-expanded={aria_expanded!r}). Dispatching click...")
        self._dispatch_click(btn)

        # Verify menu opened
        try:
            WebDriverWait(self.driver, 5).until(
                lambda d: btn.get_attribute("aria-expanded") == "true"
            )
            logger.info("[trending_runner] Dropdown CONFIRMED open (aria-expanded=true).")
        except TimeoutException:
            logger.warning("[trending_runner] aria-expanded never flipped to true. Menu may not have opened.")

        time.sleep(2)

    def _click_csv_item(self):
        logger.info("[trending_runner] Searching for CSV menu item...")

        # Strategy A+B: structured selector search
        item = self._find_element_wait(
            S.CSV_MENU_ITEM_CSS_CANDIDATES,
            S.CSV_MENU_ITEM_XPATH_CANDIDATES,
            wait_sec=6
        )

        # Strategy C: broad visible-text scan
        if not item or not item.is_displayed():
            logger.info("[trending_runner] Fallback C: scanning DOM for visible 'CSV' text...")
            for candidate in self.driver.find_elements(By.XPATH, "//*[contains(text(), 'CSV')]"):
                if candidate.is_displayed():
                    item = candidate
                    break

        # Strategy D: role-attribute scan
        if not item or not item.is_displayed():
            for el in self.driver.find_elements(By.CSS_SELECTOR, "[role='menuitem'],[role='option'],[role='listitem']"):
                label = (el.get_attribute("aria-label") or "") + el.text
                if "CSV" in label and el.is_displayed():
                    item = el
                    break

        if not item or not item.is_displayed():
            body_snippet = self.driver.find_element(By.TAG_NAME, "body").text[:500]
            logger.error(f"[trending_runner] Page body text (first 500 chars): {body_snippet}")
            raise RuntimeError("CSV menu item not found after dropdown click.")

        label = item.get_attribute("aria-label") or item.text[:40]
        logger.info(f"[trending_runner] CSV item found (label={label!r}). Dispatching click...")
        self._dispatch_click(item)
        time.sleep(2)
