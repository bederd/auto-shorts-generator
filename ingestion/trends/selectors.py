"""
selectors.py — Google Trends DOM + Export UI selectors.

LAST VERIFIED: 2026-03-20
URL: https://trends.google.com/trending?geo=TR&hl=tr
Page title: "Şu Anda Trend Olanlar - Google Trendler"

REAL EXPORT BUTTON (confirmed via live browser inspection):
  Text:             "Dışa aktar"
  Icon:             ios_share (square with upward arrow)
  Position:         Top-right of the trending toolbar, above the list
  aria-haspopup:    "menu"  ← This is a DROPDOWN, not a direct download
  aria-expanded:    "false"
  jscontroller:     "nEIPnd"
  Confirmed classes include: wkLVUc-LgbsSe, ONv2xf, aJVzHe

IMPORTANT — TWO-CLICK FLOW:
  Step 1: Click the "Dışa aktar" dropdown button
  Step 2: The dropdown menu opens — click the CSV download menu item

MAINTENANCE NOTE:
  Google Trends uses Angular/Polymer dynamic class names (wkLVUc-*).
  These change with UI releases. ALWAYS prefer aria-label/text matching.
  If selectors break, open the page in Chrome DevTools and find the button
  by its visible text "Dışa aktar" or "Export".
"""


class GoogleTrendsSelectors:
    # ── Export Dropdown Button (Step 1 of 2-click flow) ───────────────────────
    # The primary button opens a dropdown, not a direct download.
    # Search by visible text content first (most stable).
    EXPORT_BUTTON_CSS_CANDIDATES = [
        # By aria-label (if present on this locale)
        "button[aria-label*='export' i]",
        "button[aria-label*='indir' i]",
        "button[aria-label*='dışa aktar' i]",
        "button[aria-label*='download' i]",
        # By confirmed stable class fragments (observed 2026-03-20)
        "button.ONv2xf.aJVzHe",
        "button.wkLVUc-LgbsSe[aria-haspopup='menu']",
        # By jscontroller (less stable, but observed)
        "button[jscontroller='nEIPnd']",
    ]
    EXPORT_BUTTON_XPATH_CANDIDATES = [
        # By visible text — most resilient to class/attribute changes
        "//button[contains(normalize-space(.), 'Dışa aktar')]",
        "//button[contains(normalize-space(.), 'Export')]",
        "//button[contains(normalize-space(.), 'export')]",
        # By aria-label
        "//button[contains(translate(@aria-label,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'export')]",
    ]

    # ── CSV Menu Item (Step 2 of 2-click flow) ────────────────────────────────
    # After clicking the dropdown, a menu appears with download options.
    # These selectors target the CSV-specific menu item.
    CSV_MENU_ITEM_CSS_CANDIDATES = [
        # Explicit Turkish labels first
        "li[aria-label='CSV dosyası indir']",
        "[role='menuitem'][aria-label*='CSV']",
        "[role='menuitem'][aria-label*='csv']",
        # Generic role-based
        "li[role='menuitem']",
        "li[role='option']",
        ".VfPpkd-StrnGf-rymPhb-ibnC6b",
    ]
    CSV_MENU_ITEM_XPATH_CANDIDATES = [
        "//li[@aria-label='CSV dosyası indir']",
        "//*[contains(@aria-label, 'CSV')]",
        "//*[contains(normalize-space(.), 'CSV dosyası')]",
        "//li[@role='menuitem'][contains(., 'CSV')]",
        "//li[@role='option'][contains(normalize-space(.), 'CSV')]",
        "//*[@role='menuitem'][contains(normalize-space(.), 'CSV')]",
    ]

    # ── Trend Row Selectors (DOM fallback) ─────────────────────────────────────
    TREND_ROW      = "div.feed-item"
    TREND_ROW_ALT  = "[class*='trending-story']"
    TREND_TITLE    = "div.title a"
    TREND_VOLUME   = "div.search-count-title"
    TREND_SOURCE   = "div.source-and-time span.source"

    # ── Page Load Signals ─────────────────────────────────────────────────────
    # Trending page signals
    PAGE_LOADED_SIGNAL_CSS = "div.feed-list"
    PAGE_LOADED_SIGNAL_ALT = "[class*='trending-story']"
    PAGE_LOADED_SIGNAL_V2  = "div.nAoTFd"

    # Explore page signals
    EXPLORE_LOADED_SIGNAL_CSS = "div.widget-container"
    EXPLORE_LOADED_SIGNAL_ALT = "div[class*='keyword-list']"
    EXPLORE_LOADED_SIGNAL_V3  = "g-trends-explore-widget"

    # ── Explore Page Export (Related Queries) ─────────────────────────────────
    # Modern UI: separate buttons for "Top" and "Rising" queries.
    EXPLORE_EXPORT_CSS_CANDIDATES = [
        # Rising Queries (Yükselişteki sorgular)
        "button[aria-label*='Yükselişteki sorgular' i][aria-label*='indir' i]",
        "button[aria-label*='Rising queries' i][aria-label*='download' i]",
        # Top Queries (En çok yapılan sorgular)
        "button[aria-label*='En çok yapılan sorgular' i][aria-label*='indir' i]",
        "button[aria-label*='Top queries' i][aria-label*='download' i]",
        # Generic export icon in widget header (Classic UI)
        "button.widget-actions-item.export",
        ".export-icon-container button",
    ]
    EXPLORE_EXPORT_XPATH_CANDIDATES = [
        "//button[contains(@aria-label, 'CSV')]",
        "//button[contains(@title, 'CSV')]",
        "//button[contains(., 'CSV')]",
        # Target the 'Relevant Queries' widget specifically if multiple widgets exist
        "//div[contains(@class, 'widget')][contains(., 'sorgular')]//button[contains(@aria-label, 'indir')]",
    ]
