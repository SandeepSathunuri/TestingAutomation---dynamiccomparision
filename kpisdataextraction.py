from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from openpyxl import Workbook
import os
import time

class KPidataextract:
    def __init__(self, driver, kpi_dir):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.download_dir = kpi_dir
        self.action = ActionChains(driver)

    def kpidata(self, custom_filename="kpi_data.xlsx"):
        wb = Workbook()
        ws = wb.active
        ws.title = 'kpi_data'
        ws.append(["kpi name", "kpi_dashboard_value"]) 

        # KPI extraction
        kpis = self.wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'kpiCardParent')))
        time.sleep(0.5)  # Minimal wait

        for kpi in kpis:
            try:
                kpiCard = kpi.find_element(By.CLASS_NAME, "cardText")
                kpiname = kpiCard.find_element(By.CLASS_NAME, "title-label").text.strip()
                kpidata = kpiCard.find_element(By.CLASS_NAME, 'kpi-data-value').text.strip()

                print(f"⚡ {kpiname} | {kpidata}")
                ws.append([kpiname, kpidata])

            except Exception as e:
                print(f"❌ KPI error: {str(e)[:30]}...")

        # Save Excel
        excel_path = os.path.join(self.download_dir, custom_filename)
        os.makedirs(os.path.dirname(excel_path), exist_ok=True)  
        wb.save(excel_path)
        print(f"\n✅ KPI data saved to: {excel_path}")

