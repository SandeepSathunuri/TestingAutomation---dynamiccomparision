import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException, StaleElementReferenceException
from selenium.webdriver.common.action_chains import ActionChains

class WidgetMenuHandler:
    def __init__(self, driver, wait, actions):
        self.driver = driver
        self.wait = wait
        self.actions = actions

    def check_browser_health(self):
        """Quick browser health check"""
        try:
            # Simple check - try to get page title
            title = self.driver.title
            return True
        except Exception:
            return False

    def stabilize_page(self):
        """Stabilize page if browser is having issues"""
        try:
            if not self.check_browser_health():
                print("⚡ Browser unstable, stabilizing...")
                # Wait for browser to recover
                time.sleep(2)
                
                # Try to interact with page to ensure it's responsive
                try:
                    self.driver.find_element(By.TAG_NAME, "body")
                    print("✅ Page stabilized")
                    return True
                except:
                    print("❌ Page still unstable")
                    return False
            return True
        except:
            return False

    def click_widget_menu(self, widget, quick_mode=False):
        """SIMPLE widget menu clicking using exact XPath"""
        try:
            # Use the exact XPath you provided for the three dot menu button
            menu_button = widget.find_element(By.XPATH, ".//div[3]/div/span")
            
            # Direct JavaScript click
            self.driver.execute_script("arguments[0].click();", menu_button)
            time.sleep(0.3)
            
            # Check if menu opened
            menu_items = self.driver.find_elements(By.CSS_SELECTOR, "[id*='mat-menu-panel'] button")
            if menu_items:
                print(f"✅ Menu opened with {len(menu_items)} items")
                return True
            else:
                print("❌ Menu didn't open")
                return False
                
        except Exception as e:
            print(f"❌ Menu click failed: {str(e)[:50]}...")
            return False

    def click_menu_item(self, label, page_type="landing"):
        """SIMPLE menu item clicking using exact XPaths"""
        try:
            if label.lower() == "expand":
                # Use exact XPath for expand: //*[@id="mat-menu-panel-35"]/div/div/div[1]/button/span[2]
                expand_button = self.driver.find_element(By.XPATH, "//div[contains(@id,'mat-menu-panel')]//div[1]/button")
                self.driver.execute_script("arguments[0].click();", expand_button)
                print("✅ Clicked Expand")
                return True
                
            elif label.lower() == "download":
                # Use exact XPath for download: //*[@id="mat-menu-panel-35"]/div/div/div[4]/button/div
                download_button = self.driver.find_element(By.XPATH, "//div[contains(@id,'mat-menu-panel')]//div[4]/button")
                self.driver.execute_script("arguments[0].click();", download_button)
                print("✅ Clicked Download")
                return True
                
            elif label.lower() == "drill through":
                # Use exact XPath for drillthrough: //*[@id="mat-menu-panel-35"]/div/div/div[2]/div/button/span[2]
                drill_button = self.driver.find_element(By.XPATH, "//div[contains(@id,'mat-menu-panel')]//div[2]/div/button")
                self.driver.execute_script("arguments[0].click();", drill_button)
                print("✅ Clicked Drill Through")
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ {label} click failed: {str(e)[:30]}...")
            return False

    def handle_download(self):
        """Simple download handling"""
        return self.click_menu_item("Download")

    def handle_expand(self, page_type="landing"):
        """ULTRA FAST expand handling"""
        if self.click_menu_item("Expand", page_type):
            time.sleep(0.5)  # Minimal wait for modal
            return self._close_modal()
        return False

    def _close_modal(self):
        """SIMPLE modal closing using exact XPath"""
        try:
            # Use exact XPath for close button: /html/body/app-root/app-layout/div/mat-sidenav-container/mat-sidenav-content/div/app-view-report/mat-drawer-container/mat-drawer-content/div/ngb-modal-window/div/div/app-pop-up/div[1]/span
            close_button = self.driver.find_element(By.XPATH, "//ngb-modal-window//app-pop-up/div[1]/span")
            self.driver.execute_script("arguments[0].click();", close_button)
            time.sleep(0.3)
            print("✅ Modal closed")
            return True
        except:
            # ESC backup
            try:
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(0.2)
                print("✅ Modal closed with ESC")
                return True
            except:
                return False

    def handle_both_operations(self, page_type="landing"):
        """ULTRA FAST both operations handling"""
        download_success = False
        expand_success = False
        
        if page_type == "landing":
            # Landing: Expand first, download separate (fastest approach)
            expand_success = self.handle_expand(page_type)
        else:
            # Drillthrough: Download first, then expand
            download_success = self.handle_download()
            if download_success:
                time.sleep(0.2)  # Minimal wait
                if self.driver.find_elements(By.CSS_SELECTOR, ".mat-menu-item"):
                    expand_success = self.handle_expand(page_type)
        
        return download_success, expand_success

    def handle_drillthrough_submenu(self):
        """Handle drillthrough submenu selection using exact XPath"""
        try:
            # Use exact XPath for drillthrough option: //*[@id="mat-menu-panel-37"]/div/div/div[1]/button/span
            drill_option = self.driver.find_element(By.XPATH, "//div[contains(@id,'mat-menu-panel')]//div[1]/button")
            self.driver.execute_script("arguments[0].click();", drill_option)
            time.sleep(0.5)  # Wait for drillthrough to load
            print("✅ Drillthrough option selected")
            return True
        except Exception as e:
            print(f"❌ Drillthrough submenu failed: {str(e)[:30]}...")
            return False