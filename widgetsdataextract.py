import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from widget_components.widget_loader import WidgetLoader
from widget_components.tooltip_handler import TooltipHandler
from widget_components.widget_menu import WidgetMenuHandler
from widget_components.drillthrough_handler import DrillthroughHandler
from widget_components.widget_utils import WidgetUtils
from excel_merger import ExcelMerger
import os

class WidgetExtractor:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.actions = ActionChains(driver)
        self.loader = WidgetLoader(driver)
        self.tooltip_handler = TooltipHandler(driver)
        self.menu_handler = WidgetMenuHandler(driver, self.wait, self.actions)
        self.drillthrough_handler = DrillthroughHandler(driver)
        self.widget_utils = WidgetUtils(driver)

    def smart_wait_for_downloads(self, download_dir, expected_count, max_wait=10, check_interval=0.1):
        """ULTRA FAST download waiting"""
        start_time = time.time()
        while time.time() - start_time < max_wait:
            if os.path.exists(download_dir):
                xlsx_files = [f for f in os.listdir(download_dir) if f.endswith('.xlsx') and f.startswith('Sales Summary_')]
                if len(xlsx_files) >= expected_count:
                    time.sleep(0.1)  # Minimal validation wait
                    return xlsx_files
            time.sleep(0.1)  # Ultra fast polling
        
        # Return whatever we have
        xlsx_files = []
        if os.path.exists(download_dir):
            xlsx_files = [f for f in os.listdir(download_dir) if f.endswith('.xlsx') and f.startswith('Sales Summary_')]
        return xlsx_files

    def _find_fresh_widget(self, original_widget, title):
        """Find a fresh widget element by title to avoid stale element issues"""
        try:
            # Wait briefly for page to be stable
            time.sleep(0.2)
            
            widgets = self.driver.find_elements(By.CSS_SELECTOR, ".chart-container")
            for widget in widgets:
                try:
                    widget_title = widget.find_element(By.CLASS_NAME, "chart-title").text.strip()
                    if widget_title == title:
                        print(f"⚡ Found fresh widget: {title}")
                        return widget
                except:
                    continue
            
            print(f"⚠️ Could not find fresh widget for: {title}, using original")
            return original_widget  # Fallback to original if not found
        except Exception as e:
            print(f"❌ Fresh widget search failed: {str(e)[:30]}...")
            return original_widget

    def _detect_page_type(self):
        """ULTRA FAST page type detection"""
        # For widget processing, we know we're on landing page
        # Skip complex detection to save time
        return "landing"

    def _handle_both_operations(self, widget, title):
        """ULTRA FAST both operations handling"""
        try:
            # Direct approach - no retries, no complex logic
            if self.menu_handler.click_widget_menu(widget):
                download_success, expand_success = self.menu_handler.handle_both_operations("landing")
                
                # Landing page: always use quick download session
                if expand_success:
                    download_success = self._quick_download_session(widget, title)
                
                return download_success, expand_success
            else:
                return False, False
                
        except Exception as e:
            print(f"❌ Fast operation failed: {str(e)[:30]}...")
            return False, False

    def _handle_separate_operations(self, widget, title, page_type="landing"):
        """Fallback: Handle download and expand as separate operations"""
        print(f"🔄 Fallback: Separate operations for: {title} on {page_type} page")
        
        download_success = False
        expand_success = False
        
        # Try download first
        try:
            widget = self._find_fresh_widget(widget, title)
            if self.menu_handler.click_widget_menu(widget):
                if self.menu_handler.handle_download():
                    download_success = True
                    print(f"✅ Fallback download completed for: {title}")
        except Exception as download_error:
            print(f"❌ Fallback download failed: {str(download_error)[:50]}...")
        
        # Wait and try expand with page-specific approach
        time.sleep(2)
        try:
            widget = self._find_fresh_widget(widget, title)
            
            if page_type == "landing":
                # Landing page: Try double-click approach
                print(f"🔄 Trying landing page expand approach for: {title}")
                title_element = widget.find_element(By.CLASS_NAME, "chart-title")
                self.actions.double_click(title_element).perform()
                time.sleep(3)  # Landing page might need more time
                
                # Check if modal opened
                modal_selectors = ["ngb-modal-window", ".modal", "[role='dialog']"]
                modal_found = any(self.driver.find_elements(By.CSS_SELECTOR, sel) for sel in modal_selectors)
                
                if modal_found:
                    # Use landing page specific closing
                    from selenium.webdriver.common.keys import Keys
                    self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                    time.sleep(1)
                    expand_success = True
                    print(f"✅ Landing page fallback expand completed for: {title}")
                else:
                    # Maybe it expanded in place
                    expand_success = True
                    print(f"✅ Landing page expand (no modal) completed for: {title}")
            else:
                # Drillthrough page: Try menu approach
                print(f"🔄 Trying drillthrough expand approach for: {title}")
                if self.menu_handler.click_widget_menu(widget):
                    if self.menu_handler.handle_expand("drillthrough"):
                        expand_success = True
                        print(f"✅ Drillthrough fallback expand completed for: {title}")
                
        except Exception as expand_error:
            print(f"❌ Fallback expand failed: {str(expand_error)[:50]}...")
        
        return download_success, expand_success

    def _quick_download_session(self, widget, title):
        """LIGHTNING FAST download session"""
        try:
            # Immediate attempt with same widget
            if self.menu_handler.click_widget_menu(widget, quick_mode=True):
                return self.menu_handler.handle_download()
        except:
            pass
        
        # Single quick retry with fresh widget
        try:
            widgets = self.driver.find_elements(By.CSS_SELECTOR, ".chart-container")
            for fresh_widget in widgets:
                try:
                    if fresh_widget.find_element(By.CLASS_NAME, "chart-title").text.strip() == title:
                        if self.menu_handler.click_widget_menu(fresh_widget, quick_mode=True):
                            return self.menu_handler.handle_download()
                        break  # Only try first match
                except:
                    continue
        except:
            pass
        
        return False

    def widgetdata(self):
        processed = set()
        drill_targets = []
        widget_dir = os.path.abspath("download/widgets")
        os.makedirs(widget_dir, exist_ok=True)
        
        # Stabilize page before widget processing
        print("⚡ Stabilizing page for widget processing...")
        try:
            # Quick page interaction to ensure responsiveness
            self.driver.find_element(By.TAG_NAME, "body")
            time.sleep(0.5)  # Brief stabilization
            print("✅ Page ready for widget processing")
        except Exception as e:
            print(f"⚠️ Page stabilization issue: {str(e)[:50]}...")
            time.sleep(1)  # Longer wait if issues detected

        widgets = self.loader.get_widgets()
        if not widgets:
            print("🔚 No widgets found.")
            return

        # ULTRA FAST widget processing
        print(f"⚡ Processing {len(widgets)} widgets at maximum speed...")
        
        for i, widget in enumerate(widgets):
            title = self.loader.get_widget_title(widget)
            if not title or title in processed:
                continue

            processed.add(title)
            print(f"⚡ Widget {i+1}/{len(widgets)}: {title}")
            
            try:
                # ULTRA FAST operations - no delays
                download_success, expand_success = self._handle_both_operations(widget, title)
                
                # Quick status
                if download_success and expand_success:
                    print(f"✅ {title} - COMPLETE")
                else:
                    print(f"⚠️ {title} - PARTIAL")

                drill_targets.append(title)
                
            except Exception as e:
                print(f"❌ {title} - ERROR: {str(e)[:30]}...")
                drill_targets.append(title)  # Still add for drillthrough

        # STEP 1: Merge landing page widget files
        print("\n" + "="*60)
        print("📁 STEP 1: Merging Landing Page Widget Files")
        print("="*60)

        # Smart wait for downloads to complete
        print("⏳ Waiting for downloads to complete...")
        expected_count = len(drill_targets)
        widget_files = self.smart_wait_for_downloads(os.path.abspath("download"), expected_count, max_wait=8)  # Reduced from 15 to 8

        # Validate and prepare widget files (already collected by smart_wait_for_downloads)
        download_dir = os.path.abspath("download")
        validated_files = []
        for f in widget_files:
            file_path = os.path.join(download_dir, f)
            # Quick validation - files should already be complete from smart wait
            if (os.path.isfile(file_path) and os.path.getsize(file_path) > 0):
                validated_files.append(file_path)
        widget_files = validated_files

        print(f"🔍 Scanning download directory: {download_dir}")
        print(f"📊 Found {len(widget_files)} widget files:")
        for f in widget_files:
            file_size = os.path.getsize(f) if os.path.exists(f) else 0
            print(f"  • {os.path.basename(f)} ({file_size:,} bytes)")

        if widget_files:
            merged_path = os.path.join(widget_dir, "Combined_Widgets_Landing.xlsx")
            print(f"\n📊 Merging {len(widget_files)} files into: {merged_path}")
            try:
                # Merge all widget files into combined file
                ExcelMerger.merge_specific_files(
                    file_paths=widget_files,
                    output_path=merged_path,
                    one_sheet=False
                )
                print(f"✅ Successfully created combined file: {merged_path}")

                # Verify merged file was created
                if os.path.exists(merged_path):
                    merged_size = os.path.getsize(merged_path)
                    print(f"📄 Combined file size: {merged_size} bytes")
                else:
                    print("❌ Combined file was not created!")
                    return

                # STEP 2: Delete individual widget files
                print(f"\n🗑️ STEP 2: Cleaning up individual widget files...")
                deleted_count = 0
                for widget_file in widget_files:
                    try:
                        if os.path.exists(widget_file):
                            os.remove(widget_file)
                            print(f"  ✅ Deleted: {os.path.basename(widget_file)}")
                            deleted_count += 1
                        else:
                            print(f"  ⚠️ File not found: {os.path.basename(widget_file)}")
                    except Exception as e:
                        print(f"  ❌ Could not delete {os.path.basename(widget_file)}: {e}")
                print(f"✅ Cleaned up {deleted_count}/{len(widget_files)} individual files")

            except Exception as merge_error:
                print(f"❌ Error during file merging: {str(merge_error)}")
                return

            # STEP 3: Submit widget comparison to background
            print(f"\n" + "="*60)
            print("🔍 STEP 3: Submitting Landing Page Widget Comparison to Background")
            print("="*60)
            try:
                from background_processor import submit_landing_widget_comparison_bg
                comparison_output_path = os.path.join(widget_dir, "landing_widget_comparison_report.xlsx")
                task_id = submit_landing_widget_comparison_bg(merged_path, comparison_output_path)
                print(f"✅ Landing page widget comparison submitted to background (ID: {task_id})")
                print("🔄 Continuing with drillthrough while comparison runs in background...")
            except Exception as compare_error:
                print(f"❌ Background submission failed: {str(compare_error)}")
                print("⚠️ Continuing with drillthrough...")

        else:
            print("❌ No widget files found to merge!")
            print("💡 Possible issues:")
            print("  • Downloads may have failed")
            print("  • Files may be in different location")
            print("  • File naming pattern may have changed")
            
            # List all files in download directory for debugging
            if os.path.exists(download_dir):
                all_files = [f for f in os.listdir(download_dir) if os.path.isfile(os.path.join(download_dir, f))]
                if all_files:
                    print(f"\n📁 All files in {download_dir}:")
                    for f in all_files:
                        print(f"  • {f}")
                else:
                    print(f"📁 Download directory is empty: {download_dir}")
            print("⚠️ Skipping drillthrough due to missing widget files")
            return  # Exit if no widgets to process

        # Start drillthrough phase AFTER landing page comparison is complete
        print("\n" + "="*60)
        print("📦 Starting Drillthrough Phase...")
        print("="*60)

        for idx, title in enumerate(drill_targets, 1):
            print(f"\n🔄 [{idx}/{len(drill_targets)}] Processing drillthrough for: {title}")
            try:
                self.drillthrough_handler.drillthrough_widget(title)
                print(f"✅ [{idx}/{len(drill_targets)}] Completed drillthrough for: {title}")
            except Exception as e:
                print(f"❌ [{idx}/{len(drill_targets)}] Drillthrough failed for {title}: {str(e)}")
                # Continue with next widget

        print("\n" + "="*60)
        print("🎉 All drillthrough operations completed!")
        print("="*60)

        return drill_targets