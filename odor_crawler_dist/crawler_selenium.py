from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import csv
import json
import time

# List of all 17 monitoring stations
STATIONS = [
    {"id": 1, "name": "신현여중"},
    {"id": 2, "name": "석남서초교"},
    {"id": 3, "name": "가좌3동(주민센터)"},
    {"id": 4, "name": "청라중"},
    {"id": 5, "name": "경서동(북인천)"},
    {"id": 6, "name": "단봉초교"},
    {"id": 7, "name": "금호동 복지센터"},
    {"id": 10, "name": "해원중학교"},
    {"id": 11, "name": "도담초교"},
    {"id": 12, "name": "인천테크피아"},
    {"id": 13, "name": "모다아웃렛"},
    {"id": 14, "name": "두리식자재마트"},
    {"id": 15, "name": "청라6단지"},
    {"id": 16, "name": "서부산업단지관리공단"},
    {"id": 17, "name": "SM상선경인터미널"},
]

def setup_driver(headless=True):
    """Setup Chrome driver"""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def crawl_odor_data_selenium(url, max_pages=10):
    """
    Crawl table data using Selenium to handle dynamic content
    """
    driver = setup_driver(headless=True)
    all_data = []
    headers = []
    
    try:
        # Load the first page
        print(f"Loading initial page...")
        driver.get(url)
        
        # Wait for table to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "table"))
            )
            time.sleep(2)  # Additional wait for data to populate
        except:
            print(f"No table found")
            return headers, all_data
        
        page = 1
        while page <= max_pages:
            print(f"Processing page {page}...")
            
            # Find table
            tables = driver.find_elements(By.TAG_NAME, "table")
            if not tables:
                print(f"No table found on page {page}")
                break
            
            table = tables[0]
            
            # Extract headers (only once)
            if not headers:
                try:
                    thead = table.find_elements(By.TAG_NAME, "thead")
                    if thead:
                        # Get all header rows
                        header_rows = thead[0].find_elements(By.TAG_NAME, "tr")
                        
                        if len(header_rows) >= 2:
                            # Multi-level headers (site name + measurements)
                            # First row: site names with colspan
                            first_row_cells = header_rows[0].find_elements(By.TAG_NAME, "th")
                            # Second row: measurement names
                            second_row_cells = header_rows[1].find_elements(By.TAG_NAME, "th")
                            
                            headers = []
                            cell_idx = 0
                            
                            for cell in first_row_cells:
                                cell_text = cell.text.strip()
                                colspan = int(cell.get_attribute('colspan') or 1)
                                
                                if colspan > 1 and cell_idx < len(second_row_cells):
                                    # This is a site header, combine with sub-headers
                                    for i in range(colspan):
                                        if cell_idx + i < len(second_row_cells):
                                            sub_header = second_row_cells[cell_idx + i].text.strip()
                                            if cell_text and sub_header:
                                                headers.append(f"{cell_text}_{sub_header}")
                                            elif sub_header:
                                                headers.append(sub_header)
                                            else:
                                                headers.append(cell_text)
                                    cell_idx += colspan
                                else:
                                    # Single column header
                                    headers.append(cell_text)
                                    cell_idx += 1
                        else:
                            # Single row header
                            header_cells = header_rows[0].find_elements(By.TAG_NAME, "th")
                            headers = [cell.text.strip() for cell in header_cells]
                    else:
                        # No thead, try first row
                        first_row = table.find_elements(By.TAG_NAME, "tr")[0]
                        header_cells = first_row.find_elements(By.TAG_NAME, "th")
                        if not header_cells:
                            header_cells = first_row.find_elements(By.TAG_NAME, "td")
                        headers = [cell.text.strip() for cell in header_cells]
                except Exception as e:
                    print(f"Error extracting headers: {e}")
                    pass
            
            # Extract data rows
            try:
                tbody = table.find_elements(By.TAG_NAME, "tbody")
                if tbody:
                    rows = tbody[0].find_elements(By.TAG_NAME, "tr")
                else:
                    rows = table.find_elements(By.TAG_NAME, "tr")[1:]  # Skip header
            except:
                rows = table.find_elements(By.TAG_NAME, "tr")
            
            page_data = []
            for row in rows:
                try:
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if not cells:
                        cells = row.find_elements(By.TAG_NAME, "th")
                    
                    if cells:
                        row_data = [cell.text.strip() for cell in cells]
                        if row_data and row_data != headers and any(row_data):
                            page_data.append(row_data)
                except:
                    continue
            
            if not page_data:
                print(f"No more data found on page {page}")
                break
            
            all_data.extend(page_data)
            print(f"  Found {len(page_data)} rows on page {page}")
            
            # After collecting data from current page, try to go to next page
            if page >= max_pages:
                print(f"  Reached max pages limit ({max_pages})")
                break
            
            # Look for next page link
            try:
                pagination = driver.find_elements(By.CLASS_NAME, "pagination")
                if not pagination:
                    print(f"  No pagination found, stopping")
                    break
                
                # Try to find the next page number link
                next_page_num = page + 1
                next_page_link = None
                
                # Method 1: Find by page number
                try:
                    next_page_link = pagination[0].find_element(By.LINK_TEXT, str(next_page_num))
                    print(f"  Found page {next_page_num} link")
                except:
                    pass
                
                # Method 2: Find next button (»)
                if not next_page_link:
                    try:
                        next_buttons = pagination[0].find_elements(By.LINK_TEXT, "»")
                        if not next_buttons:
                            next_buttons = pagination[0].find_elements(By.LINK_TEXT, ">")
                        
                        if next_buttons:
                            # Check if not disabled
                            parent_li = next_buttons[0].find_element(By.XPATH, '..')
                            if 'disabled' not in parent_li.get_attribute('class'):
                                next_page_link = next_buttons[0]
                                print(f"  Found next button")
                    except:
                        pass
                
                if not next_page_link:
                    print(f"  No more pages available")
                    break
                
                # Click the next page link
                print(f"  Clicking to page {next_page_num}...")
                next_page_link.click()
                time.sleep(2)  # Wait for page to load
                page += 1
                
            except Exception as e:
                print(f"  Error navigating to next page: {e}")
                break
        
        return headers, all_data
    
    except Exception as e:
        print(f"Error during crawling: {e}")
        return headers, all_data
    finally:
        driver.quit()

def crawl_all_stations_selenium(base_url, max_pages_per_station=10):
    """
    Crawl data from all monitoring stations using Selenium
    """
    all_station_data = []
    
    for station in STATIONS:
        station_id = station["id"]
        station_name = station["name"]
        url = f"{base_url}&cate={station_id}"
        
        print(f"\n{'='*60}")
        print(f"Crawling Station {station_id}: {station_name}")
        print(f"{'='*60}")
        
        headers, data = crawl_odor_data_selenium(url, max_pages=max_pages_per_station)
        
        if data:
            for row in data:
                all_station_data.append({
                    'station_id': station_id,
                    'station_name': station_name,
                    'data': row
                })
            print(f"Total rows collected from {station_name}: {len(data)}")
        
        time.sleep(2)
    
    return headers, all_station_data

def extract_station_data(headers, data, station_id):
    """
    Extract data for a specific station from the wide table
    Returns filtered headers and data for just that station
    """
    station_name = next((s['name'] for s in STATIONS if s['id'] == station_id), None)
    if not station_name:
        return headers, data
    
    # Find columns that belong to this station
    station_prefix = f"{station_id}. {station_name}_"
    station_indices = []
    filtered_headers = ['No', 'Date']
    
    for i, header in enumerate(headers):
        if header in ['No', 'Date']:
            station_indices.append(i)
        elif header.startswith(station_prefix):
            station_indices.append(i)
            # Remove station prefix from header
            clean_header = header.replace(station_prefix, '')
            filtered_headers.append(clean_header)
    
    # Filter data rows
    filtered_data = []
    for row in data:
        filtered_row = [row[i] if i < len(row) else '' for i in station_indices]
        filtered_data.append(filtered_row)
    
    return filtered_headers, filtered_data

def save_to_csv(headers, data, filename='odor_data.csv'):
    """Save data to CSV file"""
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        if headers:
            writer.writerow(headers)
        writer.writerows(data)
    print(f"Data saved to {filename}")

def save_to_json(headers, data, filename='odor_data.json', include_station_info=False):
    """Save data to JSON file"""
    json_data = []
    
    if include_station_info:
        for item in data:
            row_dict = {
                'station_id': item['station_id'],
                'station_name': item['station_name']
            }
            for i, header in enumerate(headers):
                if i < len(item['data']):
                    row_dict[header] = item['data'][i]
            json_data.append(row_dict)
    else:
        for row in data:
            row_dict = {headers[i]: row[i] for i in range(min(len(headers), len(row)))}
            json_data.append(row_dict)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    print(f"Data saved to {filename}")

def save_all_stations_to_csv(headers, data, filename='all_stations_data.csv'):
    """Save all station data to CSV file"""
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['Station ID', 'Station Name'] + headers)
        for item in data:
            writer.writerow([item['station_id'], item['station_name']] + item['data'])
    print(f"Data saved to {filename}")

if __name__ == "__main__":
    mode = input("Crawl mode - (1) Single station or (2) All 17 stations? [1/2]: ").strip()
    
    if mode == "2":
        base_url = "http://119.197.244.110:8080/home/odor?dummy=1"
        print("\nCrawling all 17 monitoring stations...")
        
        headers, all_data = crawl_all_stations_selenium(base_url, max_pages_per_station=10)
        
        if all_data:
            print(f"\n{'='*60}")
            print(f"SUMMARY: Collected {len(all_data)} total rows from all stations")
            print(f"{'='*60}")
            
            save_all_stations_to_csv(headers, all_data)
            save_to_json(headers, all_data, 'all_stations_data.json', include_station_info=True)
        else:
            print("No data found")
    else:
        station_id = input("Enter station ID (1-17, default=1): ").strip() or "1"
        base_url = "http://119.197.244.110:8080/home/odor?dummy=1"
        url = f"{base_url}&cate={station_id}"
        
        print(f"\nCrawling data from station {station_id}...")
        headers, data = crawl_odor_data_selenium(url, max_pages=10)
        
        if data:
            print(f"\nFound {len(data)} rows of data")
            print(f"Headers: {headers}")
            print(f"\nFirst few rows:")
            for i, row in enumerate(data[:3]):
                print(f"  {row}")
            
            save_to_csv(headers, data)
            save_to_json(headers, data)
        else:
            print("No data found")
