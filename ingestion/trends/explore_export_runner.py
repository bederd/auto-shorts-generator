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

class ExploreExportRunner:
    """
    Handles CSV export specifically for the /explore page.
    Supports both Web Search and YouTube Search by changing the URL parameters.
    """
    
    def __init__(self, driver, driver_manager, config):
        self.driver = driver
        self.manager = driver_manager
        self.config = config

    def run(self, source_type: str = "web_search") -> List[Dict[str, Any]]:
        """
        source_type: 'web_search' or 'youtube_search'
        """
        base_url = self.config.selenium.explore_url
        if source_type == "youtube_search":
            url = f"{base_url}&gprop=youtube"
        else:
            url = base_url
            
        logger.info(f"[explore_runner] Opening {url} (source={source_type})")
        self.driver.get(url)
        
        self._wait_for_load()
        
        snapshot = self.manager.get_download_snapshot()
        
        self._click_export()
        
        csv_path = self.manager.wait_for_download(snapshot, timeout_sec=self.config.selenium.download_timeout_sec)
        if not csv_path:
            raise RuntimeError(f"Explore {source_type} CSV download failed or timed out.")
            
        return parse_csv_file(csv_path, country=self.config.app.country)

    def _wait_for_load(self):
        try:
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, S.EXPLORE_LOADED_SIGNAL_CSS))
            )
        except TimeoutException:
            logger.warning("[explore_runner] Explore page load signal not found, proceeding.")
        time.sleep(3) # Wait for widgets to animate in

    def _click_export(self):
        logger.info("[explore_runner] Finding export button for Related Queries...")
        # Explore page export is often a DIRECT click on a CSV button in the widget header
        btn = None
        for sel in S.EXPLORE_EXPORT_CSS_CANDIDATES:
            try:
                # Use find_elements to pick the right widget (usually index 1 or 2 is related queries)
                btns = self.driver.find_elements(By.CSS_SELECTOR, sel)
                if btns:
                    # In Modern UI, the 3rd or 4th export button is often related queries
                    # In Classic UI, it's specific. We try the first one that is visible.
                    for b in btns:
                        if b.is_displayed():
                            btn = b
                            break
                    if btn: break
            except: continue
            
        if not btn:
            for xpath in S.EXPLORE_EXPORT_XPATH_CANDIDATES:
                try:
                    btns = self.driver.find_elements(By.XPATH, xpath)
                    for b in btns:
                        if b.is_displayed():
                            btn = b
                            break
                    if btn: break
                except: continue
                
        if not btn:
            raise RuntimeError("Explore export button not found.")
            
        logger.info(f"[explore_runner] Export button found: {btn.get_attribute('aria-label') or btn.get_attribute('title')}")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        time.sleep(1)
        btn.click()
        logger.info("[explore_runner] Export click executed.")
        time.sleep(2)
