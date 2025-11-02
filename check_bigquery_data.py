#!/usr/bin/env python3
"""
Check BigQuery Data - Verify emails are being logged to BigQuery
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

def check_bigquery_data():
    """Check if emails are being logged to BigQuery"""
    print("🔍 Checking BigQuery Data")
    print("=" * 40)
    
    try:
        # Initialize BigQuery service
        print("1. Connecting to BigQuery...")
        bigquery_service = BigQueryService(project_id="devfest-demo-473414")
        print(f"   ✅ Connected to project: {bigquery_service.project_id}")
        
        # Check if service is available
        if not bigquery_service.is_available():
            print("   ❌ BigQuery service not available")
            return False
        
        # Query the email_processing table
        print("\n2. Querying email_processing table...")
        query = """
        SELECT *
        FROM `devfest-demo-473414.email_analytics.email_processing`
        ORDER BY timestamp DESC
        LIMIT 10
        """
        
        try:
            results = bigquery_service.client.query(query).result()
            rows = list(results)
            
            if rows:
                print(f"   ✅ Found {len(rows)} emails in BigQuery")
                print("\n   📧 Recent emails:")
                for row in rows:
                    # Print all available fields
                    print(f"      Row: {dict(row)}")
            else:
                print("   ⚠️  No emails found in BigQuery table")
                print("   This might be why the dashboard is not updating")
                
        except Exception as e:
            print(f"   ❌ Query failed: {e}")
            return False
        
        # Check table schema
        print("\n3. Checking table schema...")
        try:
            table = bigquery_service.client.get_table("devfest-demo-473414.email_analytics.email_processing")
            print(f"   ✅ Table exists with {len(table.schema)} columns")
            print(f"   📊 Table size: {table.num_rows} rows")
        except Exception as e:
            print(f"   ❌ Table check failed: {e}")
            return False
        
        print("\n🎉 BigQuery data check completed!")
        print("\nNext steps:")
        print("1. If data exists, restart the dashboard: Ctrl+C then python start_dashboard.py")
        print("2. If no data, run: python test_email_logging.py")
        print("3. Check dashboard at: http://localhost:5000")
        
        return True
        
    except Exception as e:
        logger.error(f"Check failed: {e}", exc_info=True)
        print(f"\n❌ Check failed: {e}")
        return False

if __name__ == "__main__":
    success = check_bigquery_data()
    sys.exit(0 if success else 1)
