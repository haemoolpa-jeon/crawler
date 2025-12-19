"""
Main crawler script with database integration
"""
from crawler_selenium import crawl_odor_data_selenium
from database import OdorDatabase

def crawl_and_save():
    """Crawl all stations and save to database"""
    # The URL that shows all 17 stations
    url = "http://119.197.244.110:8080/home/odor?cate=1596095536009"
    
    print("="*60)
    print("Starting crawl of all 17 monitoring stations...")
    print("="*60)
    
    # Crawl data
    headers, data = crawl_odor_data_selenium(url, max_pages=50)
    
    if not data:
        print("No data found!")
        return
    
    print(f"\nCrawled {len(data)} rows of data")
    print(f"Headers: {len(headers)} columns")
    
    # Initialize database
    db = OdorDatabase()
    
    # Insert data
    print("\nInserting data into database...")
    records_added, records_skipped = db.insert_data(headers, data)
    
    print(f"\n{'='*60}")
    print(f"CRAWL COMPLETE")
    print(f"{'='*60}")
    print(f"New records added: {records_added}")
    print(f"Duplicate records skipped: {records_skipped}")
    print(f"Total records in database: {db.get_total_records()}")
    print(f"{'='*60}")
    
    return db

if __name__ == "__main__":
    db = crawl_and_save()
    
    # Show some sample data
    if db:
        print("\nLatest 5 records:")
        records = db.get_latest_records(5)
        for record in records:
            print(f"  {record[1]} | Station {record[2]}: {record[3]} | "
                  f"TVOC={record[4]}, 복합악취={record[5]}, 암모니아={record[6]}, 황화수소={record[7]}")
        
        # Ask if user wants to export
        export = input("\nExport all data to CSV? (y/n): ").strip().lower()
        if export == 'y':
            db.export_to_csv()
