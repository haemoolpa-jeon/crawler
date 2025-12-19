"""
Test the updated crawler with pagination
"""
from crawler_selenium import crawl_odor_data_selenium

print("Testing updated crawler with pagination...")
url = "http://119.197.244.110:8080/home/odor?cate=1596095536009"

headers, data = crawl_odor_data_selenium(url, max_pages=3)

print(f"\n{'='*60}")
print(f"RESULTS")
print(f"{'='*60}")
print(f"Total rows collected: {len(data)}")
print(f"Headers: {len(headers)} columns")

if data:
    print(f"\nFirst 3 rows:")
    for i, row in enumerate(data[:3]):
        print(f"  {i+1}. No={row[0]}, Date={row[1]}")
    
    print(f"\nLast 3 rows:")
    for i, row in enumerate(data[-3:]):
        print(f"  {len(data)-2+i}. No={row[0]}, Date={row[1]}")
