import requests
from bs4 import BeautifulSoup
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

def crawl_odor_data(url, max_pages=10):
    """
    Crawl table data from the odor monitoring page with pagination support
    """
    all_data = []
    headers = []
    
    try:
        page = 1
        while page <= max_pages:
            # Add page parameter to URL
            page_url = f"{url}&page={page}" if page > 1 else url
            print(f"Fetching page {page}...")
            
            response = requests.get(page_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the table
            table = soup.find('table')
            if not table:
                print(f"No table found on page {page}")
                break
            
            # Extract headers (only once)
            if not headers:
                header_row = table.find('thead') or table.find('tr')
                if header_row:
                    headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
            
            # Extract data rows
            tbody = table.find('tbody') or table
            rows = tbody.find_all('tr')
            
            page_data = []
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if cells:
                    row_data = [cell.get_text(strip=True) for cell in cells]
                    if row_data and row_data != headers:
                        page_data.append(row_data)
            
            if not page_data:
                print(f"No more data found on page {page}")
                break
            
            all_data.extend(page_data)
            print(f"  Found {len(page_data)} rows on page {page}")
            
            # Check if there's a next page
            pagination = soup.find('ul', class_='pagination')
            if pagination:
                next_button = pagination.find('a', text='»') or pagination.find('a', text='>')
                if not next_button or 'disabled' in next_button.get('class', []):
                    break
            
            page += 1
            time.sleep(0.5)  # Be polite to the server
        
        return headers, all_data
    
    except requests.RequestException as e:
        print(f"Error fetching the page: {e}")
        return headers, all_data
    except Exception as e:
        print(f"Error parsing the page: {e}")
        return headers, all_data

def crawl_all_stations(base_url, max_pages_per_station=10):
    """
    Crawl data from all monitoring stations
    """
    all_station_data = []
    
    for station in STATIONS:
        station_id = station["id"]
        station_name = station["name"]
        url = f"{base_url}&cate={station_id}"
        
        print(f"\n{'='*60}")
        print(f"Crawling Station {station_id}: {station_name}")
        print(f"{'='*60}")
        
        headers, data = crawl_odor_data(url, max_pages=max_pages_per_station)
        
        if data:
            # Add station info to each row
            for row in data:
                all_station_data.append({
                    'station_id': station_id,
                    'station_name': station_name,
                    'data': row
                })
            print(f"Total rows collected from {station_name}: {len(data)}")
        
        time.sleep(1)  # Be polite between stations
    
    return headers, all_station_data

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
        # Data includes station info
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
        # Simple data without station info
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
        # Write headers with station info
        writer.writerow(['Station ID', 'Station Name'] + headers)
        # Write data
        for item in data:
            writer.writerow([item['station_id'], item['station_name']] + item['data'])
    print(f"Data saved to {filename}")

if __name__ == "__main__":
    # Choose mode: single station or all stations
    mode = input("Crawl mode - (1) Single station or (2) All 17 stations? [1/2]: ").strip()
    
    if mode == "2":
        # Crawl all stations
        base_url = "http://119.197.244.110:8080/home/odor?dummy=1"
        print("\nCrawling all 17 monitoring stations...")
        
        headers, all_data = crawl_all_stations(base_url, max_pages_per_station=10)
        
        if all_data:
            print(f"\n{'='*60}")
            print(f"SUMMARY: Collected {len(all_data)} total rows from all stations")
            print(f"{'='*60}")
            
            # Save to files
            save_all_stations_to_csv(headers, all_data)
            save_to_json(headers, all_data, 'all_stations_data.json', include_station_info=True)
        else:
            print("No data found")
    else:
        # Single station mode
        url = "http://119.197.244.110:8080/home/odor?cate=1596095536009"
        
        print(f"\nCrawling data from: {url}")
        headers, data = crawl_odor_data(url, max_pages=10)
        
        if data:
            print(f"\nFound {len(data)} rows of data")
            print(f"Headers: {headers}")
            print(f"\nFirst few rows:")
            for i, row in enumerate(data[:3]):
                print(f"  {row}")
            
            # Save to both CSV and JSON
            save_to_csv(headers, data)
            save_to_json(headers, data)
        else:
            print("No data found")
