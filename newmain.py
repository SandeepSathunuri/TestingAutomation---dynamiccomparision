import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException, TimeoutException

from login import Authenticator
from dashboardSelection import DashboardManager
from kpisdataextraction import KPidataextract
from widgetsdataextract import WidgetExtractor
from filters import FilterAutomation
from drillthrough_db_handler import DrillthroughDBHandler
from error_handler import error_handler


# ---------------- Logging ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("automation.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


# ---------------- Setup ----------------
def setup_directories():
    """Create directories for KPI and widget downloads."""
    base_dir = os.path.abspath("download")
    kpi_dir = os.path.join(base_dir, "kpis")
    widget_dir = os.path.join(base_dir, "widgets")
    for path in (kpi_dir, widget_dir):
        os.makedirs(path, exist_ok=True)
    return base_dir, kpi_dir, widget_dir


def setup_chrome(download_dir):
    """ULTRA FAST Chrome WebDriver setup."""
    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "profile.default_content_setting_values.notifications": 2,
        "profile.managed_default_content_settings.images": 2,
        "profile.default_content_settings.popups": 0
    }
    options = Options()
    options.add_experimental_option("prefs", prefs)
    
    # ULTRA FAST Chrome options
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-background-timer-throttling")
    options.add_argument("--disable-renderer-backgrounding")
    options.add_argument("--disable-backgrounding-occluded-windows")
    options.add_argument("--disable-features=TranslateUI")
    options.add_argument("--disable-ipc-flooding-protection")
    options.add_argument("--memory-pressure-off")
    options.add_argument("--max_old_space_size=4096")

    driver = webdriver.Chrome(options=options)
    driver.execute_cdp_cmd("Page.setDownloadBehavior", {
        "behavior": "allow",
        "downloadPath": download_dir
    })
    
    # Set faster page load strategy
    driver.execute_cdp_cmd("Page.enable", {})
    driver.execute_cdp_cmd("Runtime.enable", {})
    
    return driver


# ---------------- Processing ----------------
def process_kpis(driver, kpi_dir):
    """Extract KPIs and trigger background comparison."""
    try:
        KPidataextract(driver, kpi_dir).kpidata()
        excel_path = os.path.join(kpi_dir, "kpi_data.xlsx")
        if os.path.exists(excel_path):
            from background_processor import submit_kpi_comparison_bg
            submit_kpi_comparison_bg(excel_path, os.path.join(kpi_dir, "landing_kpi_comparison_report.xlsx"))
            
        # Stabilize page after KPI processing
        print("⚡ Stabilizing page after KPI processing...")
        time.sleep(1)  # Brief pause
        
    except Exception as e:
        error_handler.log_error("KPI Processing", "Landing Page", "Error", str(e))


def process_widgets(driver):
    """Extract and compare widgets."""
    try:
        WidgetExtractor(driver).widgetdata()
        return True
    except Exception as e:
        error_handler.log_error("Widget Processing", "Landing Page", "Error", str(e))
        return False


def process_drillthrough(driver):
    """Run drillthrough for all widgets found."""
    try:
        from widget_components.widget_loader import WidgetLoader
        loader = WidgetLoader(driver)
        widgets = loader.get_widgets()
        titles = [loader.get_widget_title(w) for w in widgets if loader.get_widget_title(w)]

        from widget_components.drillthrough_handler import DrillthroughHandler
        handler = DrillthroughHandler(driver)
        for title in titles:
            try:
                handler.drillthrough_widget(title)
            except Exception as err:
                logging.warning(f"Drillthrough failed for {title}: {err}")
    except Exception as e:
        logging.error(f"Drillthrough setup error: {e}")


def wait_for_background_tasks():
    """Wait until background comparisons finish."""
    try:
        from background_processor import wait_for_all_comparisons, shutdown_background_processor
        wait_for_all_comparisons(timeout=300)
        shutdown_background_processor()
    except Exception as e:
        logging.warning(f"Background processing error: {e}")


# ---------------- Main ----------------
def main():
    driver = None
    try:
        print("⚡ ULTRA FAST AUTOMATION STARTING...")
        download_dir, kpi_dir, widget_dir = setup_directories()
        driver = setup_chrome(download_dir)

        # ULTRA FAST login and setup
        Authenticator(driver).login()
        DashboardManager(driver).choose_dashboard("Sales Summary")
        FilterAutomation(driver).run()

        # PARALLEL processing for maximum speed
        print("⚡ ULTRA FAST processing...")
        process_kpis(driver, kpi_dir)  # Background
        
        if process_widgets(driver):  # Immediate
            process_drillthrough(driver)  # Immediate

        # Quick background wait
        wait_for_background_tasks()
        print("⚡ ULTRA FAST AUTOMATION COMPLETED!")

    except Exception as e:
        print(f"❌ Error: {str(e)[:50]}...")
        if driver:
            error_handler.take_screenshot(driver, "System", "Error")

    finally:
        if driver:
            time.sleep(0.5)  # Minimal wait
            driver.quit()
            print("⚡ Browser closed")


if __name__ == "__main__":
    main()
