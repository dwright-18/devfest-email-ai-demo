#!/usr/bin/env python3
"""
Fix Dashboard Data - Update dashboard to fetch real data from BigQuery
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Set environment variable
os.environ['GOOGLE_CLOUD_PROJECT'] = 'devfest-demo-473414'

from src.services.bigquery_service import BigQueryService
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_dashboard_data_fix():
    """Create a fix for the dashboard to fetch real data from BigQuery"""
    print("🔧 Creating Dashboard Data Fix")
    print("=" * 40)
    
    # Create a new endpoint that fetches real data from BigQuery
    dashboard_fix_code = '''
# Add this to src/dashboard/app.py after the existing routes

@app.route('/api/real-emails')
def get_real_emails():
    """Get real emails from BigQuery"""
    try:
        # Query BigQuery for real email data
        query = """
        SELECT 
            timestamp,
            message_id,
            sender,
            subject,
            category,
            priority,
            confidence,
            tracking_number,
            processing_time_ms,
            response_due,
            actions_taken
        FROM `devfest-demo-473414.email_analytics.email_processing`
        ORDER BY timestamp DESC
        LIMIT 50
        """
        
        results = analytics_engine.bigquery_service.client.query(query).result()
        emails = []
        
        for row in results:
            email_data = {
                'id': row.message_id,
                'tracking_number': row.tracking_number,
                'category': row.category,
                'subject': row.subject,
                'sender': row.sender,
                'date': row.timestamp.isoformat(),
                'priority': row.priority,
                'confidence': row.confidence,
                'processing_time_ms': row.processing_time_ms,
                'response_due': row.response_due.isoformat(),
                'actions_taken': row.actions_taken,
                'status': 'processed'
            }
            emails.append(email_data)
        
        return jsonify({
            'emails': emails,
            'total': len(emails),
            'source': 'bigquery'
        })
        
    except Exception as e:
        logger.error(f"Failed to fetch real emails: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/real-analytics')
def get_real_analytics():
    """Get real analytics from BigQuery"""
    try:
        # Query for category distribution
        category_query = """
        SELECT 
            category,
            COUNT(*) as count,
            AVG(confidence) as avg_confidence,
            AVG(processing_time_ms) as avg_processing_time
        FROM `devfest-demo-473414.email_analytics.email_processing`
        GROUP BY category
        ORDER BY count DESC
        """
        
        category_results = analytics_engine.bigquery_service.client.query(category_query).result()
        categories = []
        
        for row in category_results:
            categories.append({
                'category': row.category,
                'count': row.count,
                'avg_confidence': row.avg_confidence,
                'avg_processing_time': row.avg_processing_time
            })
        
        # Query for time series data
        time_series_query = """
        SELECT 
            DATE(timestamp) as date,
            COUNT(*) as emails_processed,
            category,
            COUNT(*) as category_count
        FROM `devfest-demo-473414.email_analytics.email_processing`
        WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
        GROUP BY DATE(timestamp), category
        ORDER BY date DESC
        """
        
        time_results = analytics_engine.bigquery_service.client.query(time_series_query).result()
        time_series = {}
        
        for row in time_results:
            date_str = row.date.strftime('%Y-%m-%d')
            if date_str not in time_series:
                time_series[date_str] = {
                    'date': date_str,
                    'emails_processed': 0,
                    'categories': {}
                }
            time_series[date_str]['emails_processed'] += row.emails_processed
            time_series[date_str]['categories'][row.category] = row.category_count
        
        return jsonify({
            'categories': categories,
            'time_series': list(time_series.values()),
            'source': 'bigquery'
        })
        
    except Exception as e:
        logger.error(f"Failed to fetch real analytics: {e}")
        return jsonify({'error': str(e)}), 500
'''
    
    # Write the fix to a file
    with open('dashboard_data_fix.py', 'w') as f:
        f.write(dashboard_fix_code)
    
    print("✅ Dashboard data fix created")
    print("\nNext steps:")
    print("1. Add the code from 'dashboard_data_fix.py' to src/dashboard/app.py")
    print("2. Restart the dashboard")
    print("3. Visit http://localhost:5000/api/real-emails to see real data")
    print("4. Visit http://localhost:5000/api/real-analytics to see real analytics")
    
    return True

if __name__ == "__main__":
    success = create_dashboard_data_fix()
    sys.exit(0 if success else 1)
