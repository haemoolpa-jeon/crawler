from flask import Flask, render_template, jsonify, send_file, request
import os
import json
from crawler_selenium import crawl_odor_data_selenium, STATIONS
from database import OdorDatabase
import threading

app = Flask(__name__)

# Store crawling status
crawl_status = {
    'is_running': False,
    'progress': 0,
    'current_station': '',
    'total_rows': 0,
    'message': ''
}

def background_crawl():
    """Background task for crawling all stations and saving to database"""
    global crawl_status
    
    try:
        crawl_status['is_running'] = True
        crawl_status['progress'] = 10
        crawl_status['message'] = '전체 17개 측정소 데이터 수집 중...'
        
        # URL that shows all 17 stations
        url = "http://119.197.244.110:8080/home/odor?cate=1596095536009"
        
        crawl_status['progress'] = 30
        headers, data = crawl_odor_data_selenium(url, max_pages=50)
        
        if data:
            crawl_status['progress'] = 70
            crawl_status['message'] = '데이터베이스에 저장 중...'
            
            # Save to database
            db = OdorDatabase()
            records_added, records_skipped = db.insert_data(headers, data)
            total_records = db.get_total_records()
            
            crawl_status['total_rows'] = records_added
            crawl_status['message'] = f'완료! 신규 {records_added}개, 중복 {records_skipped}개, 총 {total_records}개 레코드'
        else:
            crawl_status['message'] = '데이터를 찾을 수 없습니다'
        
        crawl_status['progress'] = 100
        
    except Exception as e:
        crawl_status['message'] = f'오류 발생: {str(e)}'
        import traceback
        traceback.print_exc()
    finally:
        crawl_status['is_running'] = False

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html', stations=STATIONS)

@app.route('/api/crawl', methods=['POST'])
def start_crawl():
    """Start crawling all stations"""
    if crawl_status['is_running']:
        return jsonify({'error': '이미 크롤링이 진행 중입니다'}), 400
    
    # Start background thread
    thread = threading.Thread(target=background_crawl)
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': '크롤링 시작됨'})

@app.route('/api/status')
def get_status():
    """Get crawling status"""
    return jsonify(crawl_status)

@app.route('/api/download/csv')
def download_csv():
    """Export database to CSV and download"""
    try:
        db = OdorDatabase()
        filename = 'database_export.csv'
        db.export_to_csv(filename)
        return send_file(filename, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    """Get database statistics"""
    try:
        db = OdorDatabase()
        total_records = db.get_total_records()
        crawl_history = db.get_crawl_history(5)
        
        return jsonify({
            'total_records': total_records,
            'crawl_history': [
                {
                    'date': h[0],
                    'added': h[1],
                    'skipped': h[2],
                    'total': h[3]
                } for h in crawl_history
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/preview')
def preview_data():
    """Preview latest data from database"""
    try:
        limit = request.args.get('limit', 50, type=int)
        station_id = request.args.get('station_id', type=int)
        
        db = OdorDatabase()
        
        if station_id:
            records = db.get_station_data(station_id, limit)
        else:
            records = db.get_latest_records(limit)
        
        data = [
            {
                'id': r[0],
                'date': r[1],
                'station_id': r[2],
                'station_name': r[3],
                'ammonia': r[4],
                'hydrogen_sulfide': r[5],
                'tvoc': r[6],
                'complex_odor': r[7],
                'created_at': r[8]
            } for r in records
        ]
        
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
