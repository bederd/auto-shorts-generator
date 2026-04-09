"""
selenium_google_trends_provider.py

Primary strategy: export_csv     (TWO-CLICK: dropdown button -> CSV menu item)
Fallback strategy: dom_fallback  (scaffold, not yet implemented)

CONFIRMED UI (2026-03-20, geo=TR):
  "Dışa aktar" button (top-right of trend toolbar)
  aria-haspopup="menu" — it opens a dropdown, NOT a direct download
  Step 1: Click the dropdown button
  Step 2: Click the CSV item in the opened menu
"""

import time
from typing import List, Dict, Any, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException,
    ElementNotInteractableException, WebDriverException,
)

from core.contracts.trend_provider import TrendProvider
from app.config import MasterConfig
from ingestion.trends.selenium_driver_manager import SeleniumDriverManager
from ingestion.trends.selectors import GoogleTrendsSelectors as S
from ingestion.trends.csv_parser import parse_csv_file
from core.utils.logger import get_logger

logger = get_logger(__name__)

PAGE_LOAD_WAIT  = 15
EXPORT_CLICK_WAIT = 5


class SeleniumGoogleTrendsProvider(TrendProvider):

    def __init__(self, config: MasterConfig):
        self.config         = config
        self.driver_manager = SeleniumDriverManager(self.config.selenium)

    def fetch_raw_trends(self, limit: int = 20, source: str = "trending") -> List[Dict[str, Any]]:
        """
        Main entry point for fetching trends.
        source: 'trending' | 'explore_web' | 'explore_youtube'
        """
        if not self.config.selenium.enabled:
            logger.warning("[provider] Selenium disabled. Returning [].")
            return []

        driver = None
        try:
            driver = self.driver_manager.create_driver()
            
            if source == "trending":
                from ingestion.trends.trending_export_runner import TrendingExportRunner
                runner = TrendingExportRunner(driver, self.driver_manager, self.config)
                rows = runner.run()
            elif source in ("explore_web", "explore_youtube"):
                from ingestion.trends.explore_export_runner import ExploreExportRunner
                runner = ExploreExportRunner(driver, self.driver_manager, self.config)
                stype = "web_search" if source == "explore_web" else "youtube_search"
                rows = runner.run(source_type=stype)
            else:
                raise ValueError(f"Unknown trend source: {source!r}")
                
            return rows[:limit]
            
        except Exception as e:
            logger.error(f"[provider] Acquisition failure ({source}): {e}")
            raise
        finally:
            if driver:
                try: driver.quit()
                except: pass

    # ── Export CSV flow ───────────────────────────────────────────────────────

    def _run_export_csv_flow(self) -> List[Dict[str, Any]]:
        driver = None
        try:
            driver = self.driver_manager.create_driver()
            url = self.config.selenium.trends_url
            logger.info(f"[provider] Opening {url}")
            driver.get(url)
            self._wait_for_page_load(driver)
            self._click_export_button(driver)
            timeout  = self.config.selenium.download_timeout_sec
            csv_path = self.driver_manager.wait_for_download(timeout_sec=timeout)
            if csv_path is None:
                raise RuntimeError(
                    f"CSV download did not appear within {timeout}s in "
                    f"{self.driver_manager.download_dir}."
                )
            logger.info(f"[provider] Parsing downloaded CSV: {csv_path}")
            rows = parse_csv_file(csv_path, country=self.config.app.country)
            if not rows:
                logger.error("[provider] CSV downloaded but produced zero rows.")
            return rows
        except (TimeoutException, WebDriverException) as e:
            logger.error(f"[provider] Browser error: {e}")
            raise
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception:
                    pass

    # ── Page load ─────────────────────────────────────────────────────────────

    def _wait_for_page_load(self, driver) -> None:
        signals = [
            S.PAGE_LOADED_SIGNAL_CSS,
            S.PAGE_LOADED_SIGNAL_ALT,
            getattr(S, "PAGE_LOADED_SIGNAL_V2", None),
        ]
        for signal in signals:
            if not signal:
                continue
            try:
                WebDriverWait(driver, PAGE_LOAD_WAIT).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, signal))
                )
                logger.debug(f"[provider] Page loaded (signal={signal!r}).")
                return
            except TimeoutException:
                continue
        logger.warning(f"[provider] Page-load signal not found after {PAGE_LOAD_WAIT}s. Proceeding.")
        time.sleep(3)

    # ── Two-click export flow ─────────────────────────────────────────────────

    def _click_export_button(self, driver) -> None:
        """
        Step 1: Click the 'Dışa aktar' dropdown button.
        Step 2: Click the CSV item in the opened dropdown menu.
        """
        logger.info("[provider] Step 1: Finding export dropdown button...")
        btn = self._find_element(driver, S.EXPORT_BUTTON_CSS_CANDIDATES,
                                 S.EXPORT_BUTTON_XPATH_CANDIDATES, wait_sec=10)
        if btn is None:
            raise RuntimeError(
                "Export button not found.\n"
                f"  URL       : {driver.current_url}\n"
                f"  Title     : {driver.title!r}\n"
                f"  CSS tried : {S.EXPORT_BUTTON_CSS_CANDIDATES}\n"
                f"  XPath tried: {S.EXPORT_BUTTON_XPATH_CANDIDATES}\n"
                "-> Update selectors.py with the button's actual aria-label or text."
            )

        logger.info("[provider] Export button found. Clicking dropdown...")
        driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        time.sleep(0.4)
        btn.click()
        time.sleep(1.5)   # wait for dropdown menu to open

        logger.info("[provider] Step 2: Finding CSV menu item...")
        csv_item = self._find_element(driver, S.CSV_MENU_ITEM_CSS_CANDIDATES,
                                      S.CSV_MENU_ITEM_XPATH_CANDIDATES, wait_sec=6)
        if csv_item is None:
            body_text = driver.find_element(By.TAG_NAME, "body").text[:600]
            raise RuntimeError(
                "Dropdown opened but CSV menu item not found.\n"
                f"  CSS tried  : {S.CSV_MENU_ITEM_CSS_CANDIDATES}\n"
                f"  XPath tried: {S.CSV_MENU_ITEM_XPATH_CANDIDATES}\n"
                f"  Visible body text:\n{body_text}\n"
                "-> Inspect the open dropdown in DevTools and update CSV_MENU_ITEM_* selectors."
            )

        logger.info("[provider] CSV menu item found. Clicking to start download...")
        csv_item.click()
        logger.info("[provider] CSV download triggered.")
        time.sleep(EXPORT_CLICK_WAIT)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _find_element(self, driver, css_candidates, xpath_candidates, wait_sec=6):
        for sel in css_candidates:
            try:
                el = WebDriverWait(driver, wait_sec).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, sel))
                )
                logger.debug(f"[provider] Found via CSS {sel!r}")
                return el
            except (TimeoutException, NoSuchElementException, ElementNotInteractableException):
                pass
        for xpath in xpath_candidates:
            try:
                el = WebDriverWait(driver, max(2, wait_sec // 2)).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
                logger.debug(f"[provider] Found via XPath {xpath!r}")
                return el
            except (TimeoutException, NoSuchElementException, ElementNotInteractableException):
                pass
        return None

    def _scrape_dom(self) -> List[Dict[str, Any]]:
        logger.warning("[provider] _scrape_dom called but not implemented. Returning [].")
        return []
