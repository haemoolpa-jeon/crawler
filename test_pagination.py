"""
Test script to understand pagination behavior
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time

def test_pagination():
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        url = "http://119.197.244.110:8080/home/odor?cate=1596095536009"
        print(f"Loading: {url}")
        driver.get(url)
        
        # Wait for table
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "table"))
        )
        time.sleep(3)
        
        # Get initial data
        table = driver.find_element(By.TAG_NAME, "table")
        tbody = table.find_element(By.TAG_NAME, "tbody")
        rows = tbody.find_elements(By.TAG_NAME, "tr")
        print(f"\nPage 1: Found {len(rows)} rows")
        
        # Print first row data
        if rows:
            first_row = rows[0]
            cells = first_row.find_elements(By.TAG_NAME, "td")
            print(f"First row: {[cell.text for cell in cells[:3]]}")
        
        # Look for pagination
        print("\n=== Looking for pagination ===")
        
        # Method 1: Look for pagination div/ul
        paginations = driver.find_elements(By.CLASS_NAME, "pagination")
        print(f"Found {len(paginations)} pagination elements")
        
        if paginations:
            pagination = paginations[0]
            print(f"Pagination HTML: {pagination.get_attribute('outerHTML')[:200]}")
            
            # Find all links in pagination
            links = pagination.find_elements(By.TAG_NAME, "a")
            print(f"Found {len(links)} pagination links")
            
            for i, link in enumerate(links):
                text = link.text.strip()
                href = link.get_attribute('href')
                onclick = link.get_attribute('onclick')
                print(f"  Link {i}: text='{text}', href='{href}', onclick='{onclick}'")
            
            # Try to click next page
            print("\n=== Trying to click page 2 ===")
            
            # Try different methods to find page 2
            page2_link = None
            
            # Method 1: Find by text "2"
            try:
                page2_link = pagination.find_element(By.LINK_TEXT, "2")
                print("Found page 2 by link text")
            except:
                pass
            
            # Method 2: Find by partial text
            if not page2_link:
                try:
                    page2_link = pagination.find_element(By.PARTIAL_LINK_TEXT, "2")
                    print("Found page 2 by partial link text")
                except:
                    pass
            
            # Method 3: Find next button
            if not page2_link:
                try:
                    page2_link = pagination.find_element(By.LINK_TEXT, "»")
                    print("Found next button")
                except:
                    try:
                        page2_link = pagination.find_element(By.LINK_TEXT, ">")
                        print("Found > button")
                    except:
                        pass
            
            if page2_link:
                print(f"Clicking: {page2_link.text}")
                page2_link.click()
                time.sleep(3)
                
                # Check data after click
                table = driver.find_element(By.TAG_NAME, "table")
                tbody = table.find_element(By.TAG_NAME, "tbody")
                rows = tbody.find_elements(By.TAG_NAME, "tr")
                print(f"\nPage 2: Found {len(rows)} rows")
                
                if rows:
                    first_row = rows[0]
                    cells = first_row.find_elements(By.TAG_NAME, "td")
                    print(f"First row: {[cell.text for cell in cells[:3]]}")
            else:
                print("Could not find page 2 link")
        
        # Check for DataTables pagination
        print("\n=== Checking for DataTables ===")
        dt_paginations = driver.find_elements(By.CLASS_NAME, "dataTables_paginate")
        print(f"Found {len(dt_paginations)} DataTables pagination elements")
        
        # Save page source for inspection
        with open('page_source.html', 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print("\nPage source saved to page_source.html")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()

if __name__ == "__main__":
    test_pagination()
