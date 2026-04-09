import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from app.config import SeleniumConfig
from core.utils.logger import get_logger

logger = get_logger(__name__)


class SeleniumDriverManager:
    """
    Creates and configures Chrome WebDriver instances for ingestion jobs.
    
    Key behaviours:
      - Configures the download directory so Google Trends CSV lands there.
      - Disables the "Save as" dialogue so downloads happen automatically.
      - Disables PDF viewer so CSV files are not rendered inline.
      - User-agent spoofing to reduce bot-detection friction.
    """

    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    )

    def __init__(self, config: SeleniumConfig):
        self.config = config
        self.download_dir = os.path.abspath(config.download_dir)
        os.makedirs(self.download_dir, exist_ok=True)

    def create_driver(self) -> webdriver.Chrome:
        logger.info(f"[driver] Initialising Chrome WebDriver (headless={self.config.headless})")
        options = Options()

        if self.config.headless:
            options.add_argument("--headless=new")

        options.add_argument(f"--window-size={self.config.window_width},{self.config.window_height}")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-extensions")
        options.add_argument("--remote-debugging-port=9222")
        options.add_argument("--proxy-server='direct://'")
        options.add_argument("--proxy-bypass-list=*")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument(f"user-agent={self.USER_AGENT}")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        # ── Download preferences ──────────────────────────────────────────
        prefs = {
            "download.default_directory":           self.download_dir,
            "download.prompt_for_download":         False,
            "download.directory_upgrade":           True,
            "safebrowsing.enabled":                 True,
            "plugins.always_open_pdf_externally":   True,
        }
        options.add_experimental_option("prefs", prefs)

        try:
            # We assume chromedriver is in PATH or managed by the environment
            driver = webdriver.Chrome(options=options)
            driver.execute_cdp_cmd(
                "Page.addScriptToEvaluateOnNewDocument",
                {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"}
            )
            logger.info(f"[driver] WebDriver ready. Download dir: {self.download_dir}")
            return driver
        except Exception as e:
            logger.error(f"[driver] Failed to initialise Chrome WebDriver: {e}")
            raise

    def get_download_snapshot(self) -> set:
        """Returns a set of filenames currently in the download directory."""
        if not os.path.exists(self.download_dir):
            return set()
        return set(os.listdir(self.download_dir))

    def wait_for_download(self, snapshot: set, timeout_sec: int = 30) -> str | None:
        """
        Polls for a new file not present in the 'snapshot'.
        Returns absolute path of the first new .csv file detected.
        """
        logger.info(f"[driver] Waiting for new CSV (timeout={timeout_sec}s)...")
        deadline = time.time() + timeout_sec
        
        while time.time() < deadline:
            current = set(os.listdir(self.download_dir))
            new_files = current - snapshot
            
            # Filter for completed CSVs (skip .crdownload or .tmp)
            csv_candidates = [f for f in new_files if f.lower().endswith(".csv")]
            
            if csv_candidates:
                # Take the first one, ensure no .crdownload suffix exists
                filename = csv_candidates[0]
                filepath = os.path.join(self.download_dir, filename)
                
                # Check for Chrome's temporary download file
                temp_file = filepath + ".crdownload"
                if not os.path.exists(temp_file):
                    # Small wait to ensure file handles are released
                    time.sleep(1)
                    if os.path.exists(filepath):
                        logger.info(f"[driver] Download detected: {filename}")
                        return filepath
            
            time.sleep(2)
            
        logger.warning(f"[driver] Download timeout reached ({timeout_sec}s).")
        return None
