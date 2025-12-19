import sqlite3
from datetime import datetime
import os

class OdorDatabase:
    def __init__(self, db_path='odor_data.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create main data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS odor_measurements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_no INTEGER,
                measurement_date TEXT,
                station_id INTEGER,
                station_name TEXT,
                tvoc REAL,
                complex_odor REAL,
                ammonia REAL,
                hydrogen_sulfide REAL,
                created_at TEXT,
                UNIQUE(record_no, measurement_date, station_id)
            )
        ''')
        
        # Create index for faster queries
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_station_date 
            ON odor_measurements(station_id, measurement_date)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_date 
            ON odor_measurements(measurement_date)
        ''')
        
        # Create crawl log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crawl_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crawl_date TEXT,
                records_added INTEGER,
                records_skipped INTEGER,
                total_records INTEGER
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"Database initialized: {self.db_path}")
    
    def parse_row_data(self, row_data, headers):
        """Parse a row of data and extract measurements for each station"""
        measurements = []
        
        # First two columns are No and Date
        record_no = row_data[0] if len(row_data) > 0 else None
        measurement_date = row_data[1] if len(row_data) > 1 else None
        
        if not record_no or not measurement_date:
            return measurements
        
        # Parse each station's data (4 values per station: TVOC, 복합악취, 암모니아, 황화수소)
        data_idx = 2  # Start after No and Date
        
        for header in headers[2:]:  # Skip No and Date headers
            if '_' in header:
                # Extract station info from header like "1. 신현여중_TVOC"
                parts = header.split('_')
                station_part = parts[0]
                measurement_type = parts[1] if len(parts) > 1 else ''
                
                # Extract station ID and name
                if '. ' in station_part:
                    station_id_str, station_name = station_part.split('. ', 1)
                    try:
                        station_id = int(station_id_str)
                    except:
                        station_id = None
                else:
                    station_id = None
                    station_name = station_part
                
                # Get the value
                value = row_data[data_idx] if data_idx < len(row_data) else ''
                
                # Convert to float, handle empty strings
                try:
                    value_float = float(value) if value and value.strip() else None
                except:
                    value_float = None
                
                # Find or create measurement record for this station
                existing = None
                for m in measurements:
                    if m['station_id'] == station_id and m['station_name'] == station_name:
                        existing = m
                        break
                
                if not existing:
                    existing = {
                        'record_no': record_no,
                        'measurement_date': measurement_date,
                        'station_id': station_id,
                        'station_name': station_name,
                        'tvoc': None,
                        'complex_odor': None,
                        'ammonia': None,
                        'hydrogen_sulfide': None
                    }
                    measurements.append(existing)
                
                # Assign value to correct measurement type
                if measurement_type == 'TVOC':
                    existing['tvoc'] = value_float
                elif measurement_type == '복합악취':
                    existing['complex_odor'] = value_float
                elif measurement_type == '암모니아':
                    existing['ammonia'] = value_float
                elif measurement_type == '황화수소':
                    existing['hydrogen_sulfide'] = value_float
                
                data_idx += 1
        
        return measurements
    
    def insert_data(self, headers, data):
        """Insert new data into database, skip duplicates"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        records_added = 0
        records_skipped = 0
        current_time = datetime.now().isoformat()
        
        for row_data in data:
            measurements = self.parse_row_data(row_data, headers)
            
            for measurement in measurements:
                try:
                    cursor.execute('''
                        INSERT INTO odor_measurements 
                        (record_no, measurement_date, station_id, station_name, 
                         tvoc, complex_odor, ammonia, hydrogen_sulfide, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        measurement['record_no'],
                        measurement['measurement_date'],
                        measurement['station_id'],
                        measurement['station_name'],
                        measurement['tvoc'],
                        measurement['complex_odor'],
                        measurement['ammonia'],
                        measurement['hydrogen_sulfide'],
                        current_time
                    ))
                    records_added += 1
                except sqlite3.IntegrityError:
                    # Duplicate record, skip
                    records_skipped += 1
        
        # Log the crawl
        cursor.execute('''
            INSERT INTO crawl_log (crawl_date, records_added, records_skipped, total_records)
            VALUES (?, ?, ?, (SELECT COUNT(*) FROM odor_measurements))
        ''', (current_time, records_added, records_skipped))
        
        conn.commit()
        conn.close()
        
        return records_added, records_skipped
    
    def get_total_records(self):
        """Get total number of records in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM odor_measurements')
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_latest_records(self, limit=100):
        """Get latest records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT record_no, measurement_date, station_id, station_name,
                   tvoc, complex_odor, ammonia, hydrogen_sulfide, created_at
            FROM odor_measurements
            ORDER BY measurement_date DESC, station_id ASC
            LIMIT ?
        ''', (limit,))
        records = cursor.fetchall()
        conn.close()
        return records
    
    def get_station_data(self, station_id, limit=100):
        """Get data for specific station"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT record_no, measurement_date, station_id, station_name,
                   tvoc, complex_odor, ammonia, hydrogen_sulfide, created_at
            FROM odor_measurements
            WHERE station_id = ?
            ORDER BY measurement_date DESC
            LIMIT ?
        ''', (station_id, limit))
        records = cursor.fetchall()
        conn.close()
        return records
    
    def export_to_csv(self, filename='database_export.csv'):
        """Export all data to CSV"""
        import csv
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT record_no, measurement_date, station_id, station_name,
                   tvoc, complex_odor, ammonia, hydrogen_sulfide, created_at
            FROM odor_measurements
            ORDER BY measurement_date DESC, station_id ASC
        ''')
        
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['No', 'Date', 'Station ID', 'Station Name', 
                           'TVOC', 'Complex Odor', 'Ammonia', 'Hydrogen Sulfide', 'Created At'])
            writer.writerows(cursor.fetchall())
        
        conn.close()
        print(f"Data exported to {filename}")
    
    def get_crawl_history(self, limit=10):
        """Get crawl history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT crawl_date, records_added, records_skipped, total_records
            FROM crawl_log
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
        history = cursor.fetchall()
        conn.close()
        return history
