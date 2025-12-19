"""
Quick test script to verify the crawler works
"""
from crawler_selenium import crawl_odor_data_selenium

# Test with the exact URL from the user's screenshot
print("Testing crawler with the URL from screenshot...")
url = "http://119.197.244.110:8080/home/odor?cate=1596095536009"
headers, data = crawl_odor_data_selenium(url, max_pages=2)

print(f"\nHeaders: {headers}")
print(f"Total rows: {len(data)}")
if data:
    print(f"\nFirst 3 rows:")
    for i, row in enumerate(data[:3]):
        print(f"  {i+1}. {row}")
else:
    print("No data found!")
