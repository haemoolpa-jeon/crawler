# Web Crawler for Odor Data

Simple Python crawler to extract table data from the odor monitoring page.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python crawler.py
```

When prompted, choose:
- **Option 1**: Crawl a single station (default URL)
- **Option 2**: Crawl all 17 monitoring stations

The script will:
- Handle pagination automatically (up to 10 pages per station)
- Display progress in the console
- Save data to CSV and JSON files

### Output Files

**Single Station Mode:**
- `odor_data.csv` - CSV format
- `odor_data.json` - JSON format

**All Stations Mode:**
- `all_stations_data.csv` - All stations with Station ID and Name columns
- `all_stations_data.json` - All stations in JSON format

## Features

- Automatic pagination handling
- Crawls all 17 monitoring stations
- Polite crawling with delays between requests
- Progress tracking for each station
- Exports to both CSV and JSON formats
